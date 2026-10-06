const API_BASE = `http://${location.hostname}:8000`;

async function _postJson(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = data?.detail;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail ?? `${path} failed: ${res.status}`));
  }
  return data;
}

export function registerUser(name, email, password, confirmPassword) {
  return _postJson("/users/register", { name, email, password, confirm_password: confirmPassword });
}

export function loginUser(email, password) {
  return _postJson("/users/login", { email, password });
}

export async function fetchAdminUsers(token) {
  const res = await fetch(`${API_BASE}/admin/users`, { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `GET /admin/users failed: ${res.status}`);
  return res.json();
}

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

// Saves only the DB-contract subset {chest_cm, waist_cm, hip_cm,
// fabric_type} -- callers must strip any extra measurement fields
// (neck/shoulder/sleeve/torso/inseam/height) before calling this.
export async function saveMeasurement(userId, token, measurement) {
  const res = await fetch(`${API_BASE}/users/${userId}/measurements`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(measurement),
  });
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `POST /users/${userId}/measurements failed: ${res.status}`);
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
