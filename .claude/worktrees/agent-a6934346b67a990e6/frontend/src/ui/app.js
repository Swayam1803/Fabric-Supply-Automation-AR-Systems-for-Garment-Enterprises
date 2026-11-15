import {
  fetchAdminUsers,
  garmentImageUrl,
  generateAiTryon,
  getGarments,
  loginUser,
  recommendSizeFromImage,
  registerUser,
  saveMeasurement,
} from "../api/client.js";
import { captureFrameBlob, startTryOn, stopTryOn } from "../ar/viewer.js";
import { clearSession, getSession, isAdmin, isLoggedIn, saveSession } from "./auth.js";
import { startMeasurementCapture, stopMeasurementCapture } from "./measurementCapture.js";
import { navigate, route, setNotFound, startRouter } from "./router.js";

const screens = {
  login: document.getElementById("screen-login"),
  register: document.getElementById("screen-register"),
  admin: document.getElementById("screen-admin"),
  gallery: document.getElementById("screen-gallery"),
  ar: document.getElementById("screen-ar"),
  result: document.getElementById("screen-result"),
  measure: document.getElementById("screen-measure"),
};
// Screens where the live webcam/try-on stream stays running -- the result
// screen deliberately reuses the AR screen's feed (see viewer.js's
// captureFrameBlob). Any other screen tears it down.
const AR_FLOW_SCREENS = new Set(["ar", "result"]);

const headerEl = document.getElementById("site-header");
const stepEls = document.querySelectorAll(".step");
const logoutBtn = document.getElementById("logout-btn");
let selectedGarment = null;

function showScreen(name) {
  if (!AR_FLOW_SCREENS.has(name)) stopTryOn();
  if (name !== "measure") stopMeasurementCapture();
  for (const [key, el] of Object.entries(screens)) el.hidden = key !== name;
  headerEl.hidden = name === "ar" || name === "login" || name === "register";
  for (const stepEl of stepEls) stepEl.classList.toggle("step--active", stepEl.dataset.step === name);
  logoutBtn.hidden = !isLoggedIn();
}

function requireAuth(handler) {
  return (path) => {
    if (!isLoggedIn()) {
      navigate("/login", { replace: true });
      return;
    }
    handler(path);
  };
}

function requireAdmin(handler) {
  return requireAuth((path) => {
    if (!isAdmin()) {
      navigate("/home", { replace: true });
      return;
    }
    handler(path);
  });
}

function renderSkeletonGrid(gridEl, count) {
  gridEl.innerHTML = "";
  for (let i = 0; i < count; i++) {
    const card = document.createElement("div");
    card.className = "skeleton-card";
    card.innerHTML = `<div class="skeleton-thumb"></div><div class="skeleton-line"></div><div class="skeleton-line"></div>`;
    gridEl.appendChild(card);
  }
}

async function loadGallery() {
  const gridEl = document.getElementById("garment-grid");
  renderSkeletonGrid(gridEl, 3);
  try {
    const garments = await getGarments();
    gridEl.innerHTML = "";
    for (const garment of garments) {
      const card = document.createElement("button");
      card.className = "garment-card";
      const thumb = document.createElement("div");
      thumb.className = "garment-thumb";
      const img = document.createElement("img");
      img.src = garmentImageUrl(garment.image_path);
      img.alt = garment.name;
      thumb.appendChild(img);
      const info = document.createElement("div");
      info.className = "garment-info";
      const name = document.createElement("span");
      name.className = "garment-name";
      name.textContent = garment.name;
      const cta = document.createElement("span");
      cta.className = "garment-cta";
      cta.textContent = "Try it on →";
      info.append(name, cta);
      card.append(thumb, info);
      card.addEventListener("click", () => selectGarment(garment));
      gridEl.appendChild(card);
    }
  } catch (err) {
    gridEl.innerHTML = "";
    gridEl.textContent = `failed to load garments: ${err.message}`;
  }
}

function selectGarment(garment) {
  selectedGarment = garment;
  navigate("/tryon");
}

