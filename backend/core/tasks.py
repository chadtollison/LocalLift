from celery import shared_task

@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=5)
def publish_campaign(self, campaign_id: int):
    """Provider adapters will replace this demo result after credentials are connected."""
    from .models import Campaign
    campaign = Campaign.objects.get(pk=campaign_id)
    campaign.status = "published_demo"
    campaign.provider_results = {platform: {"status": "demo", "message": "Ready for provider credentials"}
                                 for platform in campaign.platforms}
    campaign.save(update_fields=["status", "provider_results", "updated_at"])
    return campaign.provider_results


@shared_task
def run_due_quote_followups():
    """Send every due quote reminder; run this from Celery Beat in production."""
    from .services import send_due_quote_followups
    return send_due_quote_followups()
