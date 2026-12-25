<img src="demo/logo.svg" width="96" alt="">

# Luxe Nano

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nguyentrunghieutcu/luxe-nano/blob/main/train/luxe_nano_colab.ipynb)

**An 18 MB model that turns short Vietnamese and English commands into structured actions, inside the browser.**

**[Try it in your browser](https://nguyentrunghieutcu.github.io/luxe-nano/)**, get the model on [Hugging Face](https://huggingface.co/hieuhoccode/luxe-nano), or read this in [Tiếng Việt](README.vi.md).

```text
"5 rưỡi chiều mai đón con, nhắc trước nửa tiếng"
(pick up the kid at 5:30 tomorrow afternoon, remind me half an hour before)

intent   create_task
title    "đón con"
when     "5 rưỡi chiều mai"
remind   "trước nửa tiếng"
```

- **On the device.** No API key, no server, no GPU. About 5 ms per command on one CPU thread.
- **Copies, never writes.** It points at the words the user typed, so it cannot make up a title or a date.
- **23 commands.** Tasks, reminders, notes, focus sessions, timers, music, weather, backgrounds, sites and web search.
- **Real typing.** Vietnamese with or without accents, English, regional wording, and shorthand such as "9h" or "45p".
- **Built for extensions.** Plain ES module plus ONNX Runtime Web, compatible with Manifest V3.

It powers commands in the Luxe new tab extension.

## Is it the right model for you?

| Good for | Not for |
|---|---|
| Quick-add boxes, command bars and assistants for productivity apps | Chat, answering questions, writing or summarising |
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
  "confidence": 0.97,
  "sure": true,
  "remind": true,
  "repeat": "none",
  "priority": "none",
  "status": "none",
  "theme": "none",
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

| Intent | Spans it can fill | Example |
|---|---|---|
| `create_task` | `T` title, `W` when, `B` how long before to remind | mai 9h nhắc mình gọi khách |
| `set_reminder` | `K` existing task, `W` | nhắc việc báo cáo thuế lúc 3h chiều mai |
| `update_task` | `K`, `W` | doi hop team sang thu 5 |
| `complete_task` | `K` | xong mua sữa rồi nha |
| `delete_task` | `K`, `W` | bỏ việc mua sữa giúp mình |
| `list_tasks` | `W`, `K` | chiều nay mình có việc gì |
| `break_down` | `K`, `S` one per step | tách việc họp team thành đặt phòng, gửi lịch |
| `start_focus` | `D` duration, `K` | cho mình nửa tiếng tập trung làm báo cáo |
| `pause_focus`, `resume_focus`, `stop_focus` | | dừng đồng hồ một lát |
| `set_timer` | `D`, `T` | hẹn giờ 10 phút luộc trứng |
| `add_note`, `add_mantra`, `add_quote` | `C` content | note lại khách thích màu xanh |
| `find_note` | `Q` topic | tìm ghi chú về hợp đồng Minh Long |
| `open_site` | `Q` site | mở youtube giúp mình |
| `search_web` | `Q` query | tra google cách nấu phở bò |
| `play_music` | `Q` genre, artist or song | bật nhạc lofi |
| `stop_music` | | tắt nhạc đi |
| `get_weather` | `W`, `P` place | cuối tuần Đà Lạt có mưa không |
| `change_background` | `Q` what it shows | đổi hình nền sang biển |
| `set_theme` | | bật chế độ tối |
| `small_talk` | | cảm ơn nha |
| `none` | | tại sao trời xanh |

`create_task` also sets `priority`, `repeat` and `remind`; `update_task` sets `priority` and `status`; `set_theme` sets `theme`.

One command can hold several tasks: "mai đi khám răng, chiều thứ 6 nộp thuế" gives two `T` and two `W` spans, in order.

`priority` is `none`, `low`, `medium` or `high`. `repeat` is `none`, `daily`, `weekly` or `monthly`. `status` is `none`, `todo`, `in_progress` or `done`. `theme` is `none`, `dark` or `light`.

`confidence` is that of the least certain decision, the intent or any one word. `sure` is true when it passes the threshold in `vocab.json`.

## Evaluation

A command counts as correct only when the intent, every flag and every span are all exactly right.

| Test set | Sentences | Exact match |
|---|---|---|
| `eval/test.tsv`, the exam: written without seeing the training data, its mistakes never looked at | 159 | **83.0%** |
| `eval/people.tsv`, the other half of the same set, used while developing | 183 | 90.7% |
| `eval/commands.tsv`, used while developing | 139 | 96.4% |
| `eval/blind.tsv`, used late in development | 78 | 85.9% |
| `eval/notes.tsv`, single lines from notes: a task or not | 32 | 93.8% |

On the exam the intent alone is right 95.6% of the time; most other misses are a span one word too long or short. When `sure` is true (83% of the exam) the whole answer is right 89% of the time.

On 1,681 Vietnamese sentences from the test part of Amazon's MASSIVE, translated by people and mapped to six of these intents, the intent is right 93.5% of the time. Another part of MASSIVE was used for training.

`test.tsv` is the fairest guide to new input. It was written by a language model asked to imitate many kinds of people, so expect different numbers on your users' text. All scores except the two intent figures come from the released int8 model running through `web/luxe-nano.js`.

| | |
|---|---|
| Model | 17.6 MB, int8 ONNX, 4 layers, hidden size 384 |
| Vocabulary | 0.4 MB, about 26,000 pieces |
| Speed | about 5 ms per command, 0.2 to 0.4 s to load (Apple M4 Pro, Node, one thread) |

Run it yourself:

```bash
git clone https://github.com/nguyentrunghieutcu/luxe-nano
cd luxe-nano && npm install && npm test
```

## Limitations

- **`sure` is not a guarantee.** About one in ten confident answers still has something wrong. Show what will happen, and ask before deleting or changing data.
- **Span edges can be off by a word**, mostly around filler words and dates inside a title, such as "kiểm toán cuối năm" (year-end audit).
- **Most of the training text is synthetic.** Slang, regional wording and typos are only partly covered.

## How it was made

1. **Base:** Microsoft's [Multilingual-MiniLM-L12-H384](https://huggingface.co/microsoft/Multilingual-MiniLM-L12-H384), with its 250,000-piece vocabulary cut to the pieces Vietnamese and English commands need.
2. **Data:** three sources, mixed by `data/generate.py`. No user data is involved.
   - Templates, with labels known by construction.
   - About 1,900 seed sentences in `data/seeds/`, drafted with a language model in many voices, used as they are and as patterns.
   - About 15,600 sentences from [MASSIVE 1.1](https://github.com/alexa/massive) (Amazon, CC BY 4.0), mostly to learn what is *not* a command.
3. **Teacher:** a 12-layer model trained on that data.
4. **Student:** a 4-layer model that learns from the labels and the teacher, then is exported to int8 ONNX.

### Train your own

Open the [Colab notebook](https://colab.research.google.com/github/nguyentrunghieutcu/luxe-nano/blob/main/train/luxe_nano_colab.ipynb) and choose Run all. Allow about an hour and a half on a free T4 GPU. Or run it locally with Python 3.12:

```bash
pip install -r requirements.txt
python train/prepare_base.py                                   # download the base model
python data/massive.py path/to/massive/1.1/data                # optional: real sentences
python data/generate.py build/train.jsonl 700000 21            # sentences, seed
python train/vocab.py build/train.jsonl data/words.txt
python train/train.py build/train.jsonl 9000 12 128 build/teacher.pt
python train/train.py build/train.jsonl 18000 4 128 build/nano-4.pt build/teacher.pt
python train/export.py build/nano-4.pt model
```

That is how the released files were made. It takes about 45 minutes on an Apple M4 Pro.

To add an intent or a new way of saying things, edit the templates in `data/generate.py` and the labels in `train/common.py`, add test lines to `eval/`, and train again.

## Repository

| Path | What is in it |
|---|---|
| `model/` | The released model and its vocabulary |
| `web/luxe-nano.js` | Tokenizer and decoder for the browser, no dependencies |
| `eval/` | Test sets, with labels written inline such as `[T:gọi khách]` |
| `data/` | Sentence generator, seed sentences and word list |
| `train/` | Training, export and the Colab notebook |
| `demo/` | The page for trying the model in a browser |

Found a command it gets wrong? Open an issue with the sentence and what you expected. Leave out anything private.

## License

[MIT](LICENSE), for the code and the model weights. The weights are derived from Multilingual-MiniLM-L12-H384, © Microsoft Corporation, also MIT. Training used part of MASSIVE, © Amazon.com, Inc., CC BY 4.0. See [NOTICE](NOTICE).
