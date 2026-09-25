from rest_framework import serializers
from .models import (Appointment, AuditEvent, Business, Campaign, CatalogItem, Customer,
                     Integration, Membership, MissedCall, Order, Organization, OrganizationInvitation,
                     PortfolioItem, ProjectPhoto, Quote, QuoteFollowUp, QuoteOption, ReactivationCampaign, Review, ServiceRequest,
                     SubscriptionLead, WeatherEvent)
from .permissions import effective_permissions


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta: model = Organization; fields = "__all__"

class MembershipSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    name = serializers.SerializerMethodField()
    email = serializers.EmailField(source="user.email", read_only=True)
    effective_permissions = serializers.SerializerMethodField()
    business_ids = serializers.PrimaryKeyRelatedField(source="businesses", many=True, read_only=True)
    def get_name(self, obj): return obj.user.get_full_name() or obj.user.username
    def get_effective_permissions(self, obj): return effective_permissions(obj)
    class Meta:
        model = Membership
        fields = ["id", "user_id", "name", "email", "role", "job_title", "status", "all_businesses",
                  "business_ids", "permission_overrides", "effective_permissions", "created_at", "updated_at"]

class OrganizationInvitationSerializer(serializers.ModelSerializer):
    invite_url = serializers.SerializerMethodField()
    def get_invite_url(self, obj): return f"/invite/{obj.token}"
    class Meta:
        model = OrganizationInvitation
        fields = ["id", "token", "email", "name", "role", "job_title", "status", "all_businesses",
                  "business_ids", "permission_overrides", "expires_at", "invite_url", "created_at"]
        read_only_fields = ["id", "token", "status", "expires_at", "invite_url", "created_at"]

class BusinessSerializer(serializers.ModelSerializer):
    full_address = serializers.ReadOnlyField()
    class Meta: model = Business; fields = "__all__"; read_only_fields = ["organization"]

class CatalogItemSerializer(serializers.ModelSerializer):
    class Meta: model = CatalogItem; fields = "__all__"; read_only_fields = ["business"]

class CustomerSerializer(serializers.ModelSerializer):
    class Meta: model = Customer; fields = "__all__"; read_only_fields = ["business"]

class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    class Meta: model = Order; fields = "__all__"; read_only_fields = ["business"]

class AppointmentSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    class Meta: model = Appointment; fields = "__all__"; read_only_fields = ["business"]

class QuoteOptionSerializer(serializers.ModelSerializer):
    class Meta: model = QuoteOption; fields = "__all__"; read_only_fields = ["quote"]

class QuoteFollowUpSerializer(serializers.ModelSerializer):
    class Meta: model = QuoteFollowUp; fields = "__all__"; read_only_fields = ["quote"]

class QuoteSerializer(serializers.ModelSerializer):
    options = QuoteOptionSerializer(many=True, read_only=True)
    follow_ups = QuoteFollowUpSerializer(many=True, read_only=True)
    accepted_option_name = serializers.CharField(source="accepted_option.name", read_only=True)
    class Meta: model = Quote; fields = "__all__"; read_only_fields = ["service_request", "accepted_option", "approved_at"]

class ProjectPhotoSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()
    def get_url(self, obj):
        request = self.context.get("request")
        return request.build_absolute_uri(obj.file.url) if request else obj.file.url
    class Meta: model = ProjectPhoto; fields = ["id", "caption", "uploaded_by_customer", "url", "created_at"]

class ServiceRequestSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.name", read_only=True)
    customer_email = serializers.CharField(source="customer.email", read_only=True)
    customer_phone = serializers.CharField(source="customer.phone", read_only=True)
    quote = QuoteSerializer(read_only=True)
    photos = ProjectPhotoSerializer(many=True, read_only=True)
    portal_url = serializers.SerializerMethodField()
    def get_portal_url(self, obj): return f"/portal/{obj.portal_token}"
    class Meta: model = ServiceRequest; fields = "__all__"; read_only_fields = ["business", "customer", "portal_token"]

class ReviewSerializer(serializers.ModelSerializer):
    class Meta: model = Review; fields = "__all__"; read_only_fields = ["business"]

class PortfolioItemSerializer(serializers.ModelSerializer):
    class Meta: model = PortfolioItem; fields = "__all__"; read_only_fields = ["business"]

class MissedCallSerializer(serializers.ModelSerializer):
    lead_id = serializers.UUIDField(source="service_request.id", read_only=True)
    class Meta: model = MissedCall; fields = "__all__"; read_only_fields = ["business", "service_request"]

class IntegrationSerializer(serializers.ModelSerializer):
    class Meta: model = Integration; fields = "__all__"; read_only_fields = ["business"]

class CampaignSerializer(serializers.ModelSerializer):
    class Meta: model = Campaign; fields = "__all__"; read_only_fields = ["business", "provider_results"]

class ReactivationCampaignSerializer(serializers.ModelSerializer):
    candidate_count = serializers.SerializerMethodField()
    customers = serializers.SerializerMethodField()
    def get_candidate_count(self, obj): return obj.customers.count()
    def get_customers(self, obj):
        return [{"id": customer.id, "name": customer.name, "phone": customer.phone,
                 "email": customer.email, "preferred_service": customer.preferred_service,
                 "last_service_at": customer.last_service_at,
                 "estimated_customer_value": customer.estimated_customer_value}
                for customer in obj.customers.all()[:50]]
    class Meta: model = ReactivationCampaign; fields = "__all__"; read_only_fields = ["business", "sent_count", "reply_count", "booked_count", "projected_value"]

class WeatherEventSerializer(serializers.ModelSerializer):
    mode_label = serializers.CharField(source="get_mode_display", read_only=True)
    class Meta: model = WeatherEvent; fields = "__all__"; read_only_fields = ["business"]

class AuditEventSerializer(serializers.ModelSerializer):
    class Meta: model = AuditEvent; fields = "__all__"

class SubscriptionLeadSerializer(serializers.ModelSerializer):
    class Meta: model = SubscriptionLead; fields = "__all__"; read_only_fields = ["status", "stripe_checkout_session_id"]
