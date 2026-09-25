from datetime import timedelta
from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from decimal import Decimal
from .models import (Appointment, AuditEvent, Business, Campaign, CatalogItem, Customer, MissedCall,
                     Quote, QuoteFollowUp, QuoteOption, ReactivationCampaign, ServiceRequest, WeatherEvent)

WEBSITE_TEMPLATES = {"local_pro", "bold_trade", "friendly_service", "clean_modern", "elegant_local"}

WEATHER_PRESETS = {
    "delayed": ("Opening Later Today", "For the safety of our customers and team, we will open later than usual today due to local weather conditions."),
    "closed": ("Closed Due to Weather", "We are temporarily closed because of local weather conditions. Please stay safe and check back for updates."),
    "early_close": ("Closing Early Today", "We are closing early today so our customers and team can travel safely."),
    "delivery_pause": ("Delivery Temporarily Paused", "Delivery is paused because of road conditions. Please call before traveling."),
    "emergency_service": ("Storm Emergency Service Available", "We are accepting urgent storm-related service requests and will respond as safely as possible."),
}


@transaction.atomic
def activate_weather_mode(*, business, mode, headline="", public_message="", hours_override="",
                          pause_delivery=False, reschedule_appointments=False,
                          notify_customers=True, notify_employees=True, publish_channels=None):
    default_headline, default_message = WEATHER_PRESETS[mode]
    WeatherEvent.objects.filter(business=business, active=True).update(active=False, ended_at=timezone.now())
    event = WeatherEvent.objects.create(
        business=business, mode=mode, headline=headline or default_headline,
        public_message=public_message or default_message, hours_override=hours_override,
        pause_delivery=pause_delivery, reschedule_appointments=reschedule_appointments,
        notify_customers=notify_customers, notify_employees=notify_employees,
        publish_channels=publish_channels or ["google", "facebook", "website", "sms"],
    )
    business.delivery_paused = pause_delivery
    business.emergency_services = mode == "emergency_service"
    business.save(update_fields=["delivery_paused", "emergency_services", "updated_at"])
    Campaign.objects.create(business=business, title=event.headline, content=event.public_message,
                            platforms=event.publish_channels, kind="weather", status="preview_ready")
    AuditEvent.objects.create(organization=business.organization, business=business,
                              action="weather_mode.activated", description=f"Activated {event.get_mode_display()} mode",
                              metadata={"channels": event.publish_channels})
    return event


@transaction.atomic
def end_weather_mode(event):
    event.active = False
    event.ended_at = timezone.now()
    event.save(update_fields=["active", "ended_at", "updated_at"])
    event.business.delivery_paused = False
    event.business.emergency_services = False
    event.business.save(update_fields=["delivery_paused", "emergency_services", "updated_at"])
    AuditEvent.objects.create(organization=event.business.organization, business=event.business,
                              action="weather_mode.ended", description=f"Ended {event.get_mode_display()} mode")


def calculate_travel_fee(business: Business, distance_miles: int | float) -> Decimal:
    """One predictable fee outside the free zone; reject addresses outside the service radius upstream."""
    if Decimal(str(distance_miles)) <= business.free_travel_miles:
        return Decimal("0.00")
    return business.travel_fee


@transaction.atomic
def complete_launchpad(*, business: Business, data: dict) -> Business:
    template = data.get("website_template", business.website_template)
    if template not in WEBSITE_TEMPLATES:
        raise ValueError("Unknown website template")
    editable = ["name", "tagline", "description", "phone", "email", "city", "state", "postal_code",
                "custom_domain", "logo_text", "service_radius_miles", "free_travel_miles", "travel_fee"]
    for field in editable:
        if field in data:
            setattr(business, field, data[field])
    business.website_template = template
    business.service_area_cities = data.get("service_area_cities", business.service_area_cities)
    business.brand = {**business.brand, **data.get("brand", {})}
    business.onboarding_stage = "published"
    business.onboarding_completed = True
    business.save()
    for item in data.get("services", []):
        CatalogItem.objects.update_or_create(business=business, name=item["name"], defaults={
            "description": item.get("description", ""), "category": item.get("category", "Services"),
            "price": item.get("price", 0), "pricing_type": item.get("pricing_type", "free_estimate"), "active": True})
    AuditEvent.objects.create(organization=business.organization, business=business,
                              action="launchpad.published", description="Published business website and launch profile")
    return business


