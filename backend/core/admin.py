from django.contrib import admin
from .models import (Appointment, AuditEvent, Business, Campaign, CatalogItem, Customer,
                     Integration, Membership, MissedCall, Order, Organization, OrganizationInvitation,
                     PortfolioItem, ProjectPhoto, Quote, QuoteFollowUp, QuoteOption, ReactivationCampaign, Review, ServiceRequest,
                     SubscriptionLead, WeatherEvent)

admin.site.site_header = "LocalLift Operations"
admin.site.site_title = "LocalLift"

for model in [Organization, Membership, Business, CatalogItem, Customer, Order, Appointment,
              Review, Integration, Campaign, WeatherEvent, ServiceRequest, Quote, QuoteOption,
              QuoteFollowUp, ReactivationCampaign, ProjectPhoto, PortfolioItem, MissedCall,
              OrganizationInvitation, AuditEvent, SubscriptionLead]:
    admin.site.register(model)
