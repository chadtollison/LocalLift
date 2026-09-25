import { FillMyCalendar } from "@/components/fill-my-calendar";
import { getBootstrap } from "@/lib/api";

export default async function FillCalendarPage() {
  const data = await getBootstrap();
  return <div className="appContent">
    <section className="pageTitle">
      <div><span className="eyebrow">Repeat revenue</span><h1>Fill My Calendar</h1><p>Turn real openings into repeat jobs from customers who already trust you.</p></div>
    </section>
    <FillMyCalendar initialCustomers={data.customers_detail || []} appointments={data.appointments || []} businessName={data.business?.name} />
  </div>;
}
