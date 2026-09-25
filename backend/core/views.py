from datetime import date, timedelta
from django.core.exceptions import ValidationError
from django.db.models import Avg, Count, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import (Appointment, AuditEvent, Business, Campaign, CatalogItem, Customer,
                     Integration, Membership, MissedCall, Order, Organization, OrganizationInvitation,
                     PortfolioItem, ProjectPhoto, Quote, QuoteOption, ReactivationCampaign, Review, ServiceRequest,
                     SubscriptionLead, WeatherEvent)
from .serializers import (AppointmentSerializer, AuditEventSerializer, BusinessSerializer,
    CampaignSerializer, CatalogItemSerializer, CustomerSerializer, IntegrationSerializer,
    MembershipSerializer, MissedCallSerializer, OrderSerializer, OrganizationInvitationSerializer,
    PortfolioItemSerializer, QuoteSerializer, ReactivationCampaignSerializer, ReviewSerializer,
    ServiceRequestSerializer, SubscriptionLeadSerializer, WeatherEventSerializer)
from .permissions import PERMISSIONS, ROLE_DEFAULTS, accept_invitation, can, create_invitation, validate_overrides
from .services import (activate_weather_mode, approve_quote_option, book_reactivation_customer, capture_missed_call,
    complete_launchpad, convert_missed_call_reply, create_option_quote, create_reactivation_campaign,
    end_weather_mode, facebook_launch_copy, launch_readiness, preview_calendar_fill, record_quote_deposit,
    schedule_approved_quote, schedule_quote_followups, send_due_quote_followups)
from .tasks import publish_campaign


def demo_business():
    return (Business.objects.select_related("organization").filter(slug="tollison-painting").first()
            or Business.objects.select_related("organization").first())


def require_org_permission(request, organization_id, permission):
    membership = get_object_or_404(Membership.objects.select_related("organization", "user"),
                                   organization_id=organization_id, user=request.user, status="active")
    if not can(membership, permission):
        raise PermissionDenied(f"You do not have permission: {permission}")
    return membership


def require_business_permission(request, business, permission):
    membership = get_object_or_404(Membership.objects.prefetch_related("businesses"),
                                   organization=business.organization, user=request.user, status="active")
    if not membership.all_businesses and not membership.businesses.filter(id=business.id).exists():
        raise PermissionDenied("You do not have access to this business location.")
    if not can(membership, permission):
        raise PermissionDenied(f"You do not have permission: {permission}")
    return membership


class BusinessScopedViewSet(viewsets.ModelViewSet):
    def get_business(self):
        return get_object_or_404(Business, pk=self.kwargs.get("business_pk")) if self.kwargs.get("business_pk") else demo_business()
    def get_queryset(self): return self.queryset.filter(business=self.get_business())
    def perform_create(self, serializer): serializer.save(business=self.get_business())


