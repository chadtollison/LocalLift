from datetime import timedelta
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Membership, OrganizationInvitation

PERMISSIONS = {
    "business.view": "View business settings",
    "business.manage": "Edit business profile and website",
    "team.manage": "Invite people and manage permissions",
    "billing.manage": "Manage subscription and billing",
    "marketing.draft": "Create ads and social drafts",
    "marketing.publish": "Publish ads and social posts",
    "customers.view": "View customer information",
    "customers.manage": "Edit customers and send messages",
    "jobs.view": "View quotes, appointments, and jobs",
    "jobs.manage": "Create quotes and update jobs",
    "weather.activate": "Activate or end Weather Mode",
    "reports.view": "View reports and analytics",
}

ROLE_DEFAULTS = {
    "owner": set(PERMISSIONS),
    "admin": set(PERMISSIONS) - {"billing.manage"},
    "marketing": {"business.view", "marketing.draft", "reports.view"},
    "operations": {"business.view", "customers.view", "customers.manage", "jobs.view", "jobs.manage", "weather.activate", "reports.view"},
    "field": {"business.view", "jobs.view", "jobs.manage"},
    "viewer": {"business.view", "jobs.view", "reports.view"},
}


def effective_permissions(membership: Membership) -> list[str]:
    permissions = set(ROLE_DEFAULTS.get(membership.role, set()))
    if membership.role == "owner":
        return sorted(permissions)
    for permission, enabled in membership.permission_overrides.items():
        if permission not in PERMISSIONS:
            continue
        permissions.add(permission) if enabled else permissions.discard(permission)
    return sorted(permissions)


def can(membership: Membership, permission: str) -> bool:
    return membership.status == "active" and permission in effective_permissions(membership)


def validate_overrides(overrides: dict) -> None:
    invalid = set(overrides) - set(PERMISSIONS)
    if invalid:
        raise ValidationError(f"Unknown permissions: {', '.join(sorted(invalid))}")
    if any(not isinstance(value, bool) for value in overrides.values()):
        raise ValidationError("Permission overrides must be true or false.")


def create_invitation(*, organization, email, role, invited_by=None, name="", job_title="",
                      all_businesses=True, business_ids=None, permission_overrides=None):
    overrides = permission_overrides or {}
    validate_overrides(overrides)
    OrganizationInvitation.objects.filter(
        organization=organization, email__iexact=email.strip(), status="pending"
    ).update(status="replaced")
    return OrganizationInvitation.objects.create(
        organization=organization, email=email.strip().lower(), name=name.strip(), role=role,
        job_title=job_title.strip(), invited_by=invited_by, all_businesses=all_businesses,
        business_ids=business_ids or [], permission_overrides=overrides,
        expires_at=timezone.now() + timedelta(days=7),
    )


@transaction.atomic
def accept_invitation(*, invitation: OrganizationInvitation, user) -> Membership:
    if invitation.status != "pending":
        raise ValidationError("This invitation is no longer active.")
    if invitation.expires_at <= timezone.now():
        invitation.status = "expired"; invitation.save(update_fields=["status", "updated_at"])
        raise ValidationError("This invitation has expired.")
    if user.email.lower() != invitation.email.lower():
        raise ValidationError("Sign in with the email address that was invited.")
    membership, _ = Membership.objects.update_or_create(
        organization=invitation.organization, user=user,
        defaults={"role": invitation.role, "job_title": invitation.job_title, "status": "active",
                  "all_businesses": invitation.all_businesses, "permission_overrides": invitation.permission_overrides},
    )
    if not invitation.all_businesses:
        membership.businesses.set(invitation.organization.businesses.filter(id__in=invitation.business_ids))
    invitation.status = "accepted"; invitation.accepted_at = timezone.now()
    invitation.save(update_fields=["status", "accepted_at", "updated_at"])
    return membership
