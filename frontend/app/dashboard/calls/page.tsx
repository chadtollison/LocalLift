import { PhoneMissed } from "lucide-react";
import { getBootstrap } from "@/lib/api";
import { MissedCallRescue } from "@/components/missed-call-rescue";

export default async function MissedCallsPage(){const data=await getBootstrap();return <div className="appContent"><section className="pageTitle"><div><span className="eyebrow"><PhoneMissed/> Missed Call Rescue</span><h1>Never lose a local job to voicemail.</h1><p>Reply instantly, collect the project details, and turn the conversation into a trackable lead.</p></div></section><MissedCallRescue initialCalls={data.missed_calls||[]}/></div>}
