"use client";
import { useState } from "react";
import { AlertTriangle, BadgeCheck, Building2, CalendarClock, CloudLightning, Facebook, Globe2, Megaphone, MessageSquareText, Truck, Users } from "lucide-react";
import { apiPost } from "@/lib/api";

const modes = [
  ["delayed", "Delayed opening", "Open later than normal", CalendarClock], ["closed", "Weather closure", "Close until conditions improve", CloudLightning],
  ["early_close", "Closing early", "Help everyone travel safely", Building2], ["delivery_pause", "Pause delivery", "Keep pickup available", Truck],
  ["emergency_service", "Emergency service", "Accept urgent storm requests", AlertTriangle],
] as const;
export function WeatherConsole({businessId}: {businessId: string}) {
  const [mode,setMode]=useState("closed"); const [saving,setSaving]=useState(false); const [done,setDone]=useState(false);
  const [channels,setChannels]=useState(["website","google","facebook","sms"]);
  function toggle(v:string){setChannels(x=>x.includes(v)?x.filter(y=>y!==v):[...x,v]);}
  async function activate(){setSaving(true); try { if(businessId!=="demo") await apiPost(`/businesses/${businessId}/weather/`,{mode,pause_delivery:mode!=="emergency_service",reschedule_appointments:true,notify_customers:true,notify_employees:true,publish_channels:channels}); setDone(true);} finally{setSaving(false)}}
  return <>{done&&<div className="successBanner"><BadgeCheck/><div><b>Weather Mode activated</b><span>Your website alert and channel drafts are ready. Demo providers did not send live messages.</span></div><button onClick={()=>setDone(false)}>×</button></div>}
    <div className="weatherConsole"><section className="weatherSetup"><div className="step"><span>1</span><div><h2>Choose what’s happening</h2><p>Pick the response that matches your business today.</p></div></div><div className="modeGrid">{modes.map(([value,title,text,Icon])=><button key={value} onClick={()=>setMode(value)} className={mode===value?"selected":""}><Icon/><b>{title}</b><span>{text}</span>{mode===value&&<BadgeCheck className="selectedCheck"/>}</button>)}</div>
      <div className="step second"><span>2</span><div><h2>Choose where to update</h2><p>LocalLift prepares every selected channel together.</p></div></div><div className="channelChecks">{[["website","Website",Globe2],["google","Google Business",Megaphone],["facebook","Facebook",Facebook],["sms","Customer texts",MessageSquareText],["employees","Employees",Users],["appointments","Appointments",CalendarClock]].map(([value,label,Icon])=>{const C=Icon as typeof Globe2; return <button key={value as string} onClick={()=>toggle(value as string)} className={channels.includes(value as string)?"checked":""}><C/><span>{label as string}</span><i>{channels.includes(value as string)?"✓":"+"}</i></button>})}</div>
      <button className="button danger large activate" disabled={saving} onClick={activate}><CloudLightning/>{saving?"Preparing updates…":"Activate Weather Mode"}</button><p className="safeNote">Nothing publishes to a live provider until its account is connected and authorized.</p></section>
      <aside className="weatherPreview"><span className="previewLabel">Customer preview</span><div className="phone"><div className="phoneTop"><span>9:41</span><span>● ● ●</span></div><div className="phoneSite"><b>Main Street Kitchen</b><div className="publicAlert"><CloudLightning/><b>{mode==="delayed"?"Opening Later Today":mode==="early_close"?"Closing Early Today":mode==="delivery_pause"?"Delivery Temporarily Paused":mode==="emergency_service"?"Storm Emergency Service Available":"Closed Due to Weather"}</b><p>For the safety of our customers and team, our operations are changing due to local weather conditions.</p><span>Updated just now</span></div><h3>Local favorites.<br/>Made with heart.</h3><button>See today’s update</button></div></div></aside>
    </div></>;
}