class BusinessViewSet(viewsets.ModelViewSet):
    queryset = Business.objects.all()
    serializer_class = BusinessSerializer

    @action(detail=True)
    def overview(self, request, pk=None):
        business = self.get_object()
        orders = business.orders.all()
        return Response({
            "business": BusinessSerializer(business).data,
            "metrics": {"revenue": orders.aggregate(v=Sum("total"))["v"] or 0,
                        "orders": orders.count(), "customers": business.customers.count(),
                        "rating": business.reviews.aggregate(v=Avg("rating"))["v"] or 0},
            "active_weather": WeatherEventSerializer(business.weather_events.filter(active=True).first()).data if business.weather_events.filter(active=True).exists() else None,
            "recent_orders": OrderSerializer(orders.order_by("-created_at")[:5], many=True).data,
            "integrations": IntegrationSerializer(business.integrations.all(), many=True).data,
        })

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def launchpad(self, request, pk=None):
        business = self.get_object(); require_business_permission(request, business, "business.manage")
        try: complete_launchpad(business=business, data=request.data)
        except (ValueError, TypeError) as exc: return Response({"detail": str(exc)}, status=400)
        return Response(BusinessSerializer(business).data)

    @action(detail=True, methods=["get"])
    def launch_kit(self, request, pk=None):
        business = self.get_object()
        return Response({"facebook_copy": facebook_launch_copy(business),
                         "website_url": f"/sites/{business.slug}",
                         "qr_target": f"/sites/{business.slug}",
                         "readiness": launch_readiness(business),
                         "flyer": {"headline": business.tagline, "phone": business.phone,
                                   "services": list(business.catalog_items.filter(active=True).values_list("name", flat=True)[:5])}})

    @action(detail=True, methods=["get", "post"], permission_classes=[IsAuthenticated], url_path="fill-calendar")
    def fill_calendar(self, request, pk=None):
        business = self.get_object()
        require_business_permission(request, business, "customers.view" if request.method == "GET" else
                                    ("marketing.publish" if request.data.get("launch") else "marketing.draft"))
        if request.method == "GET":
            preview = preview_calendar_fill(business=business,
                inactive_days=int(request.query_params.get("inactive_days", 90)),
                service=request.query_params.get("service", ""), channel=request.query_params.get("channel", "sms"))
            preview["candidates"] = CustomerSerializer(preview["candidates"], many=True).data
            return Response(preview)
        try:
            target_start = date.fromisoformat(request.data.get("target_start"))
            target_end = date.fromisoformat(request.data.get("target_end"))
            campaign = create_reactivation_campaign(business=business,
                name=request.data.get("name", "Fill My Calendar"), service=request.data.get("service", ""),
                offer=request.data.get("offer", ""), message=request.data.get("message", ""),
                target_start=target_start, target_end=target_end,
                goal_slots=int(request.data.get("goal_slots", 5)), channel=request.data.get("channel", "sms"),
                inactive_days=int(request.data.get("inactive_days", 90)), launch=bool(request.data.get("launch")))
        except (TypeError, ValueError) as exc:
            return Response({"detail": str(exc)}, status=400)
        return Response(ReactivationCampaignSerializer(campaign).data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="run-quote-followups")
    def run_quote_followups(self, request, pk=None):
        business = self.get_object(); require_business_permission(request, business, "jobs.manage")
        sent = send_due_quote_followups(business=business)
        return Response({"sent": sent})


class CatalogItemViewSet(BusinessScopedViewSet): queryset = CatalogItem.objects.all(); serializer_class = CatalogItemSerializer
class CustomerViewSet(BusinessScopedViewSet): queryset = Customer.objects.all(); serializer_class = CustomerSerializer
class OrderViewSet(BusinessScopedViewSet): queryset = Order.objects.select_related("customer"); serializer_class = OrderSerializer
class AppointmentViewSet(BusinessScopedViewSet): queryset = Appointment.objects.select_related("customer"); serializer_class = AppointmentSerializer
class ServiceRequestViewSet(BusinessScopedViewSet):
    queryset = ServiceRequest.objects.select_related("customer").order_by("-created_at")
    serializer_class = ServiceRequestSerializer

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def status(self, request, business_pk=None, pk=None):
        job = self.get_object(); require_business_permission(request, job.business, "jobs.manage")
        job.status = request.data.get("status", job.status); job.save(update_fields=["status", "updated_at"])
        AuditEvent.objects.create(organization=job.business.organization, business=job.business,
                                  action="service_request.status", description=f"{job.service}: {job.status}")
        return Response(self.get_serializer(job).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="quote-options")
    def quote_options(self, request, business_pk=None, pk=None):
        job = self.get_object(); require_business_permission(request, job.business, "jobs.manage")
        options = request.data.get("options", [])
        if not 1 <= len(options) <= 3:
            return Response({"detail": "Provide between one and three quote options."}, status=400)
        try:
            quote = create_option_quote(service_request=job, number=request.data.get("number", f"Q-{str(job.id)[:6].upper()}"),
                options=options, terms=request.data.get("terms", ""),
                deposit_percent=int(request.data.get("deposit_percent", 25)),
                follow_up_days=tuple(int(day) for day in request.data.get("follow_up_days", [1, 3, 7])))
        except (TypeError, ValueError) as exc:
            return Response({"detail": str(exc)}, status=400)
        return Response(QuoteSerializer(quote).data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="quote-followups")
    def quote_followups(self, request, business_pk=None, pk=None):
        job = self.get_object(); require_business_permission(request, job.business, "jobs.manage")
        if not hasattr(job, "quote"):
            return Response({"detail": "Create the quote before scheduling follow-ups."}, status=400)
        try:
            follow_ups = schedule_quote_followups(quote=job.quote,
                days=tuple(int(day) for day in request.data.get("days", [1, 3, 7])))
        except (TypeError, ValueError) as exc:
            return Response({"detail": str(exc)}, status=400)
        return Response(QuoteSerializer(job.quote).data)
