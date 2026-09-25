import Link from "next/link";
import {
  ArrowRight,
  BadgeCheck,
  CalendarCheck,
  CircleDollarSign,
  Clock3,
  Globe2,
  MessageSquareText,
  PhoneCall,
  Quote,
  RefreshCcw,
  Rocket,
  Sparkles,
  Users,
} from "lucide-react";
import { getBootstrap } from "@/lib/api";

export default async function Dashboard() {
  const data = await getBootstrap();
  const leads = data.leads || [];
  const appointments = data.appointments || [];
  const missedCalls = data.missed_calls || [];
  const consentedCustomers = (data.customers_detail || []).filter((customer: any) => customer.sms_opt_in && customer.marketing_opt_in);
  const quoteLead = leads.find((lead: any) => lead.status === "quote_ready") || leads[0];
  const quoteValue = 4800;
  const recovered = missedCalls.filter((call: any) => ["replied", "converted"].includes(call.status)).length;

  const stages = [
    { number: "01", label: "Launch-in-a-Day", promise: "Look established and start taking requests.", detail: "Website · quote form · customer portal", href: "/dashboard/launchpad", action: "Finish launch", icon: Rocket, tone: "blue", metric: "83% ready" },
    { number: "02", label: "Job Rescue", promise: "Turn missed calls into written opportunities.", detail: `${missedCalls.length} missed call · ${recovered} conversation rescued`, href: "/dashboard/calls", action: "Open rescued calls", icon: PhoneCall, tone: "red", metric: `${recovered} recovered` },
    { number: "03", label: "Quote-to-Cash", promise: "Follow up, collect a deposit, and schedule.", detail: quoteLead ? `${quoteLead.customer_name} · ${quoteLead.service}` : "No quote waiting", href: quoteLead ? `/dashboard/leads/${quoteLead.id}` : "/dashboard/leads", action: "Move quote forward", icon: Quote, tone: "navy", metric: `$${quoteValue.toLocaleString()} open` },
    { number: "04", label: "Fill My Calendar", promise: "Bring trusted past customers back into open slots.", detail: `${consentedCustomers.length} consented past customers ready`, href: "/dashboard/fill-calendar", action: "Fill open days", icon: RefreshCcw, tone: "green", metric: "6 openings" },
  ];

  return <div className="appContent revenueOverview">
    <section className="revenueWelcome">
      <div><span className="eyebrow"><Sparkles /> LocalLift revenue system</span><h1>Turn local trust into booked work.</h1><p>One connected path from getting online to recovering leads, closing quotes, and keeping the calendar full.</p></div>
      <div className="revenueWelcomeActions"><Link className="button ghost" href="/sites/tollison-painting"><Globe2 /> View website</Link><Link className="button primary" href="/dashboard/leads">Open lead inbox <ArrowRight /></Link></div>
    </section>

    <section className="moneyMetrics">
      <article><span><MessageSquareText /></span><div><small>New opportunities</small><b>{leads.length}</b><em>Across web, phone, and social</em></div></article>
      <article><span><CircleDollarSign /></span><div><small>Open quote value</small><b>${quoteValue.toLocaleString()}</b><em>Deposits not yet collected</em></div></article>
      <article><span><CalendarCheck /></span><div><small>Upcoming jobs</small><b>{appointments.length}</b><em>Next 7 days</em></div></article>
      <article><span><Users /></span><div><small>Repeat-ready customers</small><b>{consentedCustomers.length}</b><em>Consent checked</em></div></article>
    </section>

    <section className="revenuePipeline">
      <div className="revenueSectionHead"><div><span className="eyebrow">The LocalLift loop</span><h2>Four ways to protect and grow revenue</h2></div><p>Each tool works alone. Together, they keep an opportunity moving until it becomes a booked job—and help bring that customer back later.</p></div>
      <div className="pipelineCards">{stages.map((stage, index) => <article className={`pipelineCard ${stage.tone}`} key={stage.label}>
        <header><span>{stage.number}</span><i><stage.icon /></i></header><em>{stage.metric}</em><h3>{stage.label}</h3><p>{stage.promise}</p><small>{stage.detail}</small><Link href={stage.href}>{stage.action} <ArrowRight /></Link>{index < stages.length - 1 && <div className="pipelineConnector"><ArrowRight /></div>}
      </article>)}</div>
    </section>

    <section className="revenueBottomGrid">
      <article className="panel moneyMoves"><div className="panelHead"><div><h2>Today’s money moves</h2><p>The smallest actions most likely to create revenue.</p></div><Clock3 /></div>
        <Link href={quoteLead ? `/dashboard/leads/${quoteLead.id}` : "/dashboard/leads"}><i className="urgent">1</i><span><b>Follow up on {quoteLead?.customer_name || "an open quote"}</b><small>A 25% deposit can move this job onto the calendar.</small></span><strong>~$550 deposit</strong><ArrowRight /></Link>
        <Link href="/dashboard/calls"><i>2</i><span><b>Reply to the rescued missed call</b><small>The customer already said what work they need.</small></span><strong>Warm lead</strong><ArrowRight /></Link>
        <Link href="/dashboard/fill-calendar"><i>3</i><span><b>Offer two open days to past customers</b><small>Use the consent-aware repeat customer list.</small></span><strong>6 open spots</strong><ArrowRight /></Link>
      </article>
      <article className="panel systemHealth"><div className="panelHead"><div><h2>Ready to earn</h2><p>Your customer path is connected.</p></div><BadgeCheck /></div>
        <div className="readinessRing"><span><b>83%</b><small>launch ready</small></span></div>
        {["Professional service website", "Private quote and payment portal", "Missed-call text rescue", "Consent-aware repeat campaigns"].map((item) => <span key={item}><BadgeCheck />{item}</span>)}
        <Link className="button soft full" href="/dashboard/launchpad">Complete Launch-in-a-Day</Link>
      </article>
    </section>
  </div>;
}
