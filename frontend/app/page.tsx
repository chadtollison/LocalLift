import Link from "next/link";
import { ArrowRight, BadgeCheck, CloudLightning, MapPin, Megaphone, Star, Users } from "lucide-react";
import { MarketingNav } from "@/components/marketing-nav";
import { Logo } from "@/components/logo";

const features = [
  {icon: Megaphone, title: "Be everywhere at once", text: "Prepare Google, Facebook, Instagram, and customer messages from one clear workspace."},
  {icon: CloudLightning, title: "Weather Mode built for the South", text: "Change hours, pause delivery, reschedule appointments, and alert customers and employees in one action."},
  {icon: Users, title: "Turn customers into regulars", text: "Own your customer list, loyalty activity, reviews, appointments, and direct orders."},
  {icon: MapPin, title: "Your own professional website", text: "Launch a branded service site and private customer portal—even if your business started with a Facebook post."},
];
export default function Home() {
  return <main><MarketingNav/>
    <section className="hero wrap"><div className="heroCopy"><span className="eyebrow"><MapPin size={15}/> Built for hometown businesses</span>
      <h1>Your business.<br/><em>Your customers.</em><br/>One place to grow.</h1>
      <p>LocalLift helps independent businesses manage their online presence, customer relationships, and the moments when plans change fast.</p>
      <div className="heroActions"><Link className="button primary large" href="/subscribe">Start your free trial <ArrowRight size={18}/></Link><Link className="button ghost large" href="/storefront">See the customer view</Link></div>
      <div className="trust"><span><BadgeCheck/> No setup fee</span><span><BadgeCheck/> Cancel anytime</span><span><BadgeCheck/> Mississippi-built idea</span></div>
    </div><div className="heroVisual"><div className="dashboardPreview"><div className="previewTop"><span>Today at Main Street Kitchen</span><span className="online">● Open</span></div><div className="miniStats"><div><b>$1,284</b><span>Sales</span></div><div><b>37</b><span>Orders</span></div><div><b>4.9 <Star size={15}/></b><span>Rating</span></div></div><div className="weatherCard"><CloudLightning/><div><b>Storms moving into Choctaw County?</b><span>Prepare every customer update in under a minute.</span></div><button>Open Weather Mode</button></div><div className="activity"><span className="channel google">G</span><div><b>Google post ready</b><span>Friday Family Supper · Draft</span></div><span>Now</span></div><div className="activity"><span className="channel fb">f</span><div><b>New customer review</b><span>“The easiest way to order local.”</span></div><span>8m</span></div></div></div>
    </section>
    <section className="proof"><div className="wrap proofGrid"><div><b>7</b><span>business types supported</span></div><div><b>1 click</b><span>to launch Weather Mode</span></div><div><b>4+</b><span>channels from one composer</span></div><div><b>100%</b><span>your customer relationships</span></div></div></section>
    <section id="features" className="section wrap"><div className="sectionHeading"><span className="eyebrow">Everything local owners need</span><h2>Less juggling. More growing.</h2><p>Built for restaurants, trades, side hustles, and every kind of local service.</p></div><div className="featureGrid">{features.map(({icon: Icon, title, text}) => <article className="feature" key={title}><div className="featureIcon"><Icon/></div><h3>{title}</h3><p>{text}</p><Link href={title.includes("website")?"/sites/tollison-painting":"/dashboard"}>Explore it <ArrowRight size={16}/></Link></article>)}</div></section>
    <section className="weatherPitch"><div className="wrap weatherPitchInner"><div><span className="eyebrow light">Southern resilience, built in</span><h2>When the weather changes,<br/>your whole business responds.</h2><p>From tornado warnings to icy roads, LocalLift coordinates the updates that normally take an owner an hour—without losing the human voice customers trust.</p><Link className="button white large" href="/dashboard/weather">Explore Weather Mode</Link></div><div className="checkList">{["Announce delayed openings or closures","Update website hours","Prepare Google and social posts","Text appointment customers","Reschedule bookings","Pause delivery","Notify employees","Publish emergency availability"].map(x=><span key={x}><BadgeCheck/> {x}</span>)}</div></div></section>
    <section id="pricing" className="section wrap pricingSection"><div className="sectionHeading"><span className="eyebrow">Five ways to grow</span><h2>Start where you are. Move up when you’re ready.</h2><p>From a weekend side hustle to an established small business starting online from zero.</p></div><div className="pricingGrid fiveTierPricing">{[
      ["Community","$0","Launch a LocalLift page with three services, a quote form, and up to five leads each month."],
      ["Starter","$29","Unlimited leads, customer portal, quote requests, appointments, and review tools."],
      ["Growth","$79","Add SMS, campaigns, payments, recurring work, Weather Mode, and automated follow-up."],
      ["Crew","$149","Employee access, team scheduling, dispatching, routes, time tracking, and job profitability."],
      ["Small Business","$249","For an established business with no online presence: complete website launch, custom domain, priority onboarding, listings, CRM, team tools, and ongoing marketing setup."]
    ].map(([name,price,text],i)=><article className={`priceCard ${i===2?"featured":""} ${i===4?"smallBusinessTier":""}`} key={name}>{i===2&&<span className="popular">Most popular</span>}{i===4&&<span className="popular premium">Complete launch</span>}<h3>{name}</h3><div className="price">{price}<span>{price==="$0"?" forever":"/mo"}</span></div><p>{text}</p><Link className={`button ${i===2||i===4?"primary":"ghost"}`} href={`/subscribe?plan=${name.toLowerCase().replace(" ","_")}`}>{i===0?"Start free":`Choose ${name}`}</Link></article>)}</div></section>
    <footer><div className="wrap"><Logo/><p>Local business, lifted.</p><span>© 2026 LocalLift. Demo product.</span></div></footer>
  </main>;
}
