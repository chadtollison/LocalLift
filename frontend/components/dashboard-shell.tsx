"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { BarChart3, BookOpen, Building2, CalendarDays, ClipboardList, CloudLightning, CreditCard, Home, MapPinned, Megaphone, MessageSquareText, Palette, PhoneMissed, QrCode, RefreshCcw, Settings, ShoppingBag, Star, UserRoundCog, Users } from "lucide-react";
import { Logo } from "./logo";

const nav = [
  ["Overview", "/dashboard", Home], ["Google Presence", "/dashboard/google", MapPinned],
  ["Social Hub", "/dashboard/social", Megaphone], ["Weather Mode", "/dashboard/weather", CloudLightning],
  ["LaunchPad", "/dashboard/launchpad", Palette], ["Leads & Quotes", "/dashboard/leads", ClipboardList],
  ["Calendar", "/dashboard/calendar", CalendarDays], ["Missed Calls", "/dashboard/calls", PhoneMissed],
  ["Fill My Calendar", "/dashboard/fill-calendar", RefreshCcw],
  ["Launch Kit", "/dashboard/launch-kit", QrCode],
  ["Team & Permissions", "/dashboard/team", UserRoundCog],
  ["Orders", "/dashboard/orders", ShoppingBag], ["Customers", "/dashboard/customers", Users],
  ["Catalog", "/dashboard/catalog", BookOpen], ["Reviews", "/dashboard/reviews", Star],
  ["Analytics", "/dashboard/analytics", BarChart3],
] as const;
export function DashboardShell({children}: {children: React.ReactNode}) {
  const path = usePathname();
  return <div className="appShell"><aside className="sidebar"><Logo/><div className="businessSwitcher"><span className="businessAvatar">TP</span><div><b>Tollison Painting & Repair</b><span>Mathiston, MS</span></div><span>⌄</span></div><nav>{nav.map(([label,href,Icon])=><Link key={href} className={path===href?"active":""} href={href}><Icon size={19}/>{label}{label==="Fill My Calendar"&&<i>NEW</i>}</Link>)}</nav><div className="sideBottom"><Link href="/subscribe"><CreditCard size={19}/> Plan & billing</Link><Link href="/dashboard/settings"><Settings size={19}/> Settings</Link><Link href="/sites/tollison-painting"><Building2 size={19}/> View website</Link></div></aside><main className="appMain"><header className="appHeader"><div><span className="mobileLogo"><Logo/></span><b>Good afternoon, Michael</b><span>Your LocalLift revenue system is ready</span></div><div className="headerActions"><button className="iconButton" aria-label="Messages"><MessageSquareText/></button><span className="avatar">MT</span></div></header>{children}</main></div>;
}
