# LocalLift SaaS

LocalLift is a local-business growth and emergency-operations platform. This rebuild uses a Next.js/TypeScript frontend and a Django API, with PostgreSQL and Celery support for production.

The current product is organized around one sellable promise: help a small local business get online, stop losing opportunities, turn quotes into booked work, and bring trusted customers back when the calendar has gaps.

## Included in this milestone

- Multi-business SaaS data model with organization isolation
- Vibrant blue/red owner dashboard and responsive public storefront
- Restaurant, construction, painting, lawn care, independent side-hustle, salon, retail, auto, fitness, and professional presets
- Google Business listing and post workflow (safe demo adapter)
- Facebook, Instagram, Google, and SMS campaign composer
- One-click Southern Weather Mode operations center
- Products/services, customers, orders, reviews, loyalty, and appointments
- Map and Google directions link
- Branded service-business mini-sites that look like the company owns its own website
- Customer quote and appointment forms with private job portals
- Quote review, acceptance, and a visible job-status timeline
- Subscription landing page and Stripe-ready plan selection
- Five subscription tiers: Community, Starter, Growth, Crew, and Small Business
- Organization team invitations, roles, granular permissions, and location-scoped access
- Five-step LaunchPad onboarding for existing businesses or people starting with a skill
- Five industry-ready website themes with business initials, colors, services, and live preview
- Rural service areas, mileage limits, free-travel zones, and travel-fee rules
- Before-and-after project portfolios and customer photo uploads
- Unified lead inbox for website, Facebook, Google, referrals, and rescued missed calls
- Good / Better / Best quote creation with customer option selection and electronic approval
- Week calendar for estimates, appointments, jobs, team assignments, and route planning
- Facebook launch copy, a real downloadable QR code, and a print/PDF local flyer
- Missed Call Rescue with instant text drafts, reply capture, and lead conversion
- A connected four-part revenue system: Launch-in-a-Day, Job Rescue, Quote-to-Cash, and Fill My Calendar
- Automatic quote reminders on days 1, 3, and 7 that stop after approval
- Quote deposits, payment-state tracking, and deposit-gated customer self-scheduling
- Consent-aware past-customer reactivation campaigns that stop when the booking goal is reached
- Open-slot preview, customer targeting, offer/message preview, reply tracking, and campaign-attributed bookings
- Audit log for high-impact actions
- Docker Compose configuration for PostgreSQL and Redis

## Run locally

You need Python 3.12+ and Node.js 20+.

### 1. Start the Django API

```powershell
cd locallift-saas\backend
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

API: http://127.0.0.1:8000/api/  
Django admin: http://127.0.0.1:8000/admin/

Demo admin after `seed_demo`: `admin@locallift.local` / `LocalLiftDemo123!`

Run the backend tests whenever you add a feature:

```powershell
py manage.py test
```

### 2. Start the Next.js app

Open a second terminal:

```powershell
cd locallift-saas\frontend
copy .env.local.example .env.local
npm install
npm run dev
```

Open http://localhost:3000.

The frontend includes demo fallback data, so its pages still render when the Django API is not running. Start Django to save changes.

Key owner workspaces:

- LaunchPad: http://localhost:3000/dashboard/launchpad
- Leads and quotes: http://localhost:3000/dashboard/leads
- Calendar: http://localhost:3000/dashboard/calendar
- Missed Call Rescue: http://localhost:3000/dashboard/calls
- Fill My Calendar: http://localhost:3000/dashboard/fill-calendar
- Launch kit: http://localhost:3000/dashboard/launch-kit
- Team and permissions: http://localhost:3000/dashboard/team
- Service-business website: http://localhost:3000/sites/tollison-painting
- Customer quote portal: http://localhost:3000/portal/demo-painting-job

Validate TypeScript and the production frontend:

```powershell
npm test
npm run build
```

The current automated suite contains 37 Django domain/API tests and 5 frontend customer-workflow tests.

## Production services

```bash
docker compose up --build
```

Before a real deployment, change all secrets, configure allowed hosts/origins, connect managed PostgreSQL/Redis, and add provider credentials. External publishing, SMS delivery, and payment capture intentionally remain in demo mode.

## Structure

```text
locallift-saas/
  backend/       Django API, domain models, admin, jobs, integration adapters
  frontend/      Next.js App Router application
  docker-compose.yml
```

## Safety note

LocalLift does not claim or verify a Google Business Profile on behalf of an owner. Live integrations require the business owner to authorize each provider. Weather Mode always creates a preview/audit record before provider adapters publish changes.