class ReviewViewSet(BusinessScopedViewSet): queryset = Review.objects.all(); serializer_class = ReviewSerializer
class IntegrationViewSet(BusinessScopedViewSet): queryset = Integration.objects.all(); serializer_class = IntegrationSerializer
class PortfolioItemViewSet(BusinessScopedViewSet): queryset = PortfolioItem.objects.all().order_by("sort_order"); serializer_class = PortfolioItemSerializer


class MissedCallViewSet(BusinessScopedViewSet):
    queryset = MissedCall.objects.select_related("service_request").order_by("-created_at")
    serializer_class = MissedCallSerializer

    def create(self, request, *args, **kwargs):
        business = self.get_business()
        if request.user.is_authenticated: require_business_permission(request, business, "customers.manage")
        call = capture_missed_call(business=business, provider_call_id=request.data.get("provider_call_id"),
            caller_phone=request.data.get("caller_phone"), caller_name=request.data.get("caller_name", ""))
        return Response(self.get_serializer(call).data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def convert(self, request, business_pk=None, pk=None):
        call = self.get_object(); require_business_permission(request, call.business, "customers.manage")
        lead = convert_missed_call_reply(call=call, reply=request.data.get("reply", ""), service=request.data.get("service", "General service"))
        return Response(ServiceRequestSerializer(lead).data)


class CampaignViewSet(BusinessScopedViewSet):
    queryset = Campaign.objects.all().order_by("-created_at")
    serializer_class = CampaignSerializer

    @action(detail=True, methods=["post"])
    def publish(self, request, business_pk=None, pk=None):
        campaign = self.get_object()
        try: publish_campaign.delay(campaign.pk)
        except Exception:
            campaign.status = "queued_demo"; campaign.save(update_fields=["status", "updated_at"])
        return Response(CampaignSerializer(campaign).data)


class ReactivationCampaignViewSet(BusinessScopedViewSet):
    queryset = ReactivationCampaign.objects.prefetch_related("customers").order_by("-created_at")
    serializer_class = ReactivationCampaignSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def book(self, request, business_pk=None, pk=None):
        campaign = self.get_object(); require_business_permission(request, campaign.business, "jobs.manage")
        customer = get_object_or_404(Customer, id=request.data.get("customer_id"), business=campaign.business)
        starts_at = parse_datetime(request.data.get("starts_at", ""))
        if not starts_at:
            return Response({"detail": "Provide a valid starts_at date and time."}, status=400)
        if timezone.is_naive(starts_at): starts_at = timezone.make_aware(starts_at)
        try: appointment = book_reactivation_customer(campaign=campaign, customer=customer, starts_at=starts_at)
        except ValueError as exc: return Response({"detail": str(exc)}, status=400)
        return Response(AppointmentSerializer(appointment).data, status=201)


class WeatherEventViewSet(BusinessScopedViewSet):
    queryset = WeatherEvent.objects.all().order_by("-created_at")
    serializer_class = WeatherEventSerializer

    def create(self, request, *args, **kwargs):
        business = self.get_business()
        mode = request.data.get("mode", "closed")
        event = activate_weather_mode(business=business, mode=mode,
            headline=request.data.get("headline", ""), public_message=request.data.get("public_message", ""),
            hours_override=request.data.get("hours_override", ""),
            pause_delivery=request.data.get("pause_delivery", mode != "emergency_service"),
            reschedule_appointments=request.data.get("reschedule_appointments", False),
            notify_customers=request.data.get("notify_customers", True),
            notify_employees=request.data.get("notify_employees", True),
            publish_channels=request.data.get("publish_channels", ["website", "google", "facebook", "sms"]))
        return Response(self.get_serializer(event).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def end(self, request, business_pk=None, pk=None):
        event = self.get_object(); end_weather_mode(event)
        return Response(self.get_serializer(event).data)


@api_view(["GET"])
def bootstrap(request):
    business = demo_business()
    if not business: return Response({"ready": False, "message": "Run python manage.py seed_demo"}, status=503)
    orders = business.orders.select_related("customer")
    return Response({
        "ready": True, "business": BusinessSerializer(business).data,
        "metrics": {"revenue": orders.aggregate(v=Sum("total"))["v"] or 0, "orders": orders.count(),
                    "customers": business.customers.count(), "rating": business.reviews.aggregate(v=Avg("rating"))["v"] or 0},
        "catalog": CatalogItemSerializer(business.catalog_items.all(), many=True).data,
        "customers_detail": CustomerSerializer(business.customers.order_by("name")[:100], many=True).data,
        "orders": OrderSerializer(orders.order_by("-created_at"), many=True).data,
        "reviews": ReviewSerializer(business.reviews.order_by("-created_at"), many=True).data,
        "campaigns": CampaignSerializer(business.campaigns.order_by("-created_at"), many=True).data,
        "integrations": IntegrationSerializer(business.integrations.all(), many=True).data,
        "weather": WeatherEventSerializer(business.weather_events.order_by("-created_at")[:10], many=True).data,
        "appointments": AppointmentSerializer(business.appointments.order_by("starts_at")[:20], many=True).data,
        "leads": ServiceRequestSerializer(business.service_requests.order_by("-created_at")[:30], many=True).data,
        "missed_calls": MissedCallSerializer(business.missed_calls.order_by("-created_at")[:10], many=True).data,
        "reactivation_campaigns": ReactivationCampaignSerializer(business.reactivation_campaigns.order_by("-created_at")[:10], many=True).data,
        "audit": AuditEventSerializer(AuditEvent.objects.filter(business=business).order_by("-created_at")[:20], many=True).data,
    })


@api_view(["POST"])
def subscription_checkout(request):
    serializer = SubscriptionLeadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    lead = serializer.save(status="demo_checkout_ready")
    return Response({"lead": SubscriptionLeadSerializer(lead).data,
                     "checkout_url": "/subscribe/success?demo=true",
                     "message": "Demo checkout created. Add Stripe credentials to accept payment."}, status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def organization_team(request, organization_id):
    membership = require_org_permission(request, organization_id, "team.manage")
    organization = membership.organization
    members = Membership.objects.filter(organization=organization).select_related("user").prefetch_related("businesses")
    invitations = organization.invitations.filter(status="pending").order_by("-created_at")
    return Response({"organization": {"id": organization.id, "name": organization.name},
                     "members": MembershipSerializer(members, many=True).data,
                     "invitations": OrganizationInvitationSerializer(invitations, many=True).data,
                     "roles": {role: sorted(values) for role, values in ROLE_DEFAULTS.items()},
                     "permission_catalog": PERMISSIONS})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def organization_invite(request, organization_id):
    inviter = require_org_permission(request, organization_id, "team.manage")
    role = request.data.get("role", "viewer")
    if role not in ROLE_DEFAULTS or (role == "owner" and inviter.role != "owner"):
        return Response({"detail": "That role cannot be assigned."}, status=400)
    try:
        invitation = create_invitation(organization=inviter.organization, email=request.data.get("email", ""),
            role=role, invited_by=request.user, name=request.data.get("name", ""),
            job_title=request.data.get("job_title", ""), all_businesses=request.data.get("all_businesses", True),
            business_ids=request.data.get("business_ids", []), permission_overrides=request.data.get("permission_overrides", {}))
    except ValidationError as exc:
        return Response({"detail": exc.messages}, status=400)
    AuditEvent.objects.create(organization=inviter.organization, actor=request.user.email or request.user.username,
                              action="team.invited", description=f"Invited {invitation.email} as {invitation.get_role_display()}")
    return Response(OrganizationInvitationSerializer(invitation).data, status=201)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def organization_member(request, organization_id, membership_id):
    actor = require_org_permission(request, organization_id, "team.manage")
    target = get_object_or_404(Membership, id=membership_id, organization_id=organization_id)
    if target.role == "owner" and actor.role != "owner":
        raise PermissionDenied("Only an owner can change an owner's access.")
    role = request.data.get("role", target.role)
    if role not in ROLE_DEFAULTS or (role == "owner" and actor.role != "owner"):
        return Response({"detail": "That role cannot be assigned."}, status=400)
    overrides = request.data.get("permission_overrides", target.permission_overrides)
    requested_status = request.data.get("status", target.status)
    if target.role == "owner" and (role != "owner" or requested_status != "active"):
        active_owners = Membership.objects.filter(organization_id=organization_id, role="owner", status="active").count()
        if active_owners <= 1:
            return Response({"detail": "An organization must keep at least one active owner."}, status=400)
    try: validate_overrides(overrides)
    except ValidationError as exc: return Response({"detail": exc.messages}, status=400)
    target.role = role; target.job_title = request.data.get("job_title", target.job_title)
    target.status = requested_status; target.all_businesses = request.data.get("all_businesses", target.all_businesses)
    target.permission_overrides = overrides
    target.save(update_fields=["role", "job_title", "status", "all_businesses", "permission_overrides", "updated_at"])
    if not target.all_businesses and "business_ids" in request.data:
        target.businesses.set(target.organization.businesses.filter(id__in=request.data["business_ids"]))
    AuditEvent.objects.create(organization=target.organization, actor=request.user.email or request.user.username,
                              action="team.permissions_updated", description=f"Updated access for {target.user.email or target.user.username}")
    return Response(MembershipSerializer(target).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def revoke_invitation(request, organization_id, invitation_id):
    actor = require_org_permission(request, organization_id, "team.manage")
    invitation = get_object_or_404(OrganizationInvitation, id=invitation_id, organization=actor.organization, status="pending")
    invitation.status = "revoked"; invitation.save(update_fields=["status", "updated_at"])
    return Response({"status": "revoked"})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def accept_organization_invitation(request, token):
    invitation = get_object_or_404(OrganizationInvitation, token=token)
    try: membership = accept_invitation(invitation=invitation, user=request.user)
    except ValidationError as exc: return Response({"detail": exc.messages}, status=400)
    return Response(MembershipSerializer(membership).data)


@api_view(["GET"])
def public_business(request, slug):
    business = get_object_or_404(Business, slug=slug)
    return Response({"business": BusinessSerializer(business).data,
        "services": CatalogItemSerializer(business.catalog_items.filter(active=True), many=True).data,
        "reviews": ReviewSerializer(business.reviews.order_by("-created_at")[:6], many=True).data,
        "portfolio": PortfolioItemSerializer(business.portfolio_items.order_by("sort_order")[:12], many=True).data})


@api_view(["POST"])
def public_service_request(request, slug):
    business = get_object_or_404(Business, slug=slug)
    email = request.data.get("email", "").strip().lower()
    phone = request.data.get("phone", "").strip()
    if not request.data.get("name") or not (email or phone):
        return Response({"detail": "Name and either email or phone are required."}, status=400)
    customer, _ = Customer.objects.get_or_create(business=business, email=email,
        defaults={"name": request.data["name"], "phone": phone, "sms_opt_in": bool(request.data.get("sms_opt_in"))})
    job = ServiceRequest.objects.create(business=business, customer=customer,
        request_type=request.data.get("request_type", "quote"), service=request.data.get("service", "General service"),
        description=request.data.get("description", ""), service_address=request.data.get("service_address", ""),
        preferred_date=request.data.get("preferred_date") or None, preferred_time=request.data.get("preferred_time", ""),
        photo_urls=request.data.get("photo_urls", []))
    AuditEvent.objects.create(organization=business.organization, business=business, action="service_request.created",
                              description=f"New {job.get_request_type_display()} from {customer.name}")
    return Response(ServiceRequestSerializer(job).data, status=201)


@api_view(["POST"])
def public_project_photo(request, token):
    job = get_object_or_404(ServiceRequest, portal_token=token)
    upload = request.FILES.get("file")
    if not upload:
        return Response({"detail": "Choose a file."}, status=400)
    if upload.size > 10 * 1024 * 1024:
        return Response({"detail": "Photos must be 10 MB or smaller."}, status=400)
    if getattr(upload, "content_type", "") not in {"image/jpeg", "image/png", "image/webp"}:
        return Response({"detail": "Use a JPEG, PNG, or WebP image."}, status=400)
    if job.photos.count() >= 8:
        return Response({"detail": "A request can contain up to eight photos."}, status=400)
    photo = ProjectPhoto.objects.create(service_request=job, file=upload,
        caption=request.data.get("caption", ""), uploaded_by_customer=True)
    return Response({"id": photo.id, "url": request.build_absolute_uri(photo.file.url)}, status=201)


@api_view(["GET", "POST"])
def customer_portal(request, token):
    job = get_object_or_404(ServiceRequest.objects.select_related("business", "customer"), portal_token=token)
    if request.method == "POST":
        action_name = request.data.get("action")
        if action_name == "accept_quote" and hasattr(job, "quote"):
            option_id = request.data.get("option_id")
            if option_id and job.quote.options.exists():
                option = get_object_or_404(QuoteOption, id=option_id, quote=job.quote)
                try: approve_quote_option(quote=job.quote, option=option)
                except ValueError as exc: return Response({"detail": str(exc)}, status=400)
            elif job.quote.options.exists():
                return Response({"detail": "Choose a quote option."}, status=400)
            else:
                job.quote.status = "accepted"; job.quote.approved_at = timezone.now()
                job.quote.deposit_amount = (job.quote.total * job.quote.deposit_percent / 100)
                job.quote.deposit_status = "requested" if job.quote.deposit_amount else "not_required"
                job.quote.next_follow_up_at = None
                job.quote.save(update_fields=["status", "approved_at", "deposit_amount", "deposit_status", "next_follow_up_at", "updated_at"])
                job.quote.follow_ups.filter(status="scheduled").update(status="cancelled")
                job.status = "quote_accepted"; job.save(update_fields=["status", "updated_at"])
        elif action_name == "pay_deposit" and hasattr(job, "quote"):
            try: record_quote_deposit(quote=job.quote, payment_reference=request.data.get("payment_reference", "demo-payment"))
            except ValueError as exc: return Response({"detail": str(exc)}, status=400)
        elif action_name == "schedule_job" and hasattr(job, "quote"):
            starts_at = parse_datetime(request.data.get("starts_at", ""))
            if not starts_at: return Response({"detail": "Choose a valid appointment time."}, status=400)
            if timezone.is_naive(starts_at): starts_at = timezone.make_aware(starts_at)
            if job.quote.deposit_amount and job.quote.deposit_status != "paid":
                return Response({"detail": "Pay the requested deposit before scheduling."}, status=400)
            try: schedule_approved_quote(quote=job.quote, starts_at=starts_at)
            except ValueError as exc: return Response({"detail": str(exc)}, status=400)
        elif action_name == "add_note":
            job.customer_notes = request.data.get("note", ""); job.save(update_fields=["customer_notes", "updated_at"])
    return Response({"business": BusinessSerializer(job.business).data, "request": ServiceRequestSerializer(job).data})


@api_view(["GET"])
def health(request): return Response({"status": "ok", "service": "locallift-api"})
