// Dual-view (front+side) body-measurement capture over WS /ws/measure --
// same getUserMedia + WebSocket-frame-sending structure as viewer.js's
// AR try-on stream, just pointed at a different socket and reporting
// capture-guidance text (+ voice) instead of drawing a composited frame.
const SEND_INTERVAL_MS = 200;

const video = document.getElementById("measure-webcam");
const guidanceEl = document.getElementById("measure-guidance");
const progressEl = document.getElementById("measure-progress");

let activeStream = null;
let activeSocket = null;
let sendIntervalId = null;
let lastSpokenMessage = "";

function speak(message) {
  if (!message || message === lastSpokenMessage) return;
  lastSpokenMessage = message;
  if ("speechSynthesis" in window) {
    window.speechSynthesis.speak(new SpeechSynthesisUtterance(message));
  }
}

function setGuidance(view, state, message, acceptedCount) {
  guidanceEl.textContent = message ?? "";
  progressEl.textContent = view ? `${view} view -- ${state} (${acceptedCount ?? 0} frames)` : "";
  speak(message);
}

async function startWebcam() {
  const stream = await navigator.mediaDevices.getUserMedia({ video: true });
  activeStream = stream;
  video.srcObject = stream;
  await video.play();
}

// Closes the previous WebSocket + send-interval + webcam stream, if any --
// same reasoning as viewer.js's stopTryOn().
export function stopMeasurementCapture() {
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
  guidanceEl.textContent = "";
  progressEl.textContent = "";
  // speechSynthesis.speak() is fire-and-forget -- without this, navigating
  // away mid-guidance (e.g. back to home) left the last utterance playing
  // to the end regardless of the screen/stream/socket all being torn down.
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
}

// Resolves with the final measurement result (the response containing
// chest_cm, once both views are done) -- rejects if the socket errors,
// the server reports a hard error, or a view times out.
export async function startMeasurementCapture(heightCm) {
  stopMeasurementCapture();
  lastSpokenMessage = "";
  await startWebcam();

  return new Promise((resolve, reject) => {
    const ws = new WebSocket(`ws://${location.hostname}:8000/ws/measure?height_cm=${encodeURIComponent(heightCm)}`);
    activeSocket = ws;
    const captureCanvas = document.createElement("canvas");
    let ready = false;

    ws.addEventListener("open", () => {
      ready = true;
      setGuidance(null, "connected", "Connected -- stand so your whole body is visible.");
    });
    ws.addEventListener("error", () => reject(new Error("WebSocket error")));
    ws.addEventListener("message", (event) => {
      const data = JSON.parse(event.data);

      if (data.state === "error" || data.state === "timeout") {
        stopMeasurementCapture();
        reject(new Error(data.message ?? "measurement capture failed"));
        return;
      }
      if ("chest_cm" in data) {
        // The final result, not a capture-status message.
        stopMeasurementCapture();
        resolve(data);
        return;
      }
      if (data.state === "retake") {
        // Not the final result -- validation failed or too few frames
        // survived, and the server has already reset the named view so
        // capture restarts automatically. Said/shown distinctly so it's
        // never mistaken for a real result (it was being silently
        // treated as ordinary guidance text before this fix).
        setGuidance(data.view, data.state, `Please retake: ${data.message}`, 0);
        return;
      }
      setGuidance(data.view, data.state, data.message, data.accepted_count);
    });

    sendIntervalId = setInterval(() => {
      if (!ready || video.readyState < video.HAVE_CURRENT_DATA) return;
      captureCanvas.width = video.videoWidth;
      captureCanvas.height = video.videoHeight;
      captureCanvas.getContext("2d").drawImage(video, 0, 0);
      const dataUrl = captureCanvas.toDataURL("image/jpeg", 0.6);
      ws.send(dataUrl.split(",")[1]);
    }, SEND_INTERVAL_MS);
  });
}
