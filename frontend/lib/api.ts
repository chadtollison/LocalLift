import { demo } from "./demo";
const base = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api";

export async function getBootstrap(): Promise<any> {
  try {
    const response = await fetch(`${base}/bootstrap/`, { cache: "no-store", signal: AbortSignal.timeout(1800) });
    if (!response.ok) throw new Error("API unavailable");
    return await response.json();
  } catch { return demo; }
}

export async function apiPost(path: string, body: unknown) {
  const response = await fetch(`${base}${path}`, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
  if (!response.ok) throw new Error((await response.json()).detail || "Request failed");
  return response.json();
}

export async function apiUpload(path: string, body: FormData) {
  const response = await fetch(`${base}${path}`, {method: "POST", body});
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Upload failed");
  }
  return response.json();
}

export async function apiGet(path: string) {
  const response = await fetch(`${base}${path}`, {cache: "no-store", signal: AbortSignal.timeout(1800)});
  if (!response.ok) throw new Error("Request failed");
  return response.json();
}
