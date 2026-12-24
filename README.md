# Luxe Nano

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nguyentrunghieutcu/luxe-nano/blob/main/train/luxe_nano_colab.ipynb)

**A 17 MB model that turns short Vietnamese and English commands into structured actions, inside the browser.**

**[Try it in your browser](https://nguyentrunghieutcu.github.io/luxe-nano/)** or read this in [Tiếng Việt](README.vi.md).

```text
"5 rưỡi chiều mai đón con, nhắc trước nửa tiếng"
(pick up the kid at 5:30 tomorrow afternoon, remind me half an hour before)

intent   create_task
title    "đón con"
when     "5 rưỡi chiều mai"
remind   "trước nửa tiếng"
```

- **On the device.** No API key, no server, no GPU. About 4 ms per command on one CPU thread.
- **Copies, never writes.** It points at the words the user typed, so it cannot make up a title or a date.
- **Real typing.** Vietnamese with or without accents, English, and shorthand such as "9h" or "45p".
- **Built for extensions.** Plain ES module plus ONNX Runtime Web, compatible with Manifest V3.

It powers commands in the Luxe new tab extension.

## Is it the right model for you?

| Good for | Not for |
|---|---|
| Quick-add boxes, command bars and assistants for tasks, reminders, notes and timers | Chat, answering questions, writing or summarising |
| Private or offline use | Languages other than Vietnamese and English |
| Commands of one or two sentences | Long text (input is cut at 96 tokens; check `truncated`) |

## Quick start

```bash
npm install github:nguyentrunghieutcu/luxe-nano onnxruntime-web
```

```js
import * as ort from "onnxruntime-web";
import { createLuxeNano } from "luxe-nano";

// Copy both files from node_modules/luxe-nano/model/ to a place your page can fetch.
const model = new Uint8Array(await (await fetch("luxe-nano.onnx")).arrayBuffer());
const vocab = await (await fetch("vocab.json")).json();

const nano = await createLuxeNano({ ort, model, vocab });
const result = await nano.parse("mai 9h nhắc mình gọi khách");
```

```json
{
  "intent": "create_task",
  "confidence": 0.96,
  "remind": true,
  "repeat": "none",
  "priority": "none",
  "status": "none",
  "spans": [
    { "label": "W", "start": 0, "end": 6, "text": "mai 9h" },
    { "label": "T", "start": 17, "end": 26, "text": "gọi khách" }
  ],
  "truncated": false
}
```

Dates stay as the user wrote them: turning "mai 9h" into a timestamp is up to your code. Call `nano.release()` to free the memory.

### In a Chrome extension

1. Allow WebAssembly in `manifest.json`:

   ```json
   "content_security_policy": { "extension_pages": "script-src 'self' 'wasm-unsafe-eval'; object-src 'self'" }
   ```

2. Ship the ONNX Runtime files with the extension, since Manifest V3 forbids remote code, and point to them:

   ```js
   ort.env.wasm.wasmPaths = new URL("./ort/", import.meta.url).href;
   ort.env.wasm.numThreads = 1;
   ```

3. Run it in a module worker so the page stays smooth.

## Output

| Intent | Spans it can fill | Also sets |
|---|---|---|
| `create_task` | `T` title, `W` when, `B` how long before to remind | `priority`, `repeat`, `remind` |
| `set_reminder` | `K` existing task, `W` when | |
| `update_task` | `K` existing task, `W` when | `priority`, `status` |
| `complete_task` | `K` existing task | |
| `start_focus` | `D` duration, `K` task | |
| `break_down` | `K` task, `S` one per step | |
| `add_note`, `add_mantra`, `add_quote` | `C` content | |
| `none` | | |

One command can hold several tasks: "mai đi khám răng, chiều thứ 6 nộp thuế" gives two `T` and two `W` spans, in order.

`priority` is `none`, `low`, `medium` or `high`. `repeat` is `none`, `daily`, `weekly` or `monthly`. `status` is `none`, `todo`, `in_progress` or `done`.

## Evaluation

A command counts as correct only when the intent, every flag and every span are all exactly right.

| Test set | Commands | Exact match |
|---|---|---|
| `eval/commands.tsv`, used while developing | 139 | 95.0% |
| `eval/blind.tsv`, not used to write the training templates | 78 | **88.5%** |
| `eval/notes.tsv`, single lines from notes: a task or not | 32 | 90.6% |

`blind` is the fairest guide to new input. All three sets are small and were written by the project itself, so expect different numbers on your users' text. The scores come from the released int8 model running through `web/luxe-nano.js`.

| | |
|---|---|
| Model | 16.7 MB, int8 ONNX, 4 layers, hidden size 384 |
| Vocabulary | 0.4 MB, about 24,000 pieces |
| Speed | about 4 ms per command, 160 ms to load (Apple M4 Pro, Node, one thread) |

Run it yourself:

```bash
git clone https://github.com/nguyentrunghieutcu/luxe-nano
cd luxe-nano && npm install && npm test
```

## Limitations

- **`confidence` does not catch every mistake.** Wrong answers can score as high as right ones. Show the user what will happen and let them confirm before anything changes.
- **Small talk can look like a task.** "cảm ơn nha" (thanks) is read as a new task. Filter greetings and thanks before calling the model.
- **Span edges can be off by a word**, mostly around numbers and dates inside a title, such as "phòng họp tầng 5" (meeting room, floor 5).
- **The training text is synthetic.** Slang, regional wording and typos are only partly covered.

## How it was made

1. **Base:** Microsoft's [Multilingual-MiniLM-L12-H384](https://huggingface.co/microsoft/Multilingual-MiniLM-L12-H384), with its 250,000-piece vocabulary cut to the pieces Vietnamese and English commands need.
2. **Data:** sentences generated from templates in `data/generate.py`. Labels are known by construction. No user data is involved.
3. **Teacher:** a 12-layer model trained on that data.
4. **Student:** a 4-layer model that learns from the labels and the teacher, then is exported to int8 ONNX.

### Train your own

Open the [Colab notebook](https://colab.research.google.com/github/nguyentrunghieutcu/luxe-nano/blob/main/train/luxe_nano_colab.ipynb) and choose Run all. It takes about an hour on a free T4 GPU. Or run it locally with Python 3.12:

```bash
pip install -r requirements.txt
python train/prepare_base.py                                   # download the base model
python data/generate.py build/train.jsonl 600000 1             # sentences, seed
python train/vocab.py build/train.jsonl data/words.txt
python train/train.py build/train.jsonl 6000 12 128 build/teacher.pt
python train/train.py build/train.jsonl 12000 4 128 build/nano-4.pt build/teacher.pt
python train/export.py build/nano-4.pt model
```

The released files had a second, shorter round on newly generated sentences, so a single fresh run will not score exactly the same.

To add an intent or a new way of saying things, edit the templates in `data/generate.py` and the labels in `train/common.py`, add test lines to `eval/`, and train again.

## Repository

| Path | What is in it |
|---|---|
| `model/` | The released model and its vocabulary |
| `web/luxe-nano.js` | Tokenizer and decoder for the browser, no dependencies |
| `eval/` | Test sets, with labels written inline such as `[T:gọi khách]` |
| `data/` | Sentence generator and word list |
| `train/` | Training, export and the Colab notebook |
| `demo/` | The page for trying the model in a browser |

Found a command it gets wrong? Open an issue with the sentence and what you expected. Leave out anything private.

## License

[MIT](LICENSE), for the code and the model weights. The weights are derived from Multilingual-MiniLM-L12-H384, © Microsoft Corporation, also MIT. See [NOTICE](NOTICE).
