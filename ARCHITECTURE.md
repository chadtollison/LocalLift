# LocalLift architecture

## Design

LocalLift begins as a modular monolith: one Django backend organized by business domain, one Next.js application, one PostgreSQL database, and Celery workers for durable background activity. This keeps deployment understandable while preserving boundaries that can be extracted later.

## Tenant boundary

`Organization` is the SaaS tenant. A user gains access through `Membership`; each `Business` belongs to exactly one organization. Every operational record is attached to a business. Production endpoints must resolve the organization from the authenticated user rather than accepting arbitrary organization identifiers.

## Domain modules

- Identity: organizations, memberships, roles
- Business launch: guided onboarding, business presets, website themes, branding, service areas, and travel fees
- Commerce: catalog, direct orders, future Stripe Connect payments
- Relationships: customers, consent, loyalty, reviews
- Scheduling: estimates, appointments, team assignments, route-aware planning, and weather rescheduling
- Service fulfillment: multi-source leads, customer photo uploads, private job portals, three-option estimates, approval, portfolios, and status tracking
- Presence: Google Business Profile and map data
- Marketing: campaigns, social platforms, SMS, scheduling
- Local launch: Facebook launch copy, downloadable QR codes, and printable flyers
- Call recovery: idempotent missed-call capture, rescue messages, replies, and lead conversion
- Quote-to-Cash: three-option quotes, scheduled reminders, approval, deposit state, and customer self-scheduling
- Customer reactivation: consent-aware audience selection, open-capacity campaigns, replies, goal-limited bookings, and campaign attribution
- Weather operations: incident, channel plan, delivery/appointment flags, audit trail
- Billing: subscription leads and future Stripe Billing lifecycle
- Governance: integration state and audit events

## Organization and user access

The identity module remains inside the modular monolith for now. Splitting it into a networked microservice would add deployment and failure complexity before LocalLift needs independent scale.

Roles provide safe defaults while Boolean permission overrides handle exceptions:

- Owner: every permission, including billing and ownership-sensitive actions
- Administrator: business and team management without owner billing by default
- Marketing: create ads and social drafts, but not publish them by default
- Operations: customers, quotes, schedules, jobs, Weather Mode, and reports
- Field Worker: view and update field work without customer marketing or billing
- Viewer: read-only job and reporting access

Memberships can cover every business in the organization or only selected locations. Invitations expire after seven days, require the signed-in email to match, and are replaced when the same email is invited again. Permission and invitation changes create audit records. The team API requires authentication and the `team.manage` permission.

## Integration rule

Provider-specific code belongs behind adapters. Domain services create an intended action and audit event first. Celery workers then call Google, Meta, Stripe, or Twilio with retries and idempotency keys. A failed external call must not corrupt the LocalLift source of truth.

## Revenue loop

1. LaunchPad configures the business profile, services, service area, travel rules, website theme, and brand.
2. The public service site displays services and before/after work, then captures a quote or appointment request with photos.
3. Website, social, referral, Google, and missed-call requests enter the same lead inbox.
4. The owner prepares Good / Better / Best quote choices. Scheduled day 1, 3, and 7 reminders stop as soon as the quote is approved.
5. The customer approves an option, records the requested deposit in the private portal, and chooses a preferred start time.
6. Approved work moves into the shared calendar with team assignment and route context.
7. When later capacity opens, Fill My Calendar selects only eligible past customers with recorded marketing/SMS consent, sends a campaign, attributes replies and bookings, and stops when the goal is full.

`QuoteFollowUp` stores every planned reminder independently from the quote so delivery can be retried and audited. `ReactivationCampaign` owns its eligible customer snapshot and booking goal; appointments retain a campaign reference for attribution. Provider delivery belongs in Celery tasks, while the Django service layer remains the source of truth for state transitions.

Public file uploads are limited to eight JPEG, PNG, or WebP images per request at 10 MB each. The portal token scopes each upload and customer action to one service request.

## Production hardening still required

- Session authentication and organization-aware authorization
- Encrypted provider tokens and secret rotation
- Stripe Checkout/webhook signature verification
- Provider OAuth and review/approval processes
- PostgreSQL row-level security as defense in depth
- Transactional outbox for background jobs
- Rate limiting, structured logs, Sentry, backups, and retention policies
- SMS consent records and STOP/HELP compliance
- Payment processor customer/payment-method tokens, Stripe Connect settlement, refunds, and webhook reconciliation
- Celery Beat schedule for `run_due_quote_followups`, delivery receipts, and dead-letter handling
- Automated accessibility, browser, integration, and security tests

## Subscription tiers

- Community: free entry point for a side hustle or brand-new operator
- Starter: solo operator with unlimited leads and core customer tools
- Growth: marketing, messaging, payments, recurring work, and Weather Mode
- Crew: employees, dispatching, routes, time tracking, and profitability
- Small Business: the fifth tier for an established business with no online presence, including complete website launch, custom domain, listings, CRM, team tools, priority onboarding, and ongoing marketing setup
