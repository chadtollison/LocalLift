"use client";

import { useMemo, useState } from "react";
import { BadgeCheck, CalendarCheck, Check, CreditCard, LockKeyhole, MessageSquareText, ShieldCheck } from "lucide-react";
import { apiPost } from "@/lib/api";

type QuoteOption = { id: string; name: string; description: string; line_items: { description: string; amount: string | number }[]; total: string | number; recommended?: boolean };
type Phase = "choose" | "deposit" | "schedule" | "complete";

function defaultDate() {
  const date = new Date();
  date.setDate(date.getDate() + 7);
  return date.toISOString().slice(0, 10);
}

export function QuoteActions({
  token,
  demo = false,
  options = [],
  depositPercent = 25,
}: {
  token: string;
  demo?: boolean;
  options?: QuoteOption[];
  depositPercent?: number;
}) {
  const [selected, setSelected] = useState(options.find((option) => option.recommended)?.id || options[0]?.id || "");
  const [phase, setPhase] = useState<Phase>("choose");
  const [busy, setBusy] = useState(false);
  const [date, setDate] = useState(defaultDate);
  const [time, setTime] = useState("09:00");
  const chosen = options.find((option) => option.id === selected);
  const depositAmount = useMemo(() => Number(chosen?.total || 0) * depositPercent / 100, [chosen, depositPercent]);

  async function accept() {
    setBusy(true);
    try {
      if (!demo) await apiPost(`/portal/${token}/`, { action: "accept_quote", ...(selected ? { option_id: selected } : {}) });
      setPhase(depositPercent > 0 ? "deposit" : "schedule");
    } finally { setBusy(false); }
  }

  async function payDeposit() {
    setBusy(true);
    try {
      if (!demo) await apiPost(`/portal/${token}/`, { action: "pay_deposit", payment_reference: "customer-portal-payment" });
      setPhase("schedule");
    } finally { setBusy(false); }
  }

  async function schedule() {
    setBusy(true);
    try {
      if (!demo) await apiPost(`/portal/${token}/`, { action: "schedule_job", starts_at: `${date}T${time}:00` });
      setPhase("complete");
    } finally { setBusy(false); }
  }

  if (phase === "complete") return <div className="portalCheckoutComplete">
    <div><CalendarCheck /></div><span className="eyebrow">You’re on the calendar</span><h3>Project scheduled</h3><p>{chosen?.name} was approved, the deposit was recorded, and your requested start time is <b>{new Date(`${date}T${time}:00`).toLocaleString("en-US", { month: "long", day: "numeric", hour: "numeric", minute: "2-digit" })}</b>.</p><small>The business will confirm crew availability and final details.</small>
  </div>;

  if (phase === "schedule") return <div className="portalCheckoutStep">
    <div className="quoteAccepted"><BadgeCheck /><div><b>{chosen ? `${chosen.name} option approved` : "Quote accepted"}</b><span>{depositPercent > 0 ? `Your $${depositAmount.toLocaleString(undefined, { minimumFractionDigits: 2 })} deposit is recorded.` : "No deposit is required."}</span></div></div>
    <div className="checkoutHeading"><span><CalendarCheck /></span><div><small>FINAL STEP</small><h3>Choose a preferred start time</h3><p>The business will confirm crew availability.</p></div></div>
    <div className="scheduleFields"><label>Preferred date<input aria-label="Preferred job date" type="date" value={date} onChange={(event) => setDate(event.target.value)} /></label><label>Preferred time<select aria-label="Preferred job time" value={time} onChange={(event) => setTime(event.target.value)}><option value="08:00">8:00 AM</option><option value="09:00">9:00 AM</option><option value="13:00">1:00 PM</option><option value="15:00">3:00 PM</option></select></label></div>
    <button className="button primary large full" disabled={busy || !date} onClick={schedule}>{busy ? "Scheduling…" : "Request this start time"}</button>
  </div>;

  if (phase === "deposit") return <div className="portalCheckoutStep">
    <div className="quoteAccepted"><BadgeCheck /><div><b>{chosen ? `${chosen.name} option approved` : "Quote accepted"}</b><span>The business has been notified. Reserve your place with the requested deposit.</span></div></div>
    <div className="checkoutHeading"><span><CreditCard /></span><div><small>NEXT STEP</small><h3>Pay ${depositAmount.toLocaleString(undefined, { minimumFractionDigits: 2 })} deposit</h3><p>{depositPercent}% of the approved ${Number(chosen?.total || 0).toLocaleString(undefined, { minimumFractionDigits: 2 })} total.</p></div></div>
    <div className="demoPayment"><div><span>Card number</span><b>•••• •••• •••• 4242</b></div><div><span>Expires</span><b>12/30</b></div><div><span>Security</span><b>•••</b></div></div>
    <button className="button primary large full" disabled={busy} onClick={payDeposit}><LockKeyhole /> {busy ? "Recording…" : `Pay deposit — $${depositAmount.toLocaleString(undefined, { minimumFractionDigits: 2 })}`}</button>
    <p className="paymentDisclosure"><ShieldCheck /> Demonstration checkout only. No card is charged.</p>
  </div>;

  return <>
    {options.length > 0 && <div className="customerQuoteOptions">{options.map((option) => <button type="button" onClick={() => setSelected(option.id)} className={`${selected === option.id ? "selected" : ""} ${option.recommended ? "recommended" : ""}`} key={option.id}>
      {option.recommended && <i>Most popular</i>}<header><span><em>{selected === option.id && <Check />}</em><b>{option.name}</b></span><strong>${Number(option.total).toLocaleString(undefined, { minimumFractionDigits: 2 })}</strong></header><p>{option.description}</p><div>{option.line_items.map((line) => <span key={line.description}><small>{line.description}</small><b>${Number(line.amount).toLocaleString()}</b></span>)}</div>
    </button>)}</div>}
    {chosen && depositPercent > 0 && <div className="depositPreview"><CreditCard /><span><b>${depositAmount.toLocaleString(undefined, { minimumFractionDigits: 2 })} deposit after approval</b><small>Then choose your preferred start date here.</small></span></div>}
    <div className="quoteActions"><button onClick={accept} disabled={busy || Boolean(options.length && !selected)} className="button primary large">{busy ? "Approving…" : chosen ? `Approve ${chosen.name} — $${Number(chosen.total).toLocaleString()}` : "Accept quote"}</button><button className="button ghost large"><MessageSquareText /> Ask a question</button></div>
  </>;
}