def facebook_launch_copy(business: Business) -> str:
    services = list(business.catalog_items.filter(active=True).values_list("name", flat=True)[:4])
    area = ", ".join(business.service_area_cities[:3]) or business.city
    service_text = ", ".join(services) if services else "local services"
    return (f"We’re excited to introduce {business.name}! We offer {service_text} in {area} and nearby communities. "
            f"Request a quote or appointment through our new website: /sites/{business.slug}")


@transaction.atomic
def create_option_quote(*, service_request: ServiceRequest, number: str, options: list[dict], terms: str = "",
                        deposit_percent: int = 25, follow_up_days: tuple[int, ...] = (1, 3, 7)) -> Quote:
    if not 0 <= int(deposit_percent) <= 100:
        raise ValueError("Deposit percent must be between 0 and 100")
    quote, _ = Quote.objects.update_or_create(service_request=service_request,
        defaults={"number": number, "terms": terms, "status": "sent", "line_items": [], "subtotal": 0, "total": 0,
                  "deposit_percent": int(deposit_percent), "deposit_amount": 0, "deposit_status": "not_requested",
                  "deposit_paid_at": None, "deposit_payment_reference": "", "follow_up_enabled": bool(follow_up_days)})
    quote.options.all().delete()
    for index, option in enumerate(options):
        QuoteOption.objects.create(quote=quote, name=option["name"], description=option.get("description", ""),
            line_items=option.get("line_items", []), total=option["total"],
            recommended=option.get("recommended", False), sort_order=index)
    service_request.status = "quote_ready"; service_request.save(update_fields=["status", "updated_at"])
    schedule_quote_followups(quote=quote, days=follow_up_days)
    return quote


@transaction.atomic
def approve_quote_option(*, quote: Quote, option: QuoteOption) -> Quote:
    if option.quote_id != quote.id:
        raise ValueError("That option does not belong to this quote")
    if quote.status not in {"sent", "viewed"}:
        raise ValueError("This quote can no longer be approved")
    quote.accepted_option = option; quote.status = "accepted"; quote.approved_at = timezone.now()
    quote.total = option.total; quote.line_items = option.line_items
    quote.deposit_amount = (option.total * Decimal(quote.deposit_percent) / Decimal("100")).quantize(Decimal("0.01"))
    quote.deposit_status = "requested" if quote.deposit_amount else "not_required"
    quote.next_follow_up_at = None
    quote.save(update_fields=["accepted_option", "status", "approved_at", "total", "line_items",
                              "deposit_amount", "deposit_status", "next_follow_up_at", "updated_at"])
    quote.follow_ups.filter(status="scheduled").update(status="cancelled")
    quote.service_request.status = "quote_accepted"
    quote.service_request.save(update_fields=["status", "updated_at"])
    return quote


def quote_follow_up_message(quote: Quote, sequence: int) -> str:
    customer = quote.service_request.customer.name.split(" ")[0]
    business = quote.service_request.business.name
    messages = {
        1: f"Hi {customer}, this is {business}. Your quote {quote.number} is ready. Reply with any questions or open your private link to choose an option.",
        2: f"Just checking in from {business} about quote {quote.number}. We can adjust the scope or help you choose the best option.",
        3: f"Final reminder from {business}: quote {quote.number} is still available. Let us know if you would like to reserve a date or revisit it later.",
    }
    return messages.get(sequence, messages[3])


def schedule_quote_followups(*, quote: Quote, days: tuple[int, ...] = (1, 3, 7), now=None) -> list[QuoteFollowUp]:
    now = now or timezone.now()
    quote.follow_ups.filter(status="scheduled").delete()
    follow_ups = [QuoteFollowUp.objects.create(quote=quote, sequence=index + 1,
        scheduled_for=now + timedelta(days=day), message=quote_follow_up_message(quote, index + 1))
        for index, day in enumerate(days)]
    quote.follow_up_enabled = bool(follow_ups)
    quote.next_follow_up_at = follow_ups[0].scheduled_for if follow_ups else None
    quote.save(update_fields=["follow_up_enabled", "next_follow_up_at", "updated_at"])
    return follow_ups


