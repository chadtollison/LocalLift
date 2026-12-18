// Structured data that lets search engines and AI agents read a LocalLift site:
// what the business does, where it works, its hours, its prices and how to book.
// Output follows schema.org (https://schema.org/LocalBusiness) as JSON-LD.

import { apiGet } from "./api";
import { serviceDemo } from "./service-demo";

type AnyRecord = Record<string, any>;

/** Loads a public business site, falling back to demo data when the API is unavailable. */
export async function loadServiceSite(slug: string): Promise<any> {
  try { return await apiGet(`/public/businesses/${slug}/`); } catch { return serviceDemo; }
}

const SCHEMA_TYPES: Record<string, string> = {
  restaurant: "Restaurant",
  salon: "BeautySalon",
  construction: "GeneralContractor",
  painting: "HousePainter",
  lawn_care: "HomeAndConstructionBusiness",
  home_services: "HomeAndConstructionBusiness",
  solo_service: "LocalBusiness",
  retail: "Store",
  auto: "AutoRepair",
  fitness: "ExerciseGym",
  professional: "ProfessionalService",
};

/** Public address of a business site: its own domain if set, otherwise the LocalLift-hosted page. */
export function siteUrlFor(business: AnyRecord, slug: string): string {
  const domain = typeof business?.custom_domain === "string" ? business.custom_domain.trim().replace(/^https?:\/\//, "").replace(/\/+$/, "") : "";
  if (domain) return `https://${domain}`;
  const base = (process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000").replace(/\/+$/, "");
  return `${base}/sites/${slug}`;
}

export function schemaTypeFor(businessType?: string): string {
  return (businessType && SCHEMA_TYPES[businessType]) || "LocalBusiness";
}

const DAY_CODES: Record<string, string> = {
  monday: "Mo", mon: "Mo", tuesday: "Tu", tue: "Tu", tues: "Tu", wednesday: "We", wed: "We",
  thursday: "Th", thu: "Th", thur: "Th", thurs: "Th", friday: "Fr", fri: "Fr",
  saturday: "Sa", sat: "Sa", sunday: "Su", sun: "Su",
};

function toDayCodes(label: string): string | null {
  const parts = label.toLowerCase().split(/\s*(?:–|—|-|to|through)\s*/).map((p) => p.trim()).filter(Boolean);
  const codes = parts.map((p) => DAY_CODES[p]);
  if (!codes.length || codes.some((c) => !c) || codes.length > 2) return null;
  return codes.join("-");
}

function to24h(value: string): string | null {
  const match = value.trim().toLowerCase().match(/^(\d{1,2})(?::(\d{2}))?\s*(am|pm)?$/);
  if (!match) return null;
  let hour = Number(match[1]);
  const minute = match[2] ? Number(match[2]) : 0;
  const meridiem = match[3];
  if (hour > 23 || minute > 59) return null;
  if (meridiem === "pm" && hour < 12) hour += 12;
  if (meridiem === "am" && hour === 12) hour = 0;
  return `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}`;
}

/** Converts hours like {"Monday–Friday": "7am–6pm"} to schema.org strings like "Mo-Fr 07:00-18:00".
 *  Entries it cannot read with confidence ("By appointment", "Closed") are left out rather than guessed. */
export function openingHours(hours?: AnyRecord): string[] {
  if (!hours || typeof hours !== "object") return [];
  const result: string[] = [];
  for (const [days, time] of Object.entries(hours)) {
    if (typeof time !== "string") continue;
    const dayCodes = toDayCodes(days);
    const [open, close] = time.split(/\s*(?:–|—|-|to)\s*/);
    const start = open ? to24h(open) : null;
    const end = close ? to24h(close) : null;
    if (dayCodes && start && end) result.push(`${dayCodes} ${start}-${end}`);
  }
  return result;
}

function clean<T extends AnyRecord>(value: T): T {
  for (const key of Object.keys(value)) {
    const item = value[key];
    if (item === undefined || item === null || item === "" || (Array.isArray(item) && item.length === 0)) delete value[key];
  }
  return value;
}

export function buildLocalBusinessJsonLd(data: AnyRecord, siteUrl: string): AnyRecord {
  const b = data.business || {};
  const services: AnyRecord[] = data.services || [];
  const reviews: AnyRecord[] = (data.reviews || []).filter((r: AnyRecord) => Number(r.rating) > 0);
  const areas: string[] = b.service_area_cities?.length ? b.service_area_cities : [b.city].filter(Boolean);

  const offers = services.map((service) => {
    const price = Number(service.price);
    const offer: AnyRecord = clean({
      "@type": "Offer",
      itemOffered: clean({ "@type": "Service", name: service.name, description: service.description, category: service.category }),
    });
    if (price > 0) Object.assign(offer, { price: price.toFixed(2), priceCurrency: "USD" });
    return offer;
  });

  const sameAs = Object.values(b.social_links || {}).filter((url): url is string => typeof url === "string" && /^https?:\/\//.test(url));

  const jsonLd: AnyRecord = clean({
    "@context": "https://schema.org",
    "@type": schemaTypeFor(b.business_type),
    "@id": `${siteUrl}#business`,
    name: b.name,
    description: b.description || b.tagline,
    url: siteUrl,
    telephone: b.phone,
    email: b.email,
    address: clean({
      "@type": "PostalAddress",
      streetAddress: b.street,
      addressLocality: b.city,
      addressRegion: b.state,
      postalCode: b.postal_code,
      addressCountry: "US",
    }),
    areaServed: areas.map((city) => ({ "@type": "City", name: b.state ? `${city}, ${b.state}` : city })),
    openingHours: openingHours(b.hours),
    sameAs,
    hasOfferCatalog: offers.length ? { "@type": "OfferCatalog", name: `${b.name} services`, itemListElement: offers } : undefined,
    potentialAction: {
      "@type": "ReserveAction",
      name: "Request a free quote",
      target: { "@type": "EntryPoint", urlTemplate: `${siteUrl}#request`, actionPlatform: ["https://schema.org/DesktopWebPlatform", "https://schema.org/MobileWebPlatform"] },
    },
  });

  if (reviews.length) {
    const average = reviews.reduce((sum, r) => sum + Number(r.rating), 0) / reviews.length;
    jsonLd.aggregateRating = { "@type": "AggregateRating", ratingValue: average.toFixed(1), reviewCount: reviews.length, bestRating: 5 };
    jsonLd.review = reviews.slice(0, 3).map((r) => clean({
      "@type": "Review",
      author: { "@type": "Person", name: r.customer_name || "Local customer" },
      reviewRating: { "@type": "Rating", ratingValue: Number(r.rating), bestRating: 5 },
      reviewBody: r.comment,
    }));
  }
  return jsonLd;
}

/** Serializes JSON-LD for a <script> tag. Escapes "<" so business-supplied text cannot close the tag. */
export function serializeJsonLd(jsonLd: AnyRecord): string {
  return JSON.stringify(jsonLd).replace(/</g, "\\u003c");
}

/** Plain-text summary for AI agents (served as llms.txt next to each site). */
export function buildAgentSummary(data: AnyRecord, siteUrl: string): string {
  const b = data.business || {};
  const services: AnyRecord[] = data.services || [];
  const areas: string[] = b.service_area_cities?.length ? b.service_area_cities : [b.city].filter(Boolean);
  const hours = Object.entries(b.hours || {}).map(([days, time]) => `- ${days}: ${time}`);
  const lines = [
    `# ${b.name}`,
    "",
    `> ${b.tagline || b.description || "Locally owned service business."}`,
    "",
    b.description || "",
    "",
    "## Contact",
    b.phone ? `- Phone: ${b.phone}` : "",
    b.email ? `- Email: ${b.email}` : "",
    b.full_address ? `- Location: ${b.full_address}` : "",
    `- Website: ${siteUrl}`,
    "",
    "## Service area",
    `- ${areas.join(", ")}${b.state ? `, ${b.state}` : ""}`,
    `- Up to ${b.service_radius_miles || 25} miles from ${b.city || "our base"}`,
    Number(b.travel_fee) > 0 ? `- No travel charge within ${b.free_travel_miles} miles; $${Number(b.travel_fee).toFixed(0)} travel fee beyond that` : "",
    "",
    "## Services",
    ...services.map((s) => `- ${s.name}${Number(s.price) > 0 ? ` (from $${Number(s.price).toFixed(2)})` : " (free estimate)"}${s.description ? `: ${s.description}` : ""}`),
    "",
    hours.length ? "## Hours" : "",
    ...hours,
    "",
    "## How to book",
    `- Request a free quote or appointment: ${siteUrl}#request`,
    b.phone ? `- Or call or text ${b.phone}` : "",
  ];
  return lines.filter((line, i, all) => line !== "" || (all[i - 1] ?? "") !== "").join("\n").trim() + "\n";
}
