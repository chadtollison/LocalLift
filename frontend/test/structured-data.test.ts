import { describe, expect, it } from "vitest";
import { serviceDemo } from "@/lib/service-demo";
import { buildAgentSummary, buildLocalBusinessJsonLd, openingHours, schemaTypeFor, serializeJsonLd, siteUrlFor } from "@/lib/structured-data";

const url = "https://locallift.example/sites/tollison-painting";

describe("AI-readable structured data", () => {
  it("maps business types to schema.org types", () => {
    expect(schemaTypeFor("painting")).toBe("HousePainter");
    expect(schemaTypeFor("construction")).toBe("GeneralContractor");
    expect(schemaTypeFor("unknown")).toBe("LocalBusiness");
  });

  it("converts readable hours and skips ones it cannot parse", () => {
    expect(openingHours({ "Monday–Friday": "7am–6pm", Saturday: "By appointment", Sunday: "Closed" })).toEqual(["Mo-Fr 07:00-18:00"]);
    expect(openingHours({ Saturday: "8:30am - 12pm" })).toEqual(["Sa 08:30-12:00"]);
  });

  it("describes the business, area, services and booking action", () => {
    const ld = buildLocalBusinessJsonLd(serviceDemo, url);
    expect(ld["@type"]).toBe("HousePainter");
    expect(ld.name).toBe("Tollison Painting & Repair");
    expect(ld.telephone).toBe("662-555-0147");
    expect(ld.address).toMatchObject({ addressLocality: "Mathiston", addressRegion: "MS", postalCode: "39752" });
    expect(ld.areaServed.map((a: any) => a.name)).toContain("Eupora, MS");
    expect(ld.hasOfferCatalog.itemListElement).toHaveLength(4);
    expect(ld.hasOfferCatalog.itemListElement[0].price).toBeUndefined(); // $0 means "free estimate", not a $0 price
    expect(ld.potentialAction.target.urlTemplate).toBe(`${url}#request`);
    expect(ld.aggregateRating).toMatchObject({ ratingValue: "5.0", reviewCount: 1 });
  });

  it("includes real prices when a service has one", () => {
    const data = { ...serviceDemo, services: [{ id: 9, name: "Deck stain", price: "350.00" }] };
    const offer = buildLocalBusinessJsonLd(data, url).hasOfferCatalog.itemListElement[0];
    expect(offer).toMatchObject({ price: "350.00", priceCurrency: "USD" });
  });

  it("cannot be used to break out of the script tag", () => {
    const data = { ...serviceDemo, business: { ...serviceDemo.business, description: "</script><script>alert(1)</script>" } };
    const text = serializeJsonLd(buildLocalBusinessJsonLd(data, url));
    expect(text).not.toContain("</script>");
    expect(JSON.parse(text).description).toBe("</script><script>alert(1)</script>");
  });

  it("uses the custom domain when the business has one", () => {
    expect(siteUrlFor({ custom_domain: "https://tollisonpainting.com/" }, "x")).toBe("https://tollisonpainting.com");
    expect(siteUrlFor({}, "tollison-painting")).toMatch(/\/sites\/tollison-painting$/);
  });

  it("writes a plain-text summary agents can read", () => {
    const text = buildAgentSummary(serviceDemo, url);
    expect(text).toContain("# Tollison Painting & Repair");
    expect(text).toContain("Interior Painting (free estimate)");
    expect(text).toContain(`${url}#request`);
    expect(text).not.toMatch(/\n\n\n/);
  });
});
