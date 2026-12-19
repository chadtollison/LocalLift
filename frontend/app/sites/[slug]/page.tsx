import type { CSSProperties } from "react";
import type { Metadata } from "next";
import { ArrowRight, BadgeCheck, Hammer, MapPin, Navigation, Phone, ShieldCheck, Star } from "lucide-react";
import { serviceDemo } from "@/lib/service-demo";
import { ServiceRequestForm } from "@/components/service-request-form";
import { buildLocalBusinessJsonLd, loadServiceSite, serializeJsonLd, siteUrlFor } from "@/lib/structured-data";

export async function generateMetadata({params}:{params:Promise<{slug:string}>}):Promise<Metadata>{
  const {slug}=await params;
  const data=await loadServiceSite(slug);
  const b=data.business;
  const areas=b.service_area_cities?.length?b.service_area_cities:[b.city].filter(Boolean);
  const url=siteUrlFor(b,slug);
  const description=b.description||`${b.name} serves ${areas.join(", ")}. Request a free quote online.`;
  return {title:`${b.name}${b.city?` | ${b.city}, ${b.state}`:""}`,description,alternates:{canonical:url},
    openGraph:{title:b.name,description,url,type:"website"}};
}

export default async function ServiceSite({params}:{params:Promise<{slug:string}>}){
  const {slug}=await params;
  const data=await loadServiceSite(slug);
  const b=data.business;
  const jsonLd=serializeJsonLd(buildLocalBusinessJsonLd(data,siteUrlFor(b,slug)));
  const areas=b.service_area_cities?.length?b.service_area_cities:[b.city].filter(Boolean);
  const serviceArea=areas.slice(0,3).join(", ");
  const logo=b.logo_text||b.name.split(" ").slice(0,2).map((word:string)=>word[0]).join("").toUpperCase();
  const style={"--service":b.brand?.primary||"#1247a5","--serviceAccent":b.brand?.accent||"#ef233c"} as CSSProperties;
  const directions=`https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(`${b.city}, ${b.state}`)}`;
  return <main className={`serviceSite theme-${b.website_template||"local_pro"}`} style={style}>
    <script type="application/ld+json" dangerouslySetInnerHTML={{__html:jsonLd}}/>
    <header><a className="serviceLogo" href="#"><span>{logo}</span><div><b>{b.name}</b><small>LOCALLY OWNED & OPERATED</small></div></a><nav><a href="#services">Services</a><a href="#work">Our work</a><a href="#reviews">Reviews</a><a href="#contact">Contact</a></nav><a className="button primary" href="#request">Get a free quote</a></header>
    <section className="serviceHero"><div><span className="servicePill"><MapPin/> Serving {serviceArea} & nearby communities</span><h1>{b.tagline||<>Good work.<br/><em>Done by local people.</em></>}</h1><p>{b.description}</p><div className="serviceHeroActions"><a className="button primary large" href="#request">Request a free quote <ArrowRight/></a><a className="callLink" href={`tel:${b.phone}`}><Phone/> <span>Call or text<b>{b.phone}</b></span></a></div><div className="serviceTrust"><span><BadgeCheck/> Free estimates</span><span><BadgeCheck/> Local & dependable</span><span><BadgeCheck/> Easy online scheduling</span></div></div><div className="projectCollage"><div className="projectMain">🏠</div><div>🎨</div><div>🛠️</div><span>PROUDLY<br/><b>LOCAL</b></span></div></section>
    <section id="services" className="serviceSection"><div className="storeSectionHead"><span>HOW WE CAN HELP</span><h2>Professional service without the runaround.</h2><p>Choose a service and tell us what you need. You do not have to know every detail.</p></div><div className="serviceCards">{data.services.map((service:any,index:number)=><article key={service.id}><span>{["🎨","🏡","🧰","💦"][index%4]}</span><h3>{service.name}</h3><p>{service.description}</p><a href="#request">Ask about this service <ArrowRight/></a></article>)}</div></section>
    {data.portfolio?.length>0&&<section id="work" className="portfolioSection"><div className="storeSectionHead"><span>BEFORE & AFTER</span><h2>See what local work looks like.</h2><p>Real project examples help customers understand the quality and type of work they can expect.</p></div><div className="portfolioGrid">{data.portfolio.map((item:any)=><article key={item.id}><div className="comparisonPhotos"><figure><img src={item.before_image_url} alt={`Before ${item.title}`}/><figcaption>Before</figcaption></figure><figure><img src={item.after_image_url} alt={`After ${item.title}`}/><figcaption>After</figcaption></figure></div><span>{item.service}</span><h3>{item.title}</h3><p>{item.description}</p></article>)}</div></section>}
    <section className="whyLocal"><div><span className="eyebrow light">Why choose local?</span><h2>A real person stands behind every job.</h2><p>No call centers and no wondering who is coming to your home. LocalLift gives small operators the professional tools customers expect while keeping the relationship personal.</p>{[[ShieldCheck,"Clear expectations"],[Hammer,"Work updates in your portal"],[Star,"Reputation built one job at a time"]].map(([Icon,text]:any)=><span key={text}><Icon/>{text}</span>)}</div><aside><b>From first message to finished job</b>{["Request your quote or appointment","Receive updates and a clear estimate","Approve the work online","Follow scheduling and job progress","Review the completed work"].map((item,index)=><div key={item}><i>{index+1}</i><span>{item}</span></div>)}</aside></section>
    <section className="serviceAreaBand"><div><MapPin/><span><b>Serving {areas.join(" · ")}</b><small>Up to {b.service_radius_miles||25} miles from {b.city}. {Number(b.travel_fee)>0?`No travel charge within ${b.free_travel_miles} miles; $${Number(b.travel_fee).toFixed(0)} beyond the free zone.`:"Ask about availability in your area."}</small></span></div><a className="button ghost" href={directions} target="_blank" rel="noreferrer"><Navigation/> Get directions</a></section>
    <section id="request" className="requestSection"><div className="requestIntro"><span className="eyebrow">Start your project</span><h2>Tell us what you need.</h2><p>It takes about two minutes. You’ll receive a private portal link where you can follow your request, view a quote, and stay in touch.</p><div className="ownerCard"><span>{logo}</span><div><b>{b.name}</b><small>Usually responds within one business day</small></div></div></div><ServiceRequestForm slug={data===serviceDemo?"tollison-painting-demo":slug} services={data.services}/></section>
    <section id="reviews" className="serviceReview"><div className="stars">★★★★★</div><blockquote>“{data.reviews[0]?.comment||"Dependable local service from start to finish."}”</blockquote><b>— {data.reviews[0]?.customer_name||"Local customer"}</b></section>
    <footer id="contact"><div><b>{b.name}</b><span>{b.full_address}</span><span>{b.phone}</span></div><small>Professional website and customer portal powered by LocalLift.</small></footer>
  </main>
}
