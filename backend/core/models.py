import uuid
from django.conf import settings
from django.db import models

PLAN_CHOICES = [
    ("community", "Community"),
    ("starter", "Starter"),
    ("growth", "Growth"),
    ("crew", "Crew"),
    ("small_business", "Small Business"),
]

ROLE_CHOICES = [
    ("owner", "Owner"),
    ("admin", "Administrator"),
    ("marketing", "Marketing"),
    ("operations", "Operations / Dispatcher"),
    ("field", "Field Worker"),
    ("viewer", "Viewer"),
]


class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Organization(TimeStamped):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    plan = models.CharField(max_length=30, choices=PLAN_CHOICES, default="growth")
    subscription_status = models.CharField(max_length=30, default="trialing")

    def __str__(self): return self.name


class Membership(TimeStamped):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="owner")
    job_title = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, default="active")
    all_businesses = models.BooleanField(default=True)
    businesses = models.ManyToManyField("Business", blank=True, related_name="assigned_memberships")
    permission_overrides = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["organization", "user"], name="unique_org_member")]


class OrganizationInvitation(TimeStamped):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="invitations")
    email = models.EmailField()
    name = models.CharField(max_length=140, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="viewer")
    job_title = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, default="pending")
    all_businesses = models.BooleanField(default=True)
    business_ids = models.JSONField(default=list, blank=True)
    permission_overrides = models.JSONField(default=dict, blank=True)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="organization_invitations_sent")
    expires_at = models.DateTimeField()
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["organization", "email", "status"])]


class Business(TimeStamped):
    TYPES = [(value, label) for value, label in [
        ("restaurant", "Restaurant / Food Truck"), ("salon", "Salon / Barber / Spa"),
        ("construction", "Construction / Remodeling"), ("painting", "Painting"),
        ("lawn_care", "Lawn Care / Yard Mowing"), ("home_services", "Handyman / Home Services"),
        ("solo_service", "Independent / Side Hustle"), ("retail", "Retail Store"),
        ("auto", "Auto Repair / Detailing"), ("fitness", "Fitness / Training"),
        ("professional", "Professional Services")]]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="businesses")
    business_type = models.CharField(max_length=40, choices=TYPES, default="restaurant")
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    tagline = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    street = models.CharField(max_length=180, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=2, default="MS")
    postal_code = models.CharField(max_length=12, blank=True)
    hours = models.JSONField(default=dict, blank=True)
    social_links = models.JSONField(default=dict, blank=True)
    brand = models.JSONField(default=dict, blank=True)
    website_template = models.CharField(max_length=30, default="local_pro")
    custom_domain = models.CharField(max_length=255, blank=True)
    logo_text = models.CharField(max_length=8, blank=True)
    service_area_cities = models.JSONField(default=list, blank=True)
    service_radius_miles = models.PositiveIntegerField(default=25)
    free_travel_miles = models.PositiveIntegerField(default=15)
    travel_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    onboarding_stage = models.CharField(max_length=30, default="profile")
    onboarding_completed = models.BooleanField(default=False)
    delivery_paused = models.BooleanField(default=False)
    emergency_services = models.BooleanField(default=False)

    @property
    def full_address(self):
        return ", ".join(part for part in [self.street, self.city, f"{self.state} {self.postal_code}".strip()] if part)

    def __str__(self): return self.name


class CatalogItem(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="catalog_items")
    name = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=80, default="Featured")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    active = models.BooleanField(default=True)
    image_url = models.URLField(blank=True)
    pricing_type = models.CharField(max_length=30, default="fixed")


class Customer(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="customers")
    name = models.CharField(max_length=140)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    loyalty_points = models.PositiveIntegerField(default=0)
    sms_opt_in = models.BooleanField(default=False)
    marketing_opt_in = models.BooleanField(default=False)
    last_service_at = models.DateTimeField(null=True, blank=True)
    preferred_service = models.CharField(max_length=160, blank=True)
    estimated_customer_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tags = models.JSONField(default=list, blank=True)


class Order(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="orders")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=30, default="new")
    total = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=30, default="demo")
    items = models.JSONField(default=list)


class Appointment(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="appointments")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="appointments")
    service = models.CharField(max_length=160)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=30, default="booked")
    service_request = models.ForeignKey("ServiceRequest", on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")
    assigned_to = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")
    reactivation_campaign = models.ForeignKey("ReactivationCampaign", on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")


class ServiceRequest(TimeStamped):
    """Public quote or appointment request and its customer-facing job timeline."""
    REQUEST_TYPES = [("quote", "Request a quote"), ("appointment", "Schedule an appointment")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    portal_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="service_requests")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="service_requests")
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES, default="quote")
    service = models.CharField(max_length=160)
    description = models.TextField()
    service_address = models.CharField(max_length=260, blank=True)
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time = models.CharField(max_length=60, blank=True)
    photo_urls = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=30, default="submitted")
    customer_notes = models.TextField(blank=True)
    source = models.CharField(max_length=30, default="website")
    priority = models.CharField(max_length=20, default="normal")
    assigned_to = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_service_requests")
    last_contacted_at = models.DateTimeField(null=True, blank=True)


