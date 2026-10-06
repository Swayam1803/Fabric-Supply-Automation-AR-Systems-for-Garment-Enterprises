// Minimal pushState/popstate client router.
//
// Root cause of the browser-Back-leaves-the-site bug: app.js used to toggle
// screens by setting `.hidden` directly, and nothing anywhere ever called
// history.pushState -- so the whole app only ever occupied one browser
// history entry from the moment the page loaded. navigate() below pushes a
// real entry on every navigation, and the popstate listener replays the
// matching route on Back/Forward, so the browser's history genuinely
// reflects the app's navigation state instead of leaving it.

const routes = new Map();
let notFoundHandler = () => {};

export function route(path, handler) {
  routes.set(path, handler);
}

export function setNotFound(handler) {
  notFoundHandler = handler;
}

function dispatch(path) {
  const handler = routes.get(path) ?? notFoundHandler;
  handler(path);
}

export function navigate(path, { replace = false } = {}) {
  if (location.pathname === path && !replace) return;
  if (replace) history.replaceState(null, "", path);
  else history.pushState(null, "", path);
  dispatch(path);
}

window.addEventListener("popstate", () => dispatch(location.pathname));

export function startRouter() {
  dispatch(location.pathname);
}
