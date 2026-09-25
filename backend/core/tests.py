from decimal import Decimal
from datetime import timedelta
import tempfile
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient
from core.models import (Appointment, Business, CatalogItem, Customer, Membership, MissedCall, Organization,
                         OrganizationInvitation, PortfolioItem, Quote, QuoteFollowUp, QuoteOption,
                         ReactivationCampaign, ServiceRequest)
from core.permissions import accept_invitation, can, create_invitation, effective_permissions
from core.services import (activate_weather_mode, approve_quote_option, calculate_travel_fee,
    book_reactivation_customer, capture_missed_call, complete_launchpad, convert_missed_call_reply,
    create_option_quote, create_reactivation_campaign, end_weather_mode, facebook_launch_copy,
    launch_readiness, preview_calendar_fill, reactivation_candidates, record_quote_deposit,
    schedule_approved_quote, schedule_quote_followups, send_due_quote_followups)

class WeatherModeTests(TestCase):
    def setUp(self):
        org = Organization.objects.create(name="Test", slug="test")
        self.business = Business.objects.create(organization=org, name="Test Shop", slug="test-shop")

    def test_weather_mode_updates_business_and_creates_campaign(self):
        event = activate_weather_mode(business=self.business, mode="closed", pause_delivery=True)
        self.business.refresh_from_db()
        self.assertTrue(event.active)
        self.assertTrue(self.business.delivery_paused)
        self.assertEqual(self.business.campaigns.count(), 1)
        end_weather_mode(event)
        self.business.refresh_from_db()
        self.assertFalse(self.business.delivery_paused)


class CustomerPortalTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.org = Organization.objects.create(name="Local Services", slug="local-services")
        self.business = Business.objects.create(
            organization=self.org, name="Tollison Painting", slug="tollison-painting", business_type="painting"
        )
        self.other_business = Business.objects.create(
            organization=self.org, name="Choctaw Lawn Co", slug="choctaw-lawn", business_type="lawn_care"
        )

    def test_public_customer_can_submit_quote_request(self):
        response = self.client.post("/api/public/businesses/tollison-painting/request/", {
            "name": "Sarah Johnson", "email": "sarah@example.com", "phone": "662-555-0111",
            "request_type": "quote", "service": "Interior Painting",
            "description": "Living room and hallway", "service_address": "125 Main St, Mathiston, MS",
            "preferred_date": "2026-10-15", "sms_opt_in": True,
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(ServiceRequest.objects.count(), 1)
        job = ServiceRequest.objects.get()
        self.assertEqual(job.business, self.business)
        self.assertEqual(job.customer.email, "sarah@example.com")
        self.assertIn(str(job.portal_token), response.data["portal_url"])

    def test_request_is_scoped_to_correct_business(self):
        response = self.client.post("/api/public/businesses/choctaw-lawn/request/", {
            "name": "Lee", "phone": "662-555-0122", "service": "Yard Mowing", "description": "Two-acre yard"
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(ServiceRequest.objects.get().business, self.other_business)
        self.assertFalse(self.business.service_requests.exists())

    def test_portal_token_returns_only_its_job(self):
        customer = Customer.objects.create(business=self.business, name="Sarah", email="sarah@example.com")
        job = ServiceRequest.objects.create(business=self.business, customer=customer, service="Painting", description="Kitchen")
        response = self.client.get(f"/api/portal/{job.portal_token}/", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["request"]["id"], str(job.id))
        self.assertEqual(response.data["business"]["slug"], "tollison-painting")

    def test_customer_can_accept_sent_quote(self):
        customer = Customer.objects.create(business=self.business, name="Sarah", email="sarah@example.com")
        job = ServiceRequest.objects.create(business=self.business, customer=customer, service="Painting", description="Kitchen", status="quote_ready")
        quote = Quote.objects.create(service_request=job, number="Q-1001", subtotal=Decimal("2200"), total=Decimal("2200"), status="sent")
        response = self.client.post(f"/api/portal/{job.portal_token}/", {"action": "accept_quote"}, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        quote.refresh_from_db(); job.refresh_from_db()
        self.assertEqual(quote.status, "accepted")
        self.assertEqual(job.status, "quote_accepted")

    def test_public_request_requires_contact_method(self):
        response = self.client.post("/api/public/businesses/tollison-painting/request/", {
            "name": "No Contact", "service": "Painting", "description": "Help"
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 400)


class SubscriptionPlanTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_small_business_plan_is_accepted(self):
        response = self.client.post("/api/subscriptions/checkout/", {
            "business_name": "Mathiston Hardware", "contact_name": "Alex Owner",
            "email": "alex@example.com", "business_type": "retail", "plan": "small_business",
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["lead"]["plan"], "small_business")

    def test_unknown_subscription_plan_is_rejected(self):
        response = self.client.post("/api/subscriptions/checkout/", {
            "business_name": "Mathiston Hardware", "contact_name": "Alex Owner",
            "email": "alex@example.com", "business_type": "retail", "plan": "made_up_plan",
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 400)


class OrganizationUserPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.org = Organization.objects.create(name="Tollison Services", slug="tollison-services")
        self.business = Business.objects.create(organization=self.org, name="Tollison Painting", slug="team-painting", business_type="painting")
        users = get_user_model()
        self.owner = users.objects.create_user("owner@example.com", email="owner@example.com", password="test")
        self.marketer = users.objects.create_user("marketing@example.com", email="marketing@example.com", password="test")
        self.owner_membership = Membership.objects.create(organization=self.org, user=self.owner, role="owner")
        self.marketing_membership = Membership.objects.create(organization=self.org, user=self.marketer, role="marketing")

    def test_marketing_role_can_draft_but_cannot_publish(self):
        self.assertTrue(can(self.marketing_membership, "marketing.draft"))
        self.assertFalse(can(self.marketing_membership, "marketing.publish"))
        self.assertNotIn("customers.view", effective_permissions(self.marketing_membership))

    def test_owner_can_grant_publish_override(self):
        self.marketing_membership.permission_overrides = {"marketing.publish": True}
        self.marketing_membership.save()
        self.assertTrue(can(self.marketing_membership, "marketing.publish"))

    def test_owner_cannot_remove_own_critical_permissions(self):
        self.owner_membership.permission_overrides = {"team.manage": False, "billing.manage": False}
        self.owner_membership.save()
        self.assertTrue(can(self.owner_membership, "team.manage"))
        self.assertTrue(can(self.owner_membership, "billing.manage"))

    def test_unauthenticated_user_cannot_view_team(self):
        response = self.client.get(f"/api/organizations/{self.org.id}/team/", HTTP_HOST="localhost")
        self.assertIn(response.status_code, [401, 403])

    def test_owner_can_invite_marketing_helper(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post(f"/api/organizations/{self.org.id}/invitations/", {
            "name": "Jamie Helper", "email": "jamie@example.com", "role": "marketing",
            "permission_overrides": {"marketing.publish": False},
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 201)
        invitation = OrganizationInvitation.objects.get(email="jamie@example.com")
        self.assertEqual(invitation.role, "marketing")
        self.assertEqual(invitation.invited_by, self.owner)

    def test_marketing_helper_cannot_manage_team(self):
        self.client.force_authenticate(self.marketer)
        response = self.client.post(f"/api/organizations/{self.org.id}/invitations/", {
            "email": "someone@example.com", "role": "viewer",
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 403)

    def test_last_owner_cannot_be_deactivated(self):
        self.client.force_authenticate(self.owner)
        response = self.client.patch(
            f"/api/organizations/{self.org.id}/members/{self.owner_membership.id}/",
            {"status": "inactive"}, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 400)
        self.owner_membership.refresh_from_db()
        self.assertEqual(self.owner_membership.status, "active")

    def test_invited_user_can_accept_matching_email(self):
        invitation = create_invitation(organization=self.org, email="helper@example.com", role="operations", invited_by=self.owner)
        helper = get_user_model().objects.create_user("helper@example.com", email="helper@example.com", password="test")
        membership = accept_invitation(invitation=invitation, user=helper)
        invitation.refresh_from_db()
        self.assertEqual(membership.role, "operations")
        self.assertEqual(invitation.status, "accepted")
        self.assertTrue(can(membership, "jobs.manage"))

    def test_expired_invitation_is_rejected(self):
        invitation = create_invitation(organization=self.org, email="late@example.com", role="viewer", invited_by=self.owner)
        invitation.expires_at = timezone.now() - timedelta(minutes=1); invitation.save()
        late_user = get_user_model().objects.create_user("late@example.com", email="late@example.com", password="test")
        with self.assertRaises(ValidationError):
            accept_invitation(invitation=invitation, user=late_user)


class LaunchPadFeatureTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.org = Organization.objects.create(name="Launch Test", slug="launch-test")
        self.business = Business.objects.create(organization=self.org, name="Weekend Painter", slug="weekend-painter",
            business_type="painting", city="Mathiston", free_travel_miles=15, service_radius_miles=45, travel_fee=Decimal("25"))
        self.user = get_user_model().objects.create_user("launch@example.com", email="launch@example.com", password="test")
        Membership.objects.create(organization=self.org, user=self.user, role="owner")
        self.customer = Customer.objects.create(business=self.business, name="Customer", phone="662-555-0101")

    def test_launchpad_publishes_business_and_services(self):
        complete_launchpad(business=self.business, data={"name": "Tollison Painting", "website_template": "bold_trade",
            "service_area_cities": ["Mathiston", "Eupora"], "brand": {"primary": "#0754d8"},
            "services": [{"name": "Interior Painting", "pricing_type": "free_estimate"}]})
        self.business.refresh_from_db()
        self.assertTrue(self.business.onboarding_completed)
        self.assertEqual(self.business.website_template, "bold_trade")
        self.assertEqual(self.business.service_area_cities, ["Mathiston", "Eupora"])
        self.assertTrue(CatalogItem.objects.filter(business=self.business, name="Interior Painting").exists())

    def test_unknown_template_is_rejected(self):
        with self.assertRaises(ValueError):
            complete_launchpad(business=self.business, data={"website_template": "unsafe-template"})

    def test_rural_travel_fee_respects_free_zone(self):
        self.assertEqual(calculate_travel_fee(self.business, 12), Decimal("0.00"))
        self.assertEqual(calculate_travel_fee(self.business, 27), Decimal("25"))

    def test_facebook_launch_copy_contains_services_and_area(self):
        CatalogItem.objects.create(business=self.business, name="Exterior Painting", price=0)
        self.business.service_area_cities = ["Mathiston", "Eupora"]; self.business.save()
        copy = facebook_launch_copy(self.business)
        self.assertIn("Exterior Painting", copy)
        self.assertIn("Mathiston", copy)
        self.assertIn("/sites/weekend-painter", copy)

    def test_three_option_quote_can_be_approved(self):
        job = ServiceRequest.objects.create(business=self.business, customer=self.customer, service="Painting", description="Three rooms")
        quote = create_option_quote(service_request=job, number="Q-3", options=[
            {"name": "Good", "total": "1200.00"}, {"name": "Better", "total": "1800.00", "recommended": True},
            {"name": "Best", "total": "2400.00"}])
        option = quote.options.get(name="Better")
        approve_quote_option(quote=quote, option=option)
        quote.refresh_from_db(); job.refresh_from_db()
        self.assertEqual(quote.accepted_option, option)
        self.assertEqual(quote.total, Decimal("1800.00"))
        self.assertEqual(job.status, "quote_accepted")

    def test_missed_call_is_idempotent_and_converts_to_one_lead(self):
        call1 = capture_missed_call(business=self.business, provider_call_id="call-1", caller_phone="662-555-0199")
        call2 = capture_missed_call(business=self.business, provider_call_id="call-1", caller_phone="662-555-0199")
        self.assertEqual(call1.id, call2.id)
        lead1 = convert_missed_call_reply(call=call1, reply="Need a room painted", service="Interior Painting")
        call1.refresh_from_db()
        lead2 = convert_missed_call_reply(call=call1, reply="Duplicate", service="Other")
        self.assertEqual(lead1.id, lead2.id)
        self.assertEqual(lead1.source, "missed_call")

    def test_public_profile_includes_portfolio(self):
        PortfolioItem.objects.create(business=self.business, title="Kitchen refresh", featured=True)
        response = self.client.get("/api/public/businesses/weekend-painter/", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["portfolio"][0]["title"], "Kitchen refresh")


class ProjectPhotoUploadTests(TestCase):
    def setUp(self):
        self.temp_media = tempfile.TemporaryDirectory()
        self.override = override_settings(MEDIA_ROOT=self.temp_media.name)
        self.override.enable()
        org = Organization.objects.create(name="Photos", slug="photos")
        business = Business.objects.create(organization=org, name="Photo Pro", slug="photo-pro")
        customer = Customer.objects.create(business=business, name="Customer", phone="662-555-0102")
        self.job = ServiceRequest.objects.create(business=business, customer=customer, service="Repair", description="See photos")
        self.client = APIClient()

    def tearDown(self):
        self.override.disable(); self.temp_media.cleanup()

    def test_customer_can_upload_project_photo_with_portal_token(self):
        photo = SimpleUploadedFile("wall.jpg", b"fake-image-content", content_type="image/jpeg")
        response = self.client.post(f"/api/public/requests/{self.job.portal_token}/photos/", {"file": photo}, format="multipart", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.job.photos.count(), 1)

    def test_non_image_upload_is_rejected(self):
        document = SimpleUploadedFile("notes.txt", b"not an image", content_type="text/plain")
        response = self.client.post(f"/api/public/requests/{self.job.portal_token}/photos/", {"file": document}, format="multipart", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 400)


class QuoteToCashTests(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="Quote Co", slug="quote-co")
        self.business = Business.objects.create(organization=self.org, name="Quote Co", slug="quote-business", city="Mathiston")
        self.customer = Customer.objects.create(business=self.business, name="Sarah Johnson", phone="662-555-0100", sms_opt_in=True)
        self.job = ServiceRequest.objects.create(business=self.business, customer=self.customer, service="Interior Painting", description="Three rooms")
        self.quote = create_option_quote(service_request=self.job, number="Q-2001", deposit_percent=25,
            options=[{"name": "Good", "total": "1200.00"}, {"name": "Better", "total": "1800.00", "recommended": True}],
            follow_up_days=(1, 3, 7))

    def test_quote_creation_schedules_three_follow_ups(self):
        self.assertEqual(self.quote.follow_ups.count(), 3)
        self.assertIsNotNone(self.quote.next_follow_up_at)
        self.assertTrue(self.quote.follow_up_enabled)

    def test_approval_requests_deposit_and_cancels_follow_ups(self):
        approve_quote_option(quote=self.quote, option=self.quote.options.get(name="Better"))
        self.quote.refresh_from_db()
        self.assertEqual(self.quote.deposit_amount, Decimal("450.00"))
        self.assertEqual(self.quote.deposit_status, "requested")
        self.assertFalse(self.quote.follow_ups.filter(status="scheduled").exists())

    def test_due_follow_up_is_recorded_once(self):
        now = timezone.now()
        schedule_quote_followups(quote=self.quote, days=(0,), now=now)
        self.assertEqual(send_due_quote_followups(now=now), 1)
        self.assertEqual(send_due_quote_followups(now=now), 0)
        self.quote.refresh_from_db()
        self.assertEqual(self.quote.follow_up_count, 1)

    def test_business_scoped_run_does_not_send_another_tenants_follow_up(self):
        other_org = Organization.objects.create(name="Other Co", slug="other-quote-co")
        other_business = Business.objects.create(organization=other_org, name="Other Co", slug="other-quote-business")
        other_customer = Customer.objects.create(business=other_business, name="Other Customer", phone="662-555-0198")
        other_job = ServiceRequest.objects.create(business=other_business, customer=other_customer, service="Repair")
        other_quote = create_option_quote(service_request=other_job, number="Q-OTHER",
            options=[{"name": "Standard", "total": "500.00"}], follow_up_days=(1,))
        now = timezone.now()
        schedule_quote_followups(quote=self.quote, days=(0,), now=now)
        schedule_quote_followups(quote=other_quote, days=(0,), now=now)
        self.assertEqual(send_due_quote_followups(now=now, business=self.business), 1)
        self.assertEqual(other_quote.follow_ups.get().status, "scheduled")

    def test_paid_deposit_allows_job_scheduling(self):
        approve_quote_option(quote=self.quote, option=self.quote.options.get(name="Better"))
        record_quote_deposit(quote=self.quote, payment_reference="pi_demo_1")
        appointment = schedule_approved_quote(quote=self.quote, starts_at=timezone.now() + timedelta(days=10))
        self.quote.refresh_from_db(); self.job.refresh_from_db()
        self.assertEqual(self.quote.deposit_status, "paid")
        self.assertEqual(appointment.status, "confirmed")
        self.assertEqual(self.job.status, "scheduled")

    def test_portal_enforces_deposit_before_scheduling(self):
        client = APIClient()
        option = self.quote.options.get(name="Better")
        client.post(f"/api/portal/{self.job.portal_token}/", {"action": "accept_quote", "option_id": str(option.id)}, format="json", HTTP_HOST="localhost")
        starts_at = (timezone.now() + timedelta(days=7)).isoformat()
        blocked = client.post(f"/api/portal/{self.job.portal_token}/", {"action": "schedule_job", "starts_at": starts_at}, format="json", HTTP_HOST="localhost")
        self.assertEqual(blocked.status_code, 400)
        paid = client.post(f"/api/portal/{self.job.portal_token}/", {"action": "pay_deposit"}, format="json", HTTP_HOST="localhost")
        self.assertEqual(paid.status_code, 200)
        scheduled = client.post(f"/api/portal/{self.job.portal_token}/", {"action": "schedule_job", "starts_at": starts_at}, format="json", HTTP_HOST="localhost")
        self.assertEqual(scheduled.status_code, 200)
        self.assertEqual(self.job.appointments.count(), 1)


class FillMyCalendarTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.org = Organization.objects.create(name="Calendar Co", slug="calendar-co")
        self.business = Business.objects.create(organization=self.org, name="Calendar Co", slug="calendar-co-business", city="Mathiston", phone="662-555-0111")
        user = get_user_model().objects.create_user("calendar@example.com", email="calendar@example.com", password="test")
        Membership.objects.create(organization=self.org, user=user, role="owner")
        self.client.force_authenticate(user)
        old = timezone.now() - timedelta(days=180)
        self.eligible = Customer.objects.create(business=self.business, name="Eligible Customer", phone="662-555-0101",
            sms_opt_in=True, marketing_opt_in=True, last_service_at=old, preferred_service="Exterior Painting",
            estimated_customer_value=Decimal("650.00"))
        Customer.objects.create(business=self.business, name="No Consent", phone="662-555-0102",
            sms_opt_in=True, marketing_opt_in=False, last_service_at=old, preferred_service="Exterior Painting")
        booked = Customer.objects.create(business=self.business, name="Already Booked", phone="662-555-0103",
            sms_opt_in=True, marketing_opt_in=True, last_service_at=old, preferred_service="Exterior Painting")
        Appointment.objects.create(business=self.business, customer=booked, service="Painting",
            starts_at=timezone.now() + timedelta(days=5), status="confirmed")

    def test_candidates_require_consent_and_no_upcoming_booking(self):
        candidates = reactivation_candidates(business=self.business, service="Painting")
        self.assertEqual(list(candidates), [self.eligible])

    def test_preview_reports_open_slots_and_customer_value(self):
        preview = preview_calendar_fill(business=self.business, service="Painting")
        self.assertGreater(preview["open_slots"], 0)
        self.assertEqual(preview["candidate_count"], 1)
        self.assertEqual(preview["projected_customer_value"], Decimal("650.00"))

    def test_campaign_booking_stops_when_goal_is_full(self):
        start = timezone.localdate() + timedelta(days=1); end = start + timedelta(days=7)
        campaign = create_reactivation_campaign(business=self.business, name="Openings next week",
            service="Exterior Painting", offer="$50 off labor", message="", target_start=start,
            target_end=end, goal_slots=1, launch=True)
        self.assertEqual(campaign.customers.count(), 1)
        self.assertIn("Reply STOP", campaign.message)
        book_reactivation_customer(campaign=campaign, customer=self.eligible, starts_at=timezone.now() + timedelta(days=3))
        campaign.refresh_from_db()
        self.assertEqual(campaign.status, "completed")
        self.assertEqual(campaign.booked_count, 1)

    def test_owner_can_launch_fill_calendar_campaign_api(self):
        start = timezone.localdate() + timedelta(days=1); end = start + timedelta(days=7)
        response = self.client.post(f"/api/businesses/{self.business.id}/fill-calendar/", {
            "name": "Fill next week", "service": "Exterior Painting", "offer": "$50 off labor",
            "message": "Calendar Co has openings. Reply BOOK for a time. Reply STOP to opt out.",
            "target_start": start.isoformat(), "target_end": end.isoformat(), "goal_slots": 2,
            "channel": "sms", "launch": True,
        }, format="json", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["candidate_count"], 1)
        self.assertEqual(ReactivationCampaign.objects.count(), 1)

    def test_launch_readiness_reports_actionable_score(self):
        CatalogItem.objects.bulk_create([CatalogItem(business=self.business, name=f"Service {i}", price=0) for i in range(3)])
        readiness = launch_readiness(self.business)
        self.assertEqual(readiness["total"], 6)
        self.assertGreater(readiness["score"], 0)
