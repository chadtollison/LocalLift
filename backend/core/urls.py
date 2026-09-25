from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from . import views

router = DefaultRouter()
router.register("businesses", views.BusinessViewSet)

business_router = routers.NestedDefaultRouter(router, "businesses", lookup="business")
business_router.register("catalog", views.CatalogItemViewSet, basename="business-catalog")
business_router.register("customers", views.CustomerViewSet, basename="business-customers")
business_router.register("orders", views.OrderViewSet, basename="business-orders")
business_router.register("appointments", views.AppointmentViewSet, basename="business-appointments")
business_router.register("service-requests", views.ServiceRequestViewSet, basename="business-service-requests")
business_router.register("portfolio", views.PortfolioItemViewSet, basename="business-portfolio")
business_router.register("missed-calls", views.MissedCallViewSet, basename="business-missed-calls")
business_router.register("reviews", views.ReviewViewSet, basename="business-reviews")
business_router.register("integrations", views.IntegrationViewSet, basename="business-integrations")
business_router.register("campaigns", views.CampaignViewSet, basename="business-campaigns")
business_router.register("reactivation-campaigns", views.ReactivationCampaignViewSet, basename="business-reactivation-campaigns")
business_router.register("weather", views.WeatherEventViewSet, basename="business-weather")

urlpatterns = [
    path("health/", views.health), path("bootstrap/", views.bootstrap),
    path("subscriptions/checkout/", views.subscription_checkout),
    path("organizations/<uuid:organization_id>/team/", views.organization_team),
    path("organizations/<uuid:organization_id>/invitations/", views.organization_invite),
    path("organizations/<uuid:organization_id>/members/<int:membership_id>/", views.organization_member),
    path("organizations/<uuid:organization_id>/invitations/<uuid:invitation_id>/revoke/", views.revoke_invitation),
    path("invitations/<uuid:token>/accept/", views.accept_organization_invitation),
    path("public/businesses/<slug:slug>/", views.public_business),
    path("public/businesses/<slug:slug>/request/", views.public_service_request),
    path("public/requests/<uuid:token>/photos/", views.public_project_photo),
    path("portal/<uuid:token>/", views.customer_portal),
    path("", include(router.urls)), path("", include(business_router.urls)),
]
