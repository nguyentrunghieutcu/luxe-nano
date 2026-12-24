# Luxe Nano

A small command model for Chrome extensions. It reads short requests in Vietnamese (with or without accents) and English, on the user's device, with no API key and no network call.

```
"5 rưỡi chiều mai đón con, nhắc trước nửa tiếng"
→ intent: create_task, remind: true
  new task "đón con", when "5 rưỡi chiều mai", remind before "trước nửa tiếng"
```

It never writes text. It picks one of ten intents and points at the user's own words, so it cannot invent a task name or a date. Turning "5 rưỡi chiều mai" into a date is left to your code.

It is not a chat model: it cannot answer questions, write or summarise.

## Size and accuracy

| | |
|---|---|
| Model | 16.7 MB (int8 ONNX, 4 layers) plus a 0.4 MB vocabulary |
| Speed | about 4 ms per command, 160 ms to load (one CPU thread, Apple M4 Pro, Node) |
| `eval/commands.tsv` (139) | 95.0% |
| `eval/blind.tsv` (78) | 88.5% |
| `eval/notes.tsv` (32) | 90.6% |

An answer counts only when the intent, the flags and every span are all exactly right. `commands` was looked at while writing the training templates; `blind` and `notes` are small hand-written sets, so read the numbers as a rough guide.

## Use it

```js
import * as ort from "onnxruntime-web";
import { createLuxeNano } from "luxe-nano";

const model = new Uint8Array(await (await fetch("luxe-nano.onnx")).arrayBuffer());
const vocab = await (await fetch("vocab.json")).json();
const nano = await createLuxeNano({ ort, model, vocab });
await nano.parse("mai 9h nhắc mình gọi khách");
// { intent, confidence, remind, repeat, priority, status, spans: [{ label, text, start, end }], truncated }
```

Run it in a worker. A Manifest V3 extension needs `'wasm-unsafe-eval'` in its script policy and must ship the ONNX Runtime files itself.

| Intent | Spans |
|---|---|
| `create_task` | `T` title, `W` when, `B` how long before to remind |
| `set_reminder`, `update_task`, `complete_task` | `K` existing task, `W` when |
| `start_focus` | `D` duration, `K` task |
| `break_down` | `K` task, `S` one step each |
| `add_note`, `add_mantra`, `add_quote` | `C` content |
| `none` | not a command |

## Train it

`train/luxe_nano_colab.ipynb` holds everything and runs on a free Colab GPU. Locally:

```bash
pip install -r requirements.txt
python train/prepare_base.py
python data/generate.py build/train.jsonl 600000 1
python train/vocab.py build/train.jsonl data/words.txt
python train/train.py build/train.jsonl 6000 12 128 build/teacher.pt
python train/train.py build/train.jsonl 12000 4 128 build/nano-4.pt build/teacher.pt
python train/export.py build/nano-4.pt model
node web/test.mjs model path/to/ort.node.min.mjs
```

The files in `model/` had one more round on newly generated data (the optional start model of `train.py`), so a fresh run will score slightly differently.

The training sentences are generated from templates in `data/generate.py`; no user data is involved. The model starts from Microsoft's [Multilingual-MiniLM-L12-H384](https://huggingface.co/microsoft/Multilingual-MiniLM-L12-H384), cut to 4 layers and about 24,000 word pieces, and learns from a 12-layer teacher.

MIT licensed. See `LICENSE`.
