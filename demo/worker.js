import { createLuxeNano } from "../web/luxe-nano.js";

const ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/";

const get = async (url) => {
  const response = await fetch(new URL(url, import.meta.url));
  if (!response.ok) throw new Error(`HTTP ${response.status}: ${url}`);
  return response;
};

const download = async (url) => {
  const response = await get(url);
  // With compression, content-length counts other bytes than the ones read here.
  const total = response.headers.get("content-encoding") ? 0 : Number(response.headers.get("content-length"));
  const reader = response.body.getReader();
  const chunks = [];
  let received = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
    received += value.length;
    const percent = total && received <= total ? Math.floor((100 * received) / total) : null;
    postMessage({ type: "progress", percent });
  }
  return new Uint8Array(await new Blob(chunks).arrayBuffer());
};

const load = async () => {
  const ort = await import(`${ORT}ort.wasm.min.mjs`);
  ort.env.wasm.wasmPaths = ORT;
  ort.env.wasm.numThreads = 1;
  const [model, vocab] = await Promise.all([download("../model/luxe-nano.onnx"), get("../model/vocab.json").then((r) => r.json())]);
  const nano = await createLuxeNano({ ort, model, vocab });
  await nano.parse("mai"); // the first run is much slower and would be shown as the sentence's time
  return { nano, intents: vocab.labels.intent };
};

let nano;
let pending;
let busy = false;

// One parse at a time, and only the newest sentence waits.
const run = async () => {
  if (busy) return;
  busy = true;
  while (pending) {
    const { id, text } = pending;
    pending = null;
    try {
      const start = performance.now();
      const result = await nano.parse(text);
      postMessage({ type: "result", id, result, ms: performance.now() - start });
    } catch (error) {
      postMessage({ type: "error", message: error.message });
    }
  }
  busy = false;
};

onmessage = ({ data }) => {
  pending = data;
  run();
};

load().then(
  ({ nano: loaded, intents }) => {
    nano = loaded;
    postMessage({ type: "ready", intents });
  },
  (error) => postMessage({ type: "error", message: error.message }),
);
