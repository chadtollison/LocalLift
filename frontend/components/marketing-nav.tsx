import Link from "next/link";
import { Logo } from "./logo";
export function MarketingNav() {
  return <header className="marketingNav wrap"><Logo/><nav><Link href="/#features">Features</Link><Link href="/storefront">Live demo</Link><Link href="/#pricing">Pricing</Link></nav><div className="navActions"><Link className="button ghost" href="/dashboard">Owner login</Link><Link className="button primary" href="/subscribe">Start free</Link></div></header>;
}
