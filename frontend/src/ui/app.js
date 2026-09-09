import { garmentImageUrl, generateAiTryon, getGarments, recommendSizeFromImage } from "../api/client.js";
import { startTryOn, captureFrameBlob } from "../ar/viewer.js";

const screens = {
  gallery: document.getElementById("screen-gallery"),
  ar: document.getElementById("screen-ar"),
  result: document.getElementById("screen-result"),
};
const headerEl = document.getElementById("site-header");
const stepEls = document.querySelectorAll(".step");
let selectedGarment = null;

function showScreen(name) {
  for (const [key, el] of Object.entries(screens)) el.hidden = key !== name;
  headerEl.hidden = name === "ar";
  for (const stepEl of stepEls) stepEl.classList.toggle("step--active", stepEl.dataset.step === name);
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

async function selectGarment(garment) {
  selectedGarment = garment;
  showScreen("ar");
  try {
    await startTryOn(garment.name);
  } catch (err) {
    document.getElementById("status").textContent = `webcam error: ${err.message}`;
  }
}

// Core flow first, before any optional feature wiring below -- so a null
// element / thrown error in one feature (e.g. a stale cached index.html
// missing a newer element the script now expects) can't silently prevent
// the gallery itself from ever loading.
showScreen("gallery");
loadGallery();

document.getElementById("continue-to-sizing").addEventListener("click", () => showScreen("result"));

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
