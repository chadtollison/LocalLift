import Link from "next/link";
import { ArrowLeft, MapPin } from "lucide-react";
import { getBootstrap } from "@/lib/api";
import { QuoteBuilder } from "@/components/quote-builder";
export default async function LeadQuotePage({params}:{params:Promise<{id:string}>}){const {id}=await params;const data=await getBootstrap();const lead=(data.leads||[]).find((x:any)=>String(x.id)===id)||data.leads?.[0]||{id,customer_name:"Sarah Johnson",service:"Interior Painting",service_address:"Mathiston, MS"};return <div className="appContent"><div className="backLine"><Link href="/dashboard/leads"><ArrowLeft/> Back to leads</Link><span><MapPin/> {lead.service_address}</span></div><section className="pageTitle"><div><span className="eyebrow">Good · Better · Best</span><h1>Build a quote customers can understand.</h1><p>Give {lead.customer_name} clear choices while protecting your time, materials, and profit.</p></div></section><QuoteBuilder lead={lead}/></div>}
