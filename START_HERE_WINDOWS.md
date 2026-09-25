# Start LocalLift on Windows

Open two PowerShell windows.

## Window 1 — Django API

```powershell
cd backend
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

Leave that window open.

## Window 2 — Next.js interface

```powershell
cd frontend
Copy-Item .env.local.example .env.local
npm install
npm run dev
```

Then open these pages:

- Landing page: http://localhost:3000
- Owner dashboard: http://localhost:3000/dashboard
- Weather Mode: http://localhost:3000/dashboard/weather
- Google Presence: http://localhost:3000/dashboard/google
- Social Hub: http://localhost:3000/dashboard/social
- LaunchPad setup wizard: http://localhost:3000/dashboard/launchpad
- Unified leads and quotes: http://localhost:3000/dashboard/leads
- Scheduling calendar: http://localhost:3000/dashboard/calendar
- Missed Call Rescue: http://localhost:3000/dashboard/calls
- Fill My Calendar: http://localhost:3000/dashboard/fill-calendar
- Facebook / QR / flyer launch kit: http://localhost:3000/dashboard/launch-kit
- Customer storefront and map: http://localhost:3000/storefront
- Subscription page: http://localhost:3000/subscribe
- Painting-business website: http://localhost:3000/sites/tollison-painting
- Demo customer portal: http://localhost:3000/portal/demo-painting-job
- Team and permissions: http://localhost:3000/dashboard/team
- Django administration: http://127.0.0.1:8000/admin

## Best demo path

1. Open the owner dashboard to see the four-part revenue system.
2. Use LaunchPad to create the business front door.
3. Open Missed Call Rescue and turn a reply into a lead.
4. Open that lead, send Good / Better / Best choices, and preview the automatic follow-up plan.
5. Use the customer portal to approve, record a demo deposit, and request a start date.
6. Open Fill My Calendar, choose real openings, launch to consented past customers, and book a response.

Django demo login:

- Username: `admin@locallift.local`
- Password: `LocalLiftDemo123!`

## Stop it

Press `Ctrl+C` in both PowerShell windows.

## Run the tests

Backend:

```powershell
cd backend
.venv\Scripts\activate
py manage.py test
```

Frontend unit tests, TypeScript, and production validation:

```powershell
cd frontend
npm test
npm run typecheck
npm run build
```

## If PowerShell blocks activation

Run this once in the API window and try again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
