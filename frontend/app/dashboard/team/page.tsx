import { UserRoundCog } from "lucide-react";
import { TeamManager } from "@/components/team-manager";
export default function TeamPage(){return <div className="appContent"><section className="pageTitle"><div><span className="eyebrow"><UserRoundCog size={15}/> Organization & users</span><h1>Bring in help without giving away control.</h1><p>Invite employees or helpers and decide exactly what each person can see, create, approve, and publish.</p></div></section><TeamManager/></div>}
