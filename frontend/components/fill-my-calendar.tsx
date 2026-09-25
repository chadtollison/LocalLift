"use client";

import { useMemo, useState } from "react";
import {
  BadgeCheck,
  CalendarCheck,
  CalendarRange,
  Check,
  ChevronRight,
  CircleDollarSign,
  Clock3,
  MessageSquareText,
  RefreshCcw,
  Send,
  ShieldCheck,
  Sparkles,
  Users,
} from "lucide-react";

type Customer = {
  id: string | number;
  name: string;
  phone?: string;
  email?: string;
  sms_opt_in?: boolean;
  marketing_opt_in?: boolean;
  last_service_at?: string | null;
  preferred_service?: string;
  estimated_customer_value?: string | number;
};

type Opening = { date: string; label: string; weekday: string; available: number };

function makeOpenings(): Opening[] {
  const dates: Opening[] = [];
  const cursor = new Date();
  cursor.setHours(12, 0, 0, 0);
  for (let offset = 1; dates.length < 8; offset += 1) {
    const date = new Date(cursor);
    date.setDate(cursor.getDate() + offset);
    if (date.getDay() === 0 || date.getDay() === 6) continue;
    const index = dates.length;
    dates.push({
      date: date.toISOString().slice(0, 10),
      weekday: date.toLocaleDateString("en-US", { weekday: "short" }),
      label: date.toLocaleDateString("en-US", { month: "short", day: "numeric" }),
      available: [2, 1, 3, 2, 2, 1, 3, 2][index],
    });
  }
  return dates;
}

