"use client";

import { useState } from "react";
import {
  BadgeCheck,
  Banknote,
  BellRing,
  Calculator,
  CalendarCheck,
  ChevronDown,
  Clock3,
  Copy,
  FileSignature,
  Link2,
  Plus,
  Send,
  Sparkles,
  Trash2,
} from "lucide-react";

type Option = { name: string; description: string; items: { description: string; amount: number }[]; recommended: boolean };
const starter: Option[] = [
  { name: "Good", description: "A clean, durable refresh using quality contractor-grade paint.", items: [{ description: "Surface preparation", amount: 250 }, { description: "Walls — labor and materials", amount: 1400 }], recommended: false },
  { name: "Better", description: "Our recommended complete finish with repairs, walls, and trim.", items: [{ description: "Preparation and drywall repairs", amount: 350 }, { description: "Premium washable wall paint", amount: 1450 }, { description: "Trim and touch-ups", amount: 400 }], recommended: true },
  { name: "Best", description: "Premium whole-room finish with ceilings, accent areas, and extended touch-up coverage.", items: [{ description: "Full preparation and repairs", amount: 450 }, { description: "Premium walls and trim", amount: 1800 }, { description: "Ceilings and accent areas", amount: 700 }], recommended: false },
];

export function QuoteBuilder({ lead }: { lead: any }) {
  const [options, setOptions] = useState(starter);
  const [sent, setSent] = useState(false);
  const [deposit, setDeposit] = useState(25);
  const [followUp, setFollowUp] = useState(true);
  const total = (option: Option) => option.items.reduce((sum, item) => sum + Number(item.amount), 0);
  const recommended = options.find((option) => option.recommended) || options[0];

  function updateItem(optionIndex: number, itemIndex: number, key: string, value: string) {
    setOptions((current) => current.map((option, index) => index === optionIndex ? {
      ...option,
      items: option.items.map((item, childIndex) => childIndex === itemIndex ? { ...item, [key]: key === "amount" ? Number(value) : value } : item),
    } : option));
  }

  function addItem(index: number) {
    setOptions((current) => current.map((option, optionIndex) => optionIndex === index ? { ...option, items: [...option.items, { description: "New line item", amount: 0 }] } : option));
  }

  if (sent) return <div className="quoteSent quoteToCashSent">
    <div className="sentIcon"><Send /></div>
    <span className="eyebrow">Quote-to-Cash started</span>
    <h2>Quote sent to {lead.customer_name}</h2>
    <p>LocalLift will keep this opportunity moving—from a helpful reminder to deposit and scheduling.</p>
    <div className="quoteCashTimeline">
      <div className="complete"><i><BadgeCheck /></i><span><b>Three choices sent</b><small>Private customer link is ready</small></span></div>
      <div className={followUp ? "active" : "muted"}><i><BellRing /></i><span><b>{followUp ? "Friendly follow-ups scheduled" : "Automatic follow-ups off"}</b><small>{followUp ? "Day 1 · Day 3 · Day 7, stopping after approval" : "You can follow up manually"}</small></span></div>
      <div><i><Banknote /></i><span><b>{deposit}% deposit after approval</b><small>${Math.round(total(recommended) * deposit / 100).toLocaleString()} on the recommended option</small></span></div>
      <div><i><CalendarCheck /></i><span><b>Customer chooses a date</b><small>Scheduling unlocks when the deposit is recorded</small></span></div>
    </div>
    <div className="sentActions"><a className="button primary" href="/portal/demo-painting-job">Preview customer checkout</a><button className="button ghost" onClick={() => setSent(false)}>Return to quote</button></div>
    <small className="demoDisclosure">Demo mode does not send a real message or charge a payment method.</small>
  </div>;

  return <div className="quoteBuilderLayout">
    <section className="quoteWorkspace">
      <div className="quoteLead"><div><span>QUOTE FOR</span><h2>{lead.customer_name}</h2><p>{lead.service} · {lead.service_address}</p></div><button className="button soft"><Sparkles /> Improve wording</button></div>
      <div className="optionTabs">{options.map((option) => <button key={option.name} className={option.recommended ? "active" : ""}>{option.name}{option.recommended && <span>Recommended</span>}</button>)}</div>
      <div className="quoteOptions">{options.map((option, optionIndex) => <article className={option.recommended ? "recommended" : ""} key={option.name}>
        {option.recommended && <span className="recommendedFlag"><BadgeCheck /> Recommended</span>}
        <div className="optionHead"><div><label>Option name<input value={option.name} onChange={(event) => setOptions((current) => current.map((value, index) => index === optionIndex ? { ...value, name: event.target.value } : value))} /></label><label>Description<textarea rows={2} value={option.description} onChange={(event) => setOptions((current) => current.map((value, index) => index === optionIndex ? { ...value, description: event.target.value } : value))} /></label></div><button aria-label={`Copy ${option.name} option`}><Copy /></button></div>
        <div className="quoteLineHead"><span>Description</span><span>Amount</span><span /></div>
        {option.items.map((item, itemIndex) => <div className="quoteLine" key={`${item.description}-${itemIndex}`}><input value={item.description} onChange={(event) => updateItem(optionIndex, itemIndex, "description", event.target.value)} /><span>$<input type="number" value={item.amount} onChange={(event) => updateItem(optionIndex, itemIndex, "amount", event.target.value)} /></span><button aria-label={`Remove ${item.description}`} onClick={() => setOptions((current) => current.map((value, index) => index === optionIndex ? { ...value, items: value.items.filter((_, childIndex) => childIndex !== itemIndex) } : value))}><Trash2 /></button></div>)}
        <button className="addLine" onClick={() => addItem(optionIndex)}><Plus /> Add line item</button>
        <footer><span>Option total</span><b>${total(option).toLocaleString(undefined, { minimumFractionDigits: 2 })}</b></footer>
      </article>)}</div>
      <div className="quoteTerms"><label>Terms and project notes<textarea rows={3} defaultValue={`Price includes standard materials and surface preparation. A ${deposit}% deposit reserves the scheduled start date. Any work outside this scope requires written approval.`} /></label></div>
    </section>

    <aside className="quoteSummary panel">
      <div className="panelHead"><div><h2>Quote-to-Cash setup</h2><p>Q-{String(lead.id).slice(-4).toUpperCase()}</p></div></div>
      <div className="summaryCustomer"><b>{lead.customer_name}</b><span>{lead.customer_email || lead.customer_phone}</span><span>{lead.service_address}</span></div>
      <div className="summaryOptions">{options.map((option) => <div key={option.name}><span>{option.name}</span><b>${total(option).toLocaleString()}</b></div>)}</div>
      <label className="depositSetting"><span><b>Deposit after approval</b><small>Required before self-scheduling</small></span><div className="selectButton"><select aria-label="Deposit percentage" value={deposit} onChange={(event) => setDeposit(Number(event.target.value))}><option value={0}>None</option><option value={10}>10%</option><option value={25}>25%</option><option value={50}>50%</option></select><ChevronDown /></div></label>
      <label className="approvalToggle"><input type="checkbox" checked={followUp} onChange={(event) => setFollowUp(event.target.checked)} /><i /><span><b>Automatic quote follow-up</b><small>Helpful reminders stop after a reply or approval</small></span></label>
      {followUp && <div className="followUpSequence"><span><Clock3 /><b>Day 1</b><small>Quote link reminder</small></span><span><Clock3 /><b>Day 3</b><small>Offer help choosing</small></span><span><Clock3 /><b>Day 7</b><small>Final friendly check-in</small></span></div>}
      <label className="approvalToggle"><input type="checkbox" defaultChecked /><i /><span><b>Electronic approval</b><small>Customer agrees to the quote terms</small></span></label>
      <button className="button primary large full" onClick={() => setSent(true)}><Send /> Send and start follow-up</button>
      <a className="button ghost full" href="/portal/demo-painting-job"><FileSignature /> Preview customer view</a>
      <p className="secure"><Link2 /> One private link handles choices, deposit, and scheduling.</p>
      <p className="secure"><Calculator /> Totals update automatically as line items change.</p>
    </aside>
  </div>;
}
