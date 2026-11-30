// Every function resolves to { ok, status, data } and never throws on HTTP errors,
// so components can branch on status (404 / 400 / 409) without try/catch noise.

async function request(url, options) {
  try {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
  } catch {
    return { ok: false, status: 0, data: { error: "Could not reach the server." } };
  }
}

export function lookupSample(sampleId) {
  return request(`/api/sample/${encodeURIComponent(sampleId.trim())}`);
}

export function submitSample(payload) {
  return request("/api/sample/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function fetchSamples({ sampleType, search }) {
  const params = new URLSearchParams();
  if (sampleType) params.set("sample_type", sampleType);
  if (search) params.set("search", search);
  return request(`/api/samples?${params.toString()}`);
}

export function fetchPanels() {
  return request("/api/panels");
}