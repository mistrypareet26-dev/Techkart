export async function api(path, { token, json, form, method } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (json) headers["Content-Type"] = "application/json";
  const body = json ? JSON.stringify(json) : form ? new URLSearchParams(form) : undefined;

  const res = await fetch(path, { method: method || (body ? "POST" : "GET"), headers, body });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = data?.detail;
    const message = Array.isArray(detail)
      ? detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(", ")
      : detail || "Cannot reach the server. Is the API running?";
    throw Object.assign(new Error(message), { status: res.status });
  }
  return data;
}

// Works whether the backend fields end in _rupees or still end in _cents.
export const price = (p) => p.price_rupees ?? p.price_cents;
export const total = (o) => o.total_rupees ?? o.total_cents;
export const rupees = (n) => `₹${Number(n).toLocaleString("en-IN")}`;