async function loadAdminUsers() {
  const statsEl = document.getElementById("admin-stats");
  const bodyEl = document.getElementById("admin-users-body");
  const errorEl = document.getElementById("admin-error");
  errorEl.textContent = "";
  bodyEl.innerHTML = "";
  try {
    const users = await fetchAdminUsers(getSession().token);
    statsEl.textContent = `Total users: ${users.length}`;
    for (const user of users) {
      const row = document.createElement("tr");
      for (const value of [user.name, user.email, user.role, new Date(user.created_at).toLocaleDateString()]) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
      }
      bodyEl.appendChild(row);
    }
  } catch (err) {
    errorEl.textContent = `failed to load users: ${err.message}`;
  }
}

// ---- Routes ----

route("/", () => navigate(isLoggedIn() ? "/home" : "/login", { replace: true }));

route("/login", () => {
  if (isLoggedIn()) {
    navigate(isAdmin() ? "/admin" : "/home", { replace: true });
    return;
  }
  showScreen("login");
});

route("/register", () => {
  if (isLoggedIn()) {
    navigate(isAdmin() ? "/admin" : "/home", { replace: true });
    return;
  }
  showScreen("register");
});

route("/home", requireAuth(() => {
  showScreen("gallery");
  loadGallery();
}));

route("/tryon", requireAuth(() => {
  if (!selectedGarment) {
    navigate("/home", { replace: true });
    return;
  }
  showScreen("ar");
  startTryOn(selectedGarment.name).catch((err) => {
    document.getElementById("status").textContent = `webcam error: ${err.message}`;
  });
}));

route("/result", requireAuth(() => showScreen("result")));

route("/measure", requireAuth(() => {
  showScreen("measure");
  resetMeasureScreen();
}));

route("/admin", requireAdmin(() => {
  showScreen("admin");
  loadAdminUsers();
}));

setNotFound(() => navigate(isLoggedIn() ? "/home" : "/login", { replace: true }));

// Intercepts clicks on any in-app <a href="..." data-link> so navigation
// goes through the router (a real history entry) instead of a full page
// reload.
document.addEventListener("click", (event) => {
  const link = event.target.closest("a[data-link]");
  if (!link) return;
  event.preventDefault();
  navigate(link.getAttribute("href"));
});

startRouter();

// ---- Auth forms ----