class Quote(TimeStamped):
    service_request = models.OneToOneField(ServiceRequest, on_delete=models.CASCADE, related_name="quote")
    number = models.CharField(max_length=30)
    line_items = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=30, default="draft")
    valid_until = models.DateField(null=True, blank=True)
    terms = models.TextField(blank=True)
    accepted_option = models.ForeignKey("QuoteOption", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    approved_at = models.DateTimeField(null=True, blank=True)
    deposit_percent = models.PositiveSmallIntegerField(default=25)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deposit_status = models.CharField(max_length=30, default="not_requested")
    deposit_paid_at = models.DateTimeField(null=True, blank=True)
    deposit_payment_reference = models.CharField(max_length=120, blank=True)
    follow_up_enabled = models.BooleanField(default=True)
    follow_up_count = models.PositiveSmallIntegerField(default=0)
    next_follow_up_at = models.DateTimeField(null=True, blank=True)
    last_follow_up_at = models.DateTimeField(null=True, blank=True)


class QuoteOption(TimeStamped):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name="options")
    name = models.CharField(max_length=60)
    description = models.TextField(blank=True)
    line_items = models.JSONField(default=list)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    recommended = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)


class QuoteFollowUp(TimeStamped):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name="follow_ups")
    sequence = models.PositiveSmallIntegerField()
    scheduled_for = models.DateTimeField()
    channel = models.CharField(max_length=20, default="sms")
    message = models.TextField()
    status = models.CharField(max_length=30, default="scheduled")
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["quote", "sequence"], name="unique_quote_follow_up_sequence")]
        ordering = ["scheduled_for"]


class ProjectPhoto(TimeStamped):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.CASCADE, related_name="photos")
    file = models.FileField(upload_to="project-photos/%Y/%m/")
    caption = models.CharField(max_length=200, blank=True)
    uploaded_by_customer = models.BooleanField(default=True)


class PortfolioItem(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="portfolio_items")
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    before_image_url = models.URLField(blank=True)
    after_image_url = models.URLField(blank=True)
    service = models.CharField(max_length=120, blank=True)
    featured = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)


class MissedCall(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="missed_calls")
    provider_call_id = models.CharField(max_length=120, unique=True)
    caller_phone = models.CharField(max_length=30)
    caller_name = models.CharField(max_length=140, blank=True)
    status = models.CharField(max_length=30, default="text_ready")
    rescue_message = models.TextField()
    customer_reply = models.TextField(blank=True)
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.SET_NULL, null=True, blank=True, related_name="missed_calls")


class Review(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="reviews")
    customer_name = models.CharField(max_length=140)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    owner_reply = models.TextField(blank=True)
    source = models.CharField(max_length=40, default="direct")


class Integration(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="integrations")
    provider = models.CharField(max_length=40)
    status = models.CharField(max_length=30, default="demo")
    external_account_name = models.CharField(max_length=180, blank=True)
    settings = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["business", "provider"], name="unique_business_provider")]


class Campaign(TimeStamped):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="campaigns")
    title = models.CharField(max_length=180)
    content = models.TextField()
    platforms = models.JSONField(default=list)
    kind = models.CharField(max_length=30, default="update")
    status = models.CharField(max_length=30, default="draft")
    scheduled_for = models.DateTimeField(null=True, blank=True)
    provider_results = models.JSONField(default=dict, blank=True)


class ReactivationCampaign(TimeStamped):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="reactivation_campaigns")
    name = models.CharField(max_length=180)
    service = models.CharField(max_length=160, blank=True)
    offer = models.CharField(max_length=220, blank=True)
    message = models.TextField()
    channel = models.CharField(max_length=20, default="sms")
    status = models.CharField(max_length=30, default="draft")
    target_start = models.DateField()
    target_end = models.DateField()
    goal_slots = models.PositiveSmallIntegerField(default=5)
    sent_count = models.PositiveIntegerField(default=0)
    reply_count = models.PositiveIntegerField(default=0)
    booked_count = models.PositiveIntegerField(default=0)
    projected_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    customers = models.ManyToManyField(Customer, related_name="reactivation_campaigns", blank=True)


class WeatherEvent(TimeStamped):
    MODES = [(v, l) for v, l in [("delayed", "Delayed opening"), ("closed", "Weather closure"),
        ("early_close", "Closing early"), ("delivery_pause", "Pause delivery"),
        ("emergency_service", "Emergency services")]]
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="weather_events")
    mode = models.CharField(max_length=40, choices=MODES)
    headline = models.CharField(max_length=180)
    public_message = models.TextField()
    hours_override = models.CharField(max_length=200, blank=True)
    active = models.BooleanField(default=True)
    pause_delivery = models.BooleanField(default=False)
    reschedule_appointments = models.BooleanField(default=False)
    notify_customers = models.BooleanField(default=True)
    notify_employees = models.BooleanField(default=True)
    publish_channels = models.JSONField(default=list)
    expected_resume = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)


class AuditEvent(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="audit_events")
    business = models.ForeignKey(Business, on_delete=models.CASCADE, null=True, blank=True)
    actor = models.CharField(max_length=160, default="demo owner")
    action = models.CharField(max_length=100)
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class SubscriptionLead(TimeStamped):
    business_name = models.CharField(max_length=180)
    contact_name = models.CharField(max_length=140)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    business_type = models.CharField(max_length=40, default="professional")
    plan = models.CharField(max_length=30, choices=PLAN_CHOICES, default="growth")
    status = models.CharField(max_length=30, default="started")
    stripe_checkout_session_id = models.CharField(max_length=200, blank=True)