@transaction.atomic
def send_due_quote_followups(*, now=None, business: Business | None = None) -> int:
    now = now or timezone.now()
    due = QuoteFollowUp.objects.select_related(
        "quote__service_request__business__organization", "quote__service_request__customer"
    ).filter(status="scheduled", scheduled_for__lte=now, quote__follow_up_enabled=True,
             quote__status__in=["sent", "viewed"]).order_by("scheduled_for")
    if business is not None:
        due = due.filter(quote__service_request__business=business)
    sent = 0
    for follow_up in due:
        follow_up.status = "sent"; follow_up.sent_at = now
        follow_up.save(update_fields=["status", "sent_at", "updated_at"])
        quote = follow_up.quote
        quote.follow_up_count += 1; quote.last_follow_up_at = now
        next_item = quote.follow_ups.filter(status="scheduled").order_by("scheduled_for").first()
        quote.next_follow_up_at = next_item.scheduled_for if next_item else None
        quote.save(update_fields=["follow_up_count", "last_follow_up_at", "next_follow_up_at", "updated_at"])
        AuditEvent.objects.create(organization=quote.service_request.business.organization,
            business=quote.service_request.business, action="quote.follow_up_sent",
            description=f"Sent follow-up {follow_up.sequence} for {quote.number}",
            metadata={"channel": follow_up.channel, "customer": quote.service_request.customer.name})
        sent += 1
    return sent


@transaction.atomic
def record_quote_deposit(*, quote: Quote, payment_reference: str = "demo-payment") -> Quote:
    if quote.status != "accepted":
        raise ValueError("The quote must be accepted before a deposit can be paid")
    if quote.deposit_status == "not_required":
        raise ValueError("This quote does not require a deposit")
    quote.deposit_status = "paid"; quote.deposit_paid_at = timezone.now()
    quote.deposit_payment_reference = payment_reference
    quote.save(update_fields=["deposit_status", "deposit_paid_at", "deposit_payment_reference", "updated_at"])
    AuditEvent.objects.create(organization=quote.service_request.business.organization,
        business=quote.service_request.business, action="quote.deposit_paid",
        description=f"Deposit recorded for {quote.number}", metadata={"amount": str(quote.deposit_amount)})
    return quote


@transaction.atomic
def schedule_approved_quote(*, quote: Quote, starts_at, assigned_to=None) -> Appointment:
    if quote.status != "accepted":
        raise ValueError("Approve the quote before scheduling the job")
    job = quote.service_request
    appointment = Appointment.objects.create(business=job.business, customer=job.customer,
        service=job.service, starts_at=starts_at, status="confirmed", service_request=job, assigned_to=assigned_to)
    job.status = "scheduled"; job.save(update_fields=["status", "updated_at"])
    return appointment


def launch_readiness(business: Business) -> dict:
    checks = [
        {"key": "profile", "label": "Business profile", "ready": bool(business.name and business.phone and business.city)},
        {"key": "services", "label": "Services", "ready": business.catalog_items.filter(active=True).count() >= 3},
        {"key": "website", "label": "Website", "ready": business.onboarding_completed},
        {"key": "portfolio", "label": "Project gallery", "ready": business.portfolio_items.exists()},
        {"key": "google", "label": "Google presence", "ready": business.integrations.filter(provider="google").exists()},
        {"key": "facebook", "label": "Facebook presence", "ready": business.integrations.filter(provider="facebook").exists()},
    ]
    completed = sum(1 for check in checks if check["ready"])
    return {"score": round(completed / len(checks) * 100), "completed": completed, "total": len(checks), "checks": checks}


def reactivation_candidates(*, business: Business, inactive_days: int = 90, service: str = "",
                            channel: str = "sms"):
    cutoff = timezone.now() - timedelta(days=max(30, int(inactive_days)))
    customers = business.customers.filter(marketing_opt_in=True, last_service_at__lte=cutoff)
    if channel == "sms":
        customers = customers.filter(sms_opt_in=True).exclude(phone="")
    elif channel == "email":
        customers = customers.exclude(email="")
    else:
        customers = customers.filter(Q(phone__gt="") | Q(email__gt=""))
    if service:
        customers = customers.filter(preferred_service__icontains=service)
    customers = customers.exclude(appointments__starts_at__gte=timezone.now(), appointments__status__in=["booked", "confirmed"])
    return customers.order_by("last_service_at", "-estimated_customer_value").distinct()


def preview_calendar_fill(*, business: Business, inactive_days: int = 90, service: str = "",
                          channel: str = "sms", days_ahead: int = 14, daily_capacity: int = 3) -> dict:
    today = timezone.localdate()
    openings = []
    for offset in range(1, min(max(days_ahead, 1), 31) + 1):
        day = today + timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        booked = business.appointments.filter(starts_at__date=day, status__in=["booked", "confirmed"]).count()
        available = max(0, daily_capacity - booked)
        if available:
            openings.append({"date": day.isoformat(), "available": available})
    candidates = reactivation_candidates(business=business, inactive_days=inactive_days, service=service, channel=channel)
    projected = candidates.aggregate(total=Sum("estimated_customer_value"))["total"] or Decimal("0")
    return {"openings": openings, "open_slots": sum(item["available"] for item in openings),
            "candidate_count": candidates.count(), "projected_customer_value": projected,
            "candidates": candidates[:50]}


