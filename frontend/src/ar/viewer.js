// 2D real-photo overlay (Phase 3a technique) -- the backend warps a real
// garment photo onto the wearer's torso via OpenCV and sends back the
// finished frame; this file just displays it. No 3D/Three.js needed: the
// earlier glTF-box approach (Phase 3b) couldn't look like real clothing
// without tailored/rigged 3D assets, which is out of scope here -- see
// docs/phase-logs/phase7-plan.md Addendum 2.
const SEND_INTERVAL_MS = 200;

const statusEl = document.getElementById("status");
const video = document.getElementById("webcam");
const canvas = document.getElementById("viewer");
const ctx = canvas.getContext("2d");

let activeStream = null;
let activeSocket = null;
let sendIntervalId = null;

function setStatus(text) {
  statusEl.textContent = text;
}

function drawComposited(base64Jpeg) {
  const img = new Image();
  img.onload = () => {
    canvas.width = img.width;
    canvas.height = img.height;
    ctx.drawImage(img, 0, 0);
  };
  img.src = `data:image/jpeg;base64,${base64Jpeg}`;
}

async function startWebcam() {
  const stream = await navigator.mediaDevices.getUserMedia({ video: true });
  activeStream = stream;
  video.srcObject = stream;
  await video.play();
}

function connectSocket(garmentName) {
  const ws = new WebSocket(`ws://${location.hostname}:8000/ws/tryon?garment=${encodeURIComponent(garmentName)}`);
  activeSocket = ws;
  const captureCanvas = document.createElement("canvas");
  let ready = false;

  ws.addEventListener("open", () => {
    ready = true;
    setStatus("connected — waiting for pose…");
  });
  ws.addEventListener("close", () => {
    ready = false;
    setStatus("disconnected");
  });
  ws.addEventListener("error", () => setStatus("websocket error"));
  ws.addEventListener("message", (event) => {
    const { tracking, composited_frame } = JSON.parse(event.data);
    setStatus(tracking ? "tracking" : "connected — no person detected");
    if (composited_frame) drawComposited(composited_frame);
  });

  sendIntervalId = setInterval(() => {
    if (!ready || video.readyState < video.HAVE_CURRENT_DATA) return;
    captureCanvas.width = video.videoWidth;
    captureCanvas.height = video.videoHeight;
    captureCanvas.getContext("2d").drawImage(video, 0, 0);
    const dataUrl = captureCanvas.toDataURL("image/jpeg", 0.6);
    ws.send(dataUrl.split(",")[1]);
  }, SEND_INTERVAL_MS);
}

// Closes the previous WebSocket + send-interval + webcam stream, if any.
// Without this, re-entering the AR screen for a second garment (e.g. after
// pressing Back and picking a different one) leaked a duplicate connection
// -- startTryOn() used to just open a new one on top of the old.
export function stopTryOn() {
  if (sendIntervalId !== null) {
    clearInterval(sendIntervalId);
    sendIntervalId = null;
  }
  if (activeSocket !== null) {
    activeSocket.close();
    activeSocket = null;
  }
  if (activeStream !== null) {
    for (const track of activeStream.getTracks()) track.stop();
    activeStream = null;
  }
  video.srcObject = null;
  setStatus("");
}

// Called from app.js once the user reaches the AR screen, with the
// garment_catalog `name` they picked in the gallery.
export async function startTryOn(garmentName) {
  stopTryOn();
  await startWebcam();
  connectSocket(garmentName);
}

// Lets the size-result screen grab a frame from the RAW webcam feed (not the
// composited canvas, which has a garment drawn over the person) so pose
// measurement isn't run against an altered image. Deliberately does NOT stop
// the stream -- the result screen reuses the same live feed the AR screen
// started, per the existing flow.
export function captureFrameBlob() {
  return new Promise((resolve) => {
    const canvasEl = document.createElement("canvas");
    canvasEl.width = video.videoWidth;
    canvasEl.height = video.videoHeight;
    canvasEl.getContext("2d").drawImage(video, 0, 0);
    canvasEl.toBlob(resolve, "image/jpeg", 0.85);
  });
}
