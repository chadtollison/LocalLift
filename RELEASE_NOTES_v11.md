# LocalLift v11 — Revenue Engine

This release turns the strongest product ideas into one connected system for locally owned service businesses.

## The four sellable workflows

1. **Launch-in-a-Day** — choose an existing-business or start-with-a-skill path, publish a branded service website, quote form, customer portal, service area, and launch kit.
2. **Job Rescue** — catch missed calls, prepare an immediate text, capture the reply, and convert it into the same lead inbox.
3. **Quote-to-Cash** — send Good / Better / Best choices, schedule friendly reminders, collect a deposit after approval, and let the customer request a start date.
4. **Fill My Calendar** — choose genuine open days, target eligible past customers, preview the offer/message, track replies, book jobs, and stop automatically at the goal.

## Backend additions

- Quote deposit percentage, amount, status, payment reference, and paid timestamp
- Independent `QuoteFollowUp` records with day 1/3/7 scheduling and cancellation after approval
- Deposit-gated appointment scheduling in the customer portal
- Customer marketing consent, service history, preferred service, tags, and estimated value
- `ReactivationCampaign` audience snapshots, targets, performance counts, projected value, and appointment attribution
- Fill-calendar preview/launch/book APIs and launch-readiness scoring
- Tenant-scoped manual follow-up runner plus a Celery task for production scheduling
- New database migration, admin registrations, and coherent painting-business seed data

## Interface additions

- Revenue-system dashboard showing the four-stage loop and today’s highest-value actions
- Fill My Calendar campaign builder, consent summary, SMS preview, live progress, and simulated booking flow
- Quote follow-up and deposit controls in the quote builder
- Customer approval → deposit → preferred-date checkout flow
- Selectable “existing business” and “starting with a skill” LaunchPad paths

## Verification

- 37 Django domain/API tests passing
- 5 React customer-workflow tests passing
- TypeScript validation passing
- Optimized Next.js production build passing
- HTTP 200 smoke checks for dashboard, Fill My Calendar, LaunchPad, Job Rescue, quote builder, customer portal, public website, and subscription routes

Provider publishing, SMS delivery, payment capture, and domain changes remain safe demo adapters until real owner-authorized credentials are connected.
