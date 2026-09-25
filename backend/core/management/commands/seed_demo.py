from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import (Appointment, AuditEvent, Business, Campaign, CatalogItem, Customer,
                         Integration, Membership, MissedCall, Order, Organization, PortfolioItem,
                         Quote, QuoteOption, Review, ServiceRequest)
from core.services import capture_missed_call, schedule_quote_followups


class Command(BaseCommand):
    help = "Create or refresh the safe LocalLift demonstration tenant"

    def handle(self, *args, **options):
        user, created = get_user_model().objects.get_or_create(username="admin@locallift.local", defaults={"email": "admin@locallift.local", "is_staff": True, "is_superuser": True})
        if created: user.set_password("LocalLiftDemo123!"); user.save()
        org, _ = Organization.objects.get_or_create(slug="main-street-demo", defaults={"name": "Main Street Local Group", "plan": "growth"})
        Membership.objects.get_or_create(organization=org, user=user, defaults={"role": "owner"})
        business, _ = Business.objects.get_or_create(slug="main-street-kitchen", defaults={
            "organization": org, "name": "Main Street Kitchen", "business_type": "restaurant",
            "tagline": "Big flavor. Local heart.", "description": "Fresh local favorites made for family and friends in Mathiston, Mississippi.",
            "phone": "662-555-0100", "email": "hello@mainstreetkitchen.demo", "street": "10 Main Street",
            "city": "Mathiston", "state": "MS", "postal_code": "39752",
            "hours": {"Mon–Thu": "11am–9pm", "Fri–Sat": "11am–10pm", "Sun": "11am–3pm"},
            "social_links": {"facebook": "https://facebook.com", "instagram": "https://instagram.com"},
            "brand": {"primary": "#0754d8", "accent": "#ef233c"}})
        items = [
            ("Main Street Burger", "Two smashed patties, American cheese, pickles, and house sauce.", "Burgers", "12.99"),
            ("Hot Honey Chicken", "Crispy chicken, hot honey glaze, slaw, and pickles.", "Favorites", "13.49"),
            ("Loaded Fries", "Seasoned fries with cheese, bacon, scallions, and ranch.", "Sides", "8.99"),
            ("Family Supper", "Four entrees, two large sides, and four drinks.", "Family Meals", "49.99"),
            ("Chocolate Pie", "A generous slice of chocolate cream pie.", "Desserts", "6.49"),
            ("Sweet Tea", "Fresh-brewed Southern sweet tea.", "Drinks", "2.99")]
        for name, description, category, price in items:
            CatalogItem.objects.get_or_create(business=business, name=name, defaults={"description": description, "category": category, "price": Decimal(price)})
        customer, _ = Customer.objects.get_or_create(business=business, email="jamie@example.com", defaults={"name": "Jamie Carter", "phone": "662-555-0188", "loyalty_points": 84, "sms_opt_in": True})
        Order.objects.get_or_create(business=business, customer=customer, total=Decimal("35.47"), defaults={"status": "confirmed", "items": [{"name": "Main Street Burger", "quantity": 2}, {"name": "Loaded Fries", "quantity": 1}]})
        Appointment.objects.get_or_create(business=business, customer=customer, service="Catering consultation", starts_at=timezone.now() + timedelta(days=2))
        Review.objects.get_or_create(business=business, customer_name="Emily R.", defaults={"rating": 5, "comment": "Friendly people, great food, and the easiest way to order locally.", "source": "google"})
        for provider, account in [("google", "Main Street Kitchen"), ("facebook", "Main Street Kitchen"), ("instagram", "@mainstreetkitchen"), ("twilio", "Demo messaging")]:
            Integration.objects.get_or_create(business=business, provider=provider, defaults={"status": "demo", "external_account_name": account})
        Campaign.objects.get_or_create(business=business, title="Friday Family Supper", defaults={"content": "Friday is handled. Order our Family Supper and spend more time together.", "platforms": ["google", "facebook", "instagram"], "status": "draft"})
        AuditEvent.objects.get_or_create(organization=org, business=business, action="demo.seeded", defaults={"description": "LocalLift demo tenant initialized"})
        service_demos = [
            ("Tollison Painting & Repair", "tollison-painting", "painting", "Clean lines. Honest work. Local people.",
             [("Interior Painting", "Rooms, trim, ceilings, and complete interiors.", "Painting", "0.00"),
              ("Exterior Painting", "Siding, brick, shutters, and exterior trim.", "Painting", "0.00"),
              ("Drywall Repair", "Patch holes and repair damaged drywall before painting.", "Repairs", "0.00")]),
            ("Choctaw Lawn Co.", "choctaw-lawn-co", "lawn_care", "Reliable yard care without the runaround.",
             [("Yard Mowing", "Mowing, trimming, edging, and cleanup.", "Lawn Care", "45.00"),
              ("Seasonal Cleanup", "Leaves, limbs, beds, and storm cleanup.", "Cleanup", "0.00"),
              ("Recurring Service", "Weekly or biweekly lawn maintenance.", "Plans", "0.00")]),
            ("Red Hills Construction", "red-hills-construction", "construction", "Built right. Built local.",
             [("Remodeling", "Kitchens, bathrooms, additions, and whole-home updates.", "Construction", "0.00"),
              ("Decks & Porches", "Custom outdoor spaces designed for your home.", "Construction", "0.00"),
              ("Repair Estimate", "On-site evaluation for residential repairs.", "Estimates", "0.00")]),
        ]
        for company_name, slug, business_type, tagline, services in service_demos:
            company, _ = Business.objects.get_or_create(slug=slug, defaults={
                "organization": org, "name": company_name, "business_type": business_type, "tagline": tagline,
                "description": "Locally owned service for families and businesses across Mathiston and surrounding communities.",
                "phone": "662-555-0147", "email": f"hello@{slug}.demo", "city": "Mathiston", "state": "MS", "postal_code": "39752",
                "hours": {"Monday–Friday": "7am–6pm", "Saturday": "By appointment", "Sunday": "Closed"},
                "brand": {"primary": "#0754d8", "accent": "#ef233c"}})
            for item_name, item_description, category, price in services:
                CatalogItem.objects.get_or_create(business=company, name=item_name,
                    defaults={"description": item_description, "category": category, "price": Decimal(price)})
        painter = Business.objects.get(slug="tollison-painting")
        painter.website_template = "bold_trade"; painter.service_area_cities = ["Mathiston", "Eupora", "Ackerman", "Starkville"]
        painter.service_radius_miles = 45; painter.free_travel_miles = 15; painter.travel_fee = Decimal("25.00")
        painter.logo_text = "TP"; painter.onboarding_completed = True; painter.onboarding_stage = "published"
        painter.save()
        for provider, account in [("google", "Tollison Painting & Repair"), ("facebook", "Tollison Painting & Repair"),
                                  ("instagram", "@tollisonpainting"), ("twilio", "Demo missed-call line")]:
            Integration.objects.get_or_create(business=painter, provider=provider, defaults={"status": "demo", "external_account_name": account})
        lead, _ = Customer.objects.get_or_create(business=painter, email="sarah@example.com",
            defaults={"name": "Sarah Johnson", "phone": "662-555-0199", "sms_opt_in": True})
        request, _ = ServiceRequest.objects.get_or_create(business=painter, customer=lead, service="Interior Painting",
            defaults={"request_type": "quote", "description": "Paint living room, hallway, and trim.",
                      "service_address": "125 County Road, Mathiston, MS", "status": "quote_ready"})
        quote, _ = Quote.objects.get_or_create(service_request=request, defaults={"number": "Q-1001",
            "line_items": [{"description": "Preparation and repairs", "amount": "350.00"}, {"description": "Interior painting labor and materials", "amount": "1850.00"}],
            "subtotal": Decimal("2200.00"), "total": Decimal("2200.00"), "status": "sent",
            "terms": "Price includes standard paint and surface preparation. 25% deposit due when scheduled."})
        if not quote.options.exists():
            options = [
                ("Good", "Refresh walls with quality contractor-grade paint.", "1650.00", False),
                ("Better", "Recommended: walls, trim, repairs, and premium washable paint.", "2200.00", True),
                ("Best", "Premium finish plus ceilings, two accent areas, and extended touch-up coverage.", "2950.00", False),
            ]
            for index, (name, description, total, recommended) in enumerate(options):
                QuoteOption.objects.create(quote=quote, name=name, description=description,
                    line_items=[{"description": description, "amount": total}], total=Decimal(total),
                    recommended=recommended, sort_order=index)
        if not quote.follow_ups.exists():
            schedule_quote_followups(quote=quote)
        Review.objects.get_or_create(business=painter, customer_name="Emily R.", defaults={"rating": 5,
            "comment": "They showed up when they said they would, kept everything clean, and the rooms look brand new.",
            "source": "google"})
        Campaign.objects.get_or_create(business=painter, title="Fall Exterior Openings", defaults={
            "content": "A few exterior painting spots are open before colder weather arrives.",
            "platforms": ["google", "facebook"], "status": "draft"})
        past_customers = [
            ("Linda Carter", "linda@example.com", "662-555-0120", "Interior Painting", 190, "850.00", True),
            ("James Brooks", "james@example.com", "662-555-0121", "Exterior Painting", 240, "1600.00", True),
            ("Angela Reed", "angela@example.com", "662-555-0122", "Pressure Washing", 125, "325.00", True),
            ("Tom Harris", "tom@example.com", "662-555-0123", "Drywall Repair", 210, "475.00", True),
            ("Privacy First", "private@example.com", "662-555-0124", "Interior Painting", 300, "900.00", False),
        ]
        for name, email, phone, preferred_service, days_ago, value, consent in past_customers:
            Customer.objects.update_or_create(business=painter, email=email, defaults={"name": name, "phone": phone,
                "sms_opt_in": consent, "marketing_opt_in": consent,
                "last_service_at": timezone.now() - timedelta(days=days_ago),
                "preferred_service": preferred_service, "estimated_customer_value": Decimal(value),
                "tags": [preferred_service, "past customer"]})
        PortfolioItem.objects.get_or_create(business=painter, title="Living room transformation", defaults={
            "description": "Repaired damaged walls and replaced dark gray with a warm, bright finish.", "service": "Interior Painting", "featured": True,
            "before_image_url": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?auto=format&fit=crop&w=900&q=80",
            "after_image_url": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=900&q=80"})
        PortfolioItem.objects.get_or_create(business=painter, title="Exterior refresh", defaults={
            "description": "Prepared and repainted siding, shutters, and porch trim.", "service": "Exterior Painting",
            "before_image_url": "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?auto=format&fit=crop&w=900&q=80",
            "after_image_url": "https://images.unsplash.com/photo-1570129477492-45c003edd2be?auto=format&fit=crop&w=900&q=80"})
        if not Appointment.objects.filter(business=painter, customer=lead, service="Interior Painting – site visit").exists():
            Appointment.objects.create(business=painter, customer=lead, service="Interior Painting – site visit",
                starts_at=timezone.now() + timedelta(days=3, hours=2), service_request=request, status="confirmed")
        extra_leads = [
            ("Robert Lee", "robert@example.com", "662-555-0177", "Exterior Painting",
             "Need a quote for shutters and porch trim in Eupora.", "Eupora, MS", "missed_call", 2),
            ("Amanda Davis", "amanda@example.com", "662-555-0166", "Drywall Repair",
             "Repair a water-damaged ceiling area before painting.", "Mathiston, MS", "facebook", 5),
        ]
        for name, email, phone, service, description, address, source, days_ahead in extra_leads:
            extra_customer, _ = Customer.objects.get_or_create(business=painter, email=email,
                defaults={"name": name, "phone": phone, "sms_opt_in": True})
            extra_request, _ = ServiceRequest.objects.get_or_create(business=painter, customer=extra_customer,
                service=service, defaults={"request_type": "quote", "description": description,
                "service_address": address, "source": source, "status": "contacted"})
            if not Appointment.objects.filter(business=painter, customer=extra_customer, service=f"{service} estimate").exists():
                Appointment.objects.create(business=painter, customer=extra_customer, service=f"{service} estimate",
                    starts_at=timezone.now() + timedelta(days=days_ahead, hours=1),
                    service_request=extra_request, status="booked")
        call = capture_missed_call(business=painter, provider_call_id="demo-call-1001", caller_phone="662-555-0177", caller_name="Robert Lee")
        if not call.customer_reply:
            call.customer_reply = "Need a quote to paint a bedroom in Eupora."; call.status = "replied"; call.save()
        self.stdout.write(self.style.SUCCESS(f"Demo ready: {painter.name} ({painter.id})"))
