import { CalendarDays } from "lucide-react";
import { getBootstrap } from "@/lib/api";
import { ScheduleCalendar } from "@/components/schedule-calendar";

export default async function CalendarPage(){const data=await getBootstrap();return <div className="appContent"><section className="pageTitle"><div><span className="eyebrow"><CalendarDays/> Scheduling</span><h1>One calendar for estimates, jobs, and crews.</h1><p>Turn approved work into a clear schedule and reduce unnecessary driving.</p></div></section><ScheduleCalendar initialAppointments={data.appointments||[]}/></div>}