export function FillMyCalendar({
  initialCustomers = [],
  businessName = "Tollison Painting & Repair",
}: {
  initialCustomers?: Customer[];
  appointments?: unknown[];
  businessName?: string;
}) {
  const openings = useMemo(makeOpenings, []);
  const [service, setService] = useState("All services");
  const [inactiveDays, setInactiveDays] = useState(120);
  const [goal, setGoal] = useState(3);
  const [offer, setOffer] = useState("Free color consultation with a booked project");
  const [selectedDates, setSelectedDates] = useState<string[]>(openings.slice(0, 3).map((day) => day.date));
  const [launched, setLaunched] = useState(false);
  const [replies, setReplies] = useState<(string | number)[]>([]);
  const [booked, setBooked] = useState<(string | number)[]>([]);

  const cutoff = useMemo(() => Date.now() - inactiveDays * 86_400_000, [inactiveDays]);
  const consented = initialCustomers.filter((customer) => customer.marketing_opt_in && customer.sms_opt_in);
  const excluded = initialCustomers.filter((customer) => !customer.marketing_opt_in || !customer.sms_opt_in);
  const eligible = consented.filter((customer) => {
    const oldEnough = customer.last_service_at ? new Date(customer.last_service_at).getTime() <= cutoff : true;
    const serviceMatch = service === "All services" || customer.preferred_service === service;
    return oldEnough && serviceMatch;
  });
  const selectedOpenings = openings.filter((opening) => selectedDates.includes(opening.date));
  const totalSlots = selectedOpenings.reduce((sum, opening) => sum + opening.available, 0);
  const projectedValue = eligible.reduce((sum, customer) => sum + Number(customer.estimated_customer_value || 0), 0);
  const dateRange = selectedOpenings.length
    ? `${selectedOpenings[0].label}–${selectedOpenings[selectedOpenings.length - 1].label}`
    : "your next openings";
  const message = `Hi from ${businessName}! We have a few ${service === "All services" ? "service" : service.toLowerCase()} openings ${dateRange}. ${offer}. Reply BOOK for a spot. Reply STOP to opt out.`;

  function toggleDate(date: string) {
    setSelectedDates((current) => current.includes(date) ? current.filter((value) => value !== date) : [...current, date]);
  }

  function markReply(id: string | number) {
    setReplies((current) => current.includes(id) ? current : [...current, id]);
  }

  function bookCustomer(id: string | number) {
    setReplies((current) => current.includes(id) ? current : [...current, id]);
    setBooked((current) => current.includes(id) ? current : [...current, id]);
  }

  if (launched) {
    const complete = booked.length >= goal;
    return <div className="fillCalendarCampaign">
      <section className="campaignHero panel">
        <div className="campaignStatusIcon"><Send /></div>
        <div>
          <span className="eyebrow">Campaign {complete ? "complete" : "active"}</span>
          <h1>{complete ? "The openings are filled." : "Your past customers have the first chance."}</h1>
          <p>{eligible.length} consented customers received a personal message for {dateRange}. LocalLift stops outreach when {goal} jobs are booked.</p>
        </div>
        <i className={`campaignLive ${complete ? "complete" : ""}`}>{complete ? "Goal reached" : "Sending"}</i>
      </section>

      <section className="fillMetricGrid">
        <article><Send /><span>Messages sent</span><b>{eligible.length}</b><small>Consent checked</small></article>
        <article><MessageSquareText /><span>Replies</span><b>{replies.length}</b><small>{eligible.length ? Math.round((replies.length / eligible.length) * 100) : 0}% response rate</small></article>
        <article><CalendarCheck /><span>Jobs booked</span><b>{booked.length} / {goal}</b><small>{Math.max(0, goal - booked.length)} to goal</small></article>
        <article><CircleDollarSign /><span>Booked value</span><b>${booked.reduce<number>((sum, id) => sum + Number(eligible.find((customer) => customer.id === id)?.estimated_customer_value || 0), 0).toLocaleString()}</b><small>Estimated</small></article>
      </section>

      <section className="campaignResults panel">
        <div className="panelHead"><div><h2>Customer responses</h2><p>Turn replies into confirmed jobs without losing the conversation.</p></div><button className="button ghost" onClick={() => setLaunched(false)}>Edit campaign</button></div>
        {eligible.map((customer, index) => {
          const hasReplied = replies.includes(customer.id);
          const isBooked = booked.includes(customer.id);
          return <div className="campaignCustomer" key={customer.id}>
            <span className="customerInitials">{customer.name.split(" ").map((part) => part[0]).slice(0, 2).join("")}</span>
            <div><b>{customer.name}</b><small>{customer.preferred_service || "Past customer"} · Est. ${Number(customer.estimated_customer_value || 0).toLocaleString()} value</small></div>
            <i className={`responseStatus ${isBooked ? "booked" : hasReplied ? "replied" : "sent"}`}>{isBooked ? "Booked" : hasReplied ? "Replied BOOK" : "Delivered"}</i>
            {!complete && !hasReplied && index < Math.max(2, goal) && <button className="button soft" onClick={() => markReply(customer.id)}>Simulate reply</button>}
            {!complete && hasReplied && !isBooked && <button className="button primary" onClick={() => bookCustomer(customer.id)}><CalendarCheck /> Book opening</button>}
            {isBooked && <span className="bookedCheck"><BadgeCheck /> Added to calendar</span>}
          </div>;
        })}
      </section>
    </div>;
  }

  return <div className="fillCalendarLayout">
    <section className="fillCalendarMain">
      <article className="panel fillStep">
        <header><span>1</span><div><h2>Choose the openings you want to fill</h2><p>Only offer dates when you genuinely have capacity.</p></div></header>
        <div className="openingGrid">
          {openings.map((opening) => <button key={opening.date} className={selectedDates.includes(opening.date) ? "selected" : ""} onClick={() => toggleDate(opening.date)}>
            <span>{opening.weekday}</span><b>{opening.label}</b><small>{opening.available} {opening.available === 1 ? "opening" : "openings"}</small>{selectedDates.includes(opening.date) && <Check />}
          </button>)}
        </div>
        <div className="capacitySummary"><CalendarRange /><span><b>{totalSlots} real openings selected</b><small>LocalLift will stop after your goal is reached.</small></span></div>
      </article>

      <article className="panel fillStep">
        <header><span>2</span><div><h2>Find the right past customers</h2><p>Target people who know the business—not a cold lead list.</p></div></header>
        <div className="targetControls">
          <label>Service<select aria-label="Target service" value={service} onChange={(event) => setService(event.target.value)}><option>All services</option><option>Interior Painting</option><option>Exterior Painting</option><option>Pressure Washing</option><option>Drywall Repair</option></select></label>
          <label>Last visit was at least<select aria-label="Inactive period" value={inactiveDays} onChange={(event) => setInactiveDays(Number(event.target.value))}><option value={90}>90 days ago</option><option value={120}>120 days ago</option><option value={180}>180 days ago</option></select></label>
          <label>Booking goal<select aria-label="Booking goal" value={goal} onChange={(event) => setGoal(Number(event.target.value))}>{[1, 2, 3, 4, 5, 6, 8, 10].map((number) => <option value={number} key={number}>{number} jobs</option>)}</select></label>
        </div>
        <div className="audienceSummary">
          <div><Users /><span><b>{eligible.length} eligible customers</b><small>Past customers matching this campaign</small></span></div>
          <div><ShieldCheck /><span><b>{excluded.length} protected</b><small>Excluded because marketing consent is missing</small></span></div>
          <div><CircleDollarSign /><span><b>${projectedValue.toLocaleString()}</b><small>Potential customer value</small></span></div>
        </div>
        <div className="candidateList">{eligible.length ? eligible.map((customer) => <span key={customer.id}><i><Check /></i><b>{customer.name}</b><small>{customer.preferred_service || "Past customer"}</small><em>{customer.phone}</em></span>) : <p>No consented customers match this filter. Widen the service or inactive period.</p>}</div>
      </article>

      <article className="panel fillStep">
        <header><span>3</span><div><h2>Send a helpful, local message</h2><p>Personal, specific, and easy to decline.</p></div></header>
        <label className="offerField">Optional reason to come back<input aria-label="Campaign offer" value={offer} onChange={(event) => setOffer(event.target.value)} /></label>
        <div className="messagePreview"><span className="customerInitials">TP</span><div><small>SMS preview</small><p>{message}</p><em>{message.length} characters · Business identity and STOP language included</em></div></div>
      </article>
    </section>

    <aside className="fillCalendarSide">
      <article className="fillLaunchCard panel">
        <span className="eyebrow"><Sparkles /> Revenue opportunity</span>
        <h2>Fill {goal} empty {goal === 1 ? "spot" : "spots"}</h2>
        <div className="fillLaunchSummary"><span><CalendarRange />Dates <b>{dateRange}</b></span><span><Users />Audience <b>{eligible.length} customers</b></span><span><Clock3 />Stops at <b>{goal} bookings</b></span><span><CircleDollarSign />Potential <b>${projectedValue.toLocaleString()}</b></span></div>
        <button className="button primary large full" disabled={!eligible.length || !selectedDates.length} onClick={() => setLaunched(true)}><Send /> Launch to {eligible.length} customers</button>
        <p><ShieldCheck /> Demo mode: no real text messages are sent. Production delivery requires a connected messaging provider and recorded consent.</p>
      </article>
      <article className="panel fillHowItWorks">
        <h3>How LocalLift protects trust</h3>
        {["Uses only consented customer records", "Stops messages when the booking goal is met", "Includes a clear opt-out on every SMS", "Keeps replies and bookings tied to the campaign"].map((item) => <span key={item}><BadgeCheck />{item}</span>)}
      </article>
      <a className="fillPipelineLink" href="/dashboard/calendar"><CalendarCheck /><span><b>See the full job calendar</b><small>Review crews, travel, and confirmed work</small></span><ChevronRight /></a>
    </aside>
  </div>;
}
