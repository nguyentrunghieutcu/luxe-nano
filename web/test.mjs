// node web/test.mjs MODEL_DIR ORT_ENTRY: scores the browser code on the same test sets as the trainer.
import fs from "node:fs";
import { pathToFileURL } from "node:url";
import { createLuxeNano } from "./luxe-nano.js";

const [dir, entry] = process.argv.slice(2);
const ort = await import(entry ? pathToFileURL(entry).href : "onnxruntime-web");
ort.env.wasm.numThreads = 1;
ort.env.logLevel = "error";
let t = performance.now();
const nano = await createLuxeNano({ ort, model: new Uint8Array(fs.readFileSync(`${dir}/luxe-nano.onnx`)), vocab: JSON.parse(fs.readFileSync(`${dir}/vocab.json`)) });
console.log("load ms", Math.round(performance.now() - t));
for (const name of ["commands", "blind", "notes", "people", "test"]) {
  const rows = fs.readFileSync(new URL(`../eval/${name}.tsv`, import.meta.url), "utf8").split("\n").filter((l) => l.trim() && !l.startsWith("#"));
  let ok = 0, sure = 0, sureOk = 0;
  t = performance.now();
  for (const row of rows) {
    const [intent, flags, marked] = row.split("\t");
    const f = Object.fromEntries(flags.split(" ").filter(Boolean).map((x) => [x.split("=")[0], x.split("=")[1] ?? true]));
    const want = [...marked.matchAll(/\[([A-Z]):([^\]]+)\]/g)].map((m) => `${m[1]}:${m[2]}`.normalize("NFC")).sort().join("|");
    const got = await nano.parse(marked.replace(/\[[A-Z]:([^\]]+)\]/g, "$1"));
    const spans = got.spans.map((s) => `${s.label}:${s.text}`).sort().join("|");
    const right = got.intent === intent && spans === want && got.priority === (f.p ?? "none") && got.repeat === (f.r ?? "none") && got.status === (f.s ?? "none") && got.remind === !!f.m && got.theme === (f.t ?? "none");
    ok += right;
    if (got.sure) { sure++; sureOk += right; }
  }
  console.log(name, ((100 * ok) / rows.length).toFixed(1), "%", ((performance.now() - t) / rows.length).toFixed(1), "ms each,", `sure of ${Math.round((100 * sure) / rows.length)}%, right on ${((100 * sureOk) / sure).toFixed(1)}% of those`);
}
