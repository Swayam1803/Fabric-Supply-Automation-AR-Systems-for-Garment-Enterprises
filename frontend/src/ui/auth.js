// localStorage-backed auth session. These checks are a convenience layer
// only -- the real enforcement is the backend's require_user/require_admin
// (backend/api/users.py), which re-reads role from MongoDB on every call and
// can't be bypassed by editing localStorage.

const KEY = "auth";

export function saveSession({ user_id, token, name, role }) {
  localStorage.setItem(KEY, JSON.stringify({ user_id, token, name, role }));
}

export function getSession() {
  try {
    return JSON.parse(localStorage.getItem(KEY));
  } catch {
    return null;
  }
}

export function clearSession() {
  localStorage.removeItem(KEY);
}

export function isLoggedIn() {
  return getSession() !== null;
}

export function isAdmin() {
  return getSession()?.role === "admin";
}
