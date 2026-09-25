import { Megaphone } from "lucide-react";
import { SocialComposer } from "@/components/social-composer";
import { getBootstrap } from "@/lib/api";
export default async function Social(){const data=await getBootstrap();return <div className="appContent"><section className="pageTitle"><div><span className="eyebrow"><Megaphone size={15}/> Social hub</span><h1>Show up without slowing down.</h1><p>Write one authentic update and prepare it for every place your customers follow you.</p></div></section><SocialComposer businessId={data.business.id}/></div>}
