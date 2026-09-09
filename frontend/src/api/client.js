const API_BASE = `http://${location.hostname}:8000`;

export async function getGarments() {
  const res = await fetch(`${API_BASE}/garments`);
  if (!res.ok) throw new Error(`GET /garments failed: ${res.status}`);
  return res.json();
}

// Real garment photos, served from backend/tryon/assets/ via the /tryon-assets mount.
export function garmentImageUrl(imagePath) {
  return `${API_BASE}/tryon-assets/${imagePath}`;
}

export async function recommendSizeFromImage(blob, heightCm) {
  const form = new FormData();
  form.append("file", blob, "frame.jpg");
  form.append("height_cm", String(heightCm));
  const res = await fetch(`${API_BASE}/recommend-size-from-image`, { method: "POST", body: form });
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `POST /recommend-size-from-image failed: ${res.status}`);
  return res.json();
}

// Slow (minutes, not seconds) -- see docs/phase-logs/phase7-plan.md. No
// client-side timeout is set; the browser's fetch has none by default.
export async function generateAiTryon(blob, garmentName) {
  const form = new FormData();
  form.append("file", blob, "frame.jpg");
  const url = `${API_BASE}/tryon-ai?garment=${encodeURIComponent(garmentName)}`;
  const res = await fetch(url, { method: "POST", body: form });
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `POST /tryon-ai failed: ${res.status}`);
  return res.json();
}
