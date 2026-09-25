import { BadgeCheck, CalendarDays, Check, Circle, FileText, MapPin, MessageSquareText, Phone } from "lucide-react";
import { apiGet } from "@/lib/api";
import { QuoteActions } from "@/components/quote-actions";

const fallback = {
  business: { name: "Tollison Painting & Repair", phone: "662-555-0147", city: "Mathiston", state: "MS", logo_text: "TP" },
  request: {
    id: "SR-1042", service: "Interior Painting", description: "Paint living room, hallway, and trim.", service_address: "125 County Road, Mathiston, MS", status: "quote_ready", preferred_date: "2026-10-15", customer_name: "Sarah Johnson",
    quote: {
      number: "Q-1001", line_items: [], subtotal: "2200.00", total: "2200.00", status: "sent", deposit_percent: 25, deposit_status: "pending",
      terms: "Price includes standard materials and surface preparation. A 25% deposit reserves the scheduled date.",
      options: [
        { id: "good", name: "Good", description: "A clean, durable refresh using quality contractor-grade paint.", line_items: [{ description: "Surface preparation", amount: "250" }, { description: "Walls — labor and materials", amount: "1400" }], total: "1650", recommended: false },
        { id: "better", name: "Better", description: "Our recommended complete finish with repairs, walls, and trim.", line_items: [{ description: "Preparation and drywall repairs", amount: "350" }, { description: "Premium washable wall paint", amount: "1450" }, { description: "Trim and touch-ups", amount: "400" }], total: "2200", recommended: true },
        { id: "best", name: "Best", description: "Premium finish with ceilings, accent areas, and extended touch-up coverage.", line_items: [{ description: "Full preparation and repairs", amount: "450" }, { description: "Premium walls and trim", amount: "1800" }, { description: "Ceilings and accent areas", amount: "700" }], total: "2950", recommended: false },
      ],
    },
  },
};

export default async function Portal({ params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  let data: any;
  let demo = false;
  try { data = await apiGet(`/portal/${token}/`); } catch { data = fallback; demo = true; }
  const business = data.business;
  const request = data.request;
  const quote = request.quote;
  const stages = [
    ["Request received", "We received your project details", true],
    ["Reviewing project", "The business reviewed your request", true],
    ["Quote ready", "Review and approve your estimate", Boolean(quote)],
    ["Scheduled", "Your service date will appear here", request.status === "scheduled"],
    ["Complete", "Final details and review", request.status === "completed"],
  ];

  return <main className="customerPortal">
    <header><a className="serviceLogo" href="#"><span>{business.logo_text || "TP"}</span><div><b>{business.name}</b><small>CUSTOMER PORTAL</small></div></a><div><a href={`tel:${business.phone}`}><Phone /> {business.phone}</a><span className="securePortal"><BadgeCheck /> Private portal</span></div></header>
    <section className="portalWelcome"><span>Welcome back, {request.customer_name?.split(" ")[0]}</span><h1>Your project is moving forward.</h1><p>Follow progress, review your quote, and stay connected with {business.name}.</p></section>
    <div className="portalLayout"><div>
      <section className="portalCard"><div className="portalCardHead"><div><span>PROJECT</span><h2>{request.service}</h2></div><i className="status">{String(request.status).replaceAll("_", " ")}</i></div><p>{request.description}</p><div className="projectDetails"><span><MapPin />{request.service_address}</span><span><CalendarDays />Preferred: {request.preferred_date || "Flexible"}</span><span><FileText />Request #{String(request.id).slice(0, 8)}</span></div></section>
      <section className="portalCard"><div className="portalCardHead"><div><span>PROGRESS</span><h2>Your job timeline</h2></div></div><div className="jobTimeline">{stages.map(([title, text, complete], index) => <div className={complete ? "complete" : ""} key={String(title)}><i>{complete ? <Check /> : <Circle />}</i><span><b>{String(title)}</b><small>{String(text)}</small></span>{index < stages.length - 1 && <em />}</div>)}</div></section>
      {quote && <section className="portalCard quoteCard"><div className="portalCardHead"><div><span>ESTIMATE {quote.number}</span><h2>{quote.options?.length ? "Choose the right option" : "Your quote"}</h2></div><i className="status">{quote.status}</i></div>
        {!quote.options?.length && <div className="quoteLines">{quote.line_items.map((line: any) => <div key={line.description}><span>{line.description}</span><b>${Number(line.amount).toLocaleString(undefined, { minimumFractionDigits: 2 })}</b></div>)}<div className="quoteTotal"><span>Total estimate</span><b>${Number(quote.total).toLocaleString(undefined, { minimumFractionDigits: 2 })}</b></div></div>}
        <p className="quoteTerms">{quote.terms}</p><QuoteActions token={token} demo={demo} options={quote.options || []} depositPercent={Number(quote.deposit_percent || 25)} />
      </section>}
    </div><aside>
      <section className="portalCard contactCard"><div className="ownerCard"><span>{business.logo_text || "TP"}</span><div><b>{business.name}</b><small>{business.city}, {business.state}</small></div></div><p>Questions about the project or quote? Reach out directly.</p><a className="button primary full" href={`tel:${business.phone}`}><Phone /> Call or text</a><button className="button soft full"><MessageSquareText /> Send a message</button></section>
      <section className="portalCard helpCard"><BadgeCheck /><b>You’re working with a local business.</b><p>LocalLift provides the portal, but your quote, schedule, and work agreement are directly with {business.name}.</p></section>
    </aside></div>
  </main>;
}