@transaction.atomic
def create_reactivation_campaign(*, business: Business, name: str, service: str, offer: str,
                                 message: str, target_start, target_end, goal_slots: int = 5,
                                 channel: str = "sms", inactive_days: int = 90,
                                 launch: bool = False) -> ReactivationCampaign:
    if target_end < target_start:
        raise ValueError("Campaign end date must be on or after the start date")
    if not 1 <= int(goal_slots) <= 20:
        raise ValueError("Goal slots must be between 1 and 20")
    candidates = reactivation_candidates(business=business, inactive_days=inactive_days, service=service, channel=channel)
    if not message.strip():
        start_label = target_start.strftime("%b %d").replace(" 0", " ")
        end_label = target_end.strftime("%b %d").replace(" 0", " ")
        message = (f"Hi from {business.name}! We have a few openings for {service or 'service'} between "
                   f"{start_label} and {end_label}. {offer} Reply BOOK if you would like a spot. Reply STOP to opt out.")
    campaign = ReactivationCampaign.objects.create(business=business, name=name, service=service,
        offer=offer, message=message, channel=channel, status="active" if launch else "draft",
        target_start=target_start, target_end=target_end, goal_slots=goal_slots,
        sent_count=candidates.count() if launch else 0,
        projected_value=candidates.aggregate(total=Sum("estimated_customer_value"))["total"] or Decimal("0"))
    campaign.customers.set(candidates)
    Campaign.objects.create(business=business, title=name, content=message, platforms=[channel],
        kind="calendar_fill", status="queued_demo" if launch else "draft",
        provider_results={"candidate_count": candidates.count(), "goal_slots": goal_slots})
    AuditEvent.objects.create(organization=business.organization, business=business,
        action="calendar_fill.launched" if launch else "calendar_fill.drafted",
        description=f"{name}: {candidates.count()} eligible customers", metadata={"goal_slots": goal_slots})
    return campaign


@transaction.atomic
def book_reactivation_customer(*, campaign: ReactivationCampaign, customer: Customer, starts_at) -> Appointment:
    if not campaign.customers.filter(id=customer.id).exists():
        raise ValueError("That customer is not eligible for this campaign")
    if campaign.status not in {"active", "draft"}:
        raise ValueError("This campaign is no longer accepting bookings")
    appointment = Appointment.objects.create(business=campaign.business, customer=customer,
        service=campaign.service or customer.preferred_service or "Returning customer service",
        starts_at=starts_at, status="confirmed", reactivation_campaign=campaign)
    campaign.booked_count += 1
    if campaign.booked_count >= campaign.goal_slots:
        campaign.status = "completed"
    campaign.save(update_fields=["booked_count", "status", "updated_at"])
    return appointment


def missed_call_message(business: Business) -> str:
    return (f"Thanks for calling {business.name}. We may be helping another customer. "
            "Reply with the service you need and the town or address, and we’ll get back to you shortly.")


def capture_missed_call(*, business: Business, provider_call_id: str, caller_phone: str, caller_name: str = "") -> MissedCall:
    call, _ = MissedCall.objects.get_or_create(provider_call_id=provider_call_id, defaults={
        "business": business, "caller_phone": caller_phone, "caller_name": caller_name,
        "rescue_message": missed_call_message(business), "status": "text_ready"})
    return call


@transaction.atomic
def convert_missed_call_reply(*, call: MissedCall, reply: str, service: str = "General service") -> ServiceRequest:
    if call.service_request_id:
        return call.service_request
    customer = Customer.objects.filter(business=call.business, phone=call.caller_phone).first()
    if not customer:
        customer = Customer.objects.create(business=call.business, name=call.caller_name or "Phone lead", phone=call.caller_phone, sms_opt_in=True)
    lead = ServiceRequest.objects.create(business=call.business, customer=customer, request_type="quote",
        service=service, description=reply, source="missed_call", priority="normal")
    call.customer_reply = reply; call.service_request = lead; call.status = "converted"
    call.save(update_fields=["customer_reply", "service_request", "status", "updated_at"])
    return lead