document.getElementById("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const email = document.getElementById("login-email").value;
  const password = document.getElementById("login-password").value;
  const errorEl = document.getElementById("login-error");
  errorEl.textContent = "";
  try {
    const result = await loginUser(email, password);
    saveSession(result);
    navigate(result.role === "admin" ? "/admin" : "/home", { replace: true });
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

document.getElementById("register-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const name = document.getElementById("register-name").value;
  const email = document.getElementById("register-email").value;
  const password = document.getElementById("register-password").value;
  const confirmPassword = document.getElementById("register-confirm").value;
  const errorEl = document.getElementById("register-error");
  errorEl.textContent = "";
  if (password !== confirmPassword) {
    errorEl.textContent = "Passwords do not match.";
    return;
  }
  try {
    await registerUser(name, email, password, confirmPassword);
    navigate("/login", { replace: true });
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

logoutBtn.addEventListener("click", () => {
  clearSession();
  navigate("/login", { replace: true });
});

// ---- AR / try-on / sizing (unchanged flow, now entered via the router) ----

document.getElementById("continue-to-sizing").addEventListener("click", () => navigate("/result"));

const aiOverlay = document.getElementById("ai-result-overlay");
const aiCountdown = document.getElementById("ai-countdown");
const aiCountdownNumber = document.getElementById("ai-countdown-number");
const aiLoading = document.getElementById("ai-result-loading");
const aiImg = document.getElementById("ai-result-img");
const aiError = document.getElementById("ai-result-error");

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const COUNTDOWN_SECONDS = 5;

document.getElementById("try-ai-btn").addEventListener("click", async () => {
  if (!selectedGarment) return;
  aiOverlay.hidden = false;
  aiLoading.hidden = true;
  aiImg.hidden = true;
  aiError.hidden = true;

  aiCountdown.hidden = false;
  for (let n = COUNTDOWN_SECONDS; n >= 1; n--) {
    aiCountdownNumber.textContent = n;
    await sleep(1000);
  }
  aiCountdown.hidden = true;
  aiLoading.hidden = false;

  try {
    const blob = await captureFrameBlob();
    const result = await generateAiTryon(blob, selectedGarment.name);
    aiImg.src = `data:image/jpeg;base64,${result.composited_frame}`;
    aiImg.hidden = false;
  } catch (err) {
    aiError.textContent = `AI try-on failed: ${err.message}`;
    aiError.hidden = false;
  } finally {
    aiLoading.hidden = true;
  }
});

document.getElementById("ai-result-close").addEventListener("click", () => {
  aiOverlay.hidden = true;
});

// ---- Dual-view measurement capture ----

let lastMeasurementResult = null;

function resetMeasureScreen() {
  document.getElementById("measure-setup").hidden = false;
  document.getElementById("measure-capture").hidden = true;
  document.getElementById("measure-result").hidden = true;
  document.getElementById("measure-error").textContent = "";
  document.getElementById("measure-save-status").textContent = "";
  document.getElementById("measure-height-form").reset();
  lastMeasurementResult = null;
}

document.getElementById("measure-height-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const heightCm = Number(document.getElementById("measure-height-input").value);
  document.getElementById("measure-error").textContent = "";
  document.getElementById("measure-setup").hidden = true;
  document.getElementById("measure-capture").hidden = false;
  try {
    const result = await startMeasurementCapture(heightCm);
    lastMeasurementResult = result;
    document.getElementById("measure-capture").hidden = true;
    document.getElementById("measure-result").hidden = false;
    document.getElementById("measure-result-output").textContent =
      `Chest ${result.chest_cm}cm · Waist ${result.waist_cm}cm · Hip ${result.hip_cm}cm · ` +
      `Neck ${result.neck_cm}cm · Shoulder ${result.shoulder_cm}cm · Sleeve ${result.sleeve_cm}cm · ` +
      `Torso ${result.torso_cm}cm · Inseam ${result.inseam_cm}cm`;
  } catch (err) {
    document.getElementById("measure-capture").hidden = true;
    document.getElementById("measure-setup").hidden = false;
    document.getElementById("measure-error").textContent = `failed: ${err.message}`;
  }
});

document.getElementById("measure-save-btn").addEventListener("click", async () => {
  if (!lastMeasurementResult) return;
  const statusEl = document.getElementById("measure-save-status");
  statusEl.textContent = "";
  const fabricType = document.getElementById("measure-fabric-type").value || null;
  const session = getSession();
  try {
    // Only the DB-contract subset is ever sent -- the extra fields shown
    // above (neck/shoulder/sleeve/torso/inseam/height) are for the user's
    // reference only and never reach save_measurement.
    await saveMeasurement(session.user_id, session.token, {
      chest_cm: lastMeasurementResult.chest_cm,
      waist_cm: lastMeasurementResult.waist_cm,
      hip_cm: lastMeasurementResult.hip_cm,
      fabric_type: fabricType,
    });
    statusEl.textContent = "Saved.";
  } catch (err) {
    statusEl.textContent = `failed to save: ${err.message}`;
  }
});

document.getElementById("size-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const heightCm = Number(document.getElementById("height-input").value);
  const spinnerEl = document.getElementById("size-spinner");
  const resultEl = document.getElementById("size-output");
  resultEl.textContent = "";
  spinnerEl.hidden = false;
  try {
    const blob = await captureFrameBlob();
    const result = await recommendSizeFromImage(blob, heightCm);
    const m = result.estimated_measurements_cm;
    resultEl.textContent =
      `Size: ${result.size} (confidence ${(result.confidence * 100).toFixed(0)}%, ${result.method})\n` +
      `Estimated: chest ${m.chest_cm.toFixed(1)}cm, waist ${m.waist_cm.toFixed(1)}cm, hip ${m.hip_cm.toFixed(1)}cm`;
  } catch (err) {
    resultEl.textContent = `failed: ${err.message}`;
  } finally {
    spinnerEl.hidden = true;
  }
});
