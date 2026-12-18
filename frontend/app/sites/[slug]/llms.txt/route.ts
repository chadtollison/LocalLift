import { buildAgentSummary, loadServiceSite, siteUrlFor } from "@/lib/structured-data";

// Plain-text business summary for AI agents and assistants, served at /sites/{slug}/llms.txt.
export async function GET(_request: Request, { params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const data = await loadServiceSite(slug);
  return new Response(buildAgentSummary(data, siteUrlFor(data.business, slug)), {
    headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "public, max-age=300" },
  });
}
