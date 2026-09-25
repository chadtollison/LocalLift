import { ClipboardList, Plus } from "lucide-react";
import { getBootstrap } from "@/lib/api";
import { LeadInbox } from "@/components/lead-inbox";
export default async function LeadsPage(){const data=await getBootstrap();return <div className="appContent"><section className="pageTitle"><div><span className="eyebrow"><ClipboardList size={15}/> Unified lead inbox</span><h1>Every opportunity in one place.</h1><p>Website requests, missed calls, Facebook, Google, and referrals—without hunting through five apps.</p></div><button className="button primary"><Plus/> Add lead</button></section><LeadInbox initialLeads={data.leads||[]}/></div>}
