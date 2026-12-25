import { markGlyph, tileGlyph } from "./glyphs.js";

const TEXT = {
  vi: {
    title: "Luxe Nano: gõ một câu lệnh, xem model hiểu gì",
    heading: "Gõ một câu lệnh, xem model hiểu gì",
    field: "Câu lệnh",
    hint: "Gõ một câu lệnh, model tô màu những chữ nó hiểu.",
    film: "Luxe Nano cũng đang chạy trong new tab của Luxe.",
    store: "Cài Luxe từ Chrome Web Store",
    play: "Phát video",
    pause: "Dừng video",
    mute: "Tắt tiếng",
    unmute: "Bật tiếng",
    keyBefore: "Bấm",
    tabAfter: "để thử câu này,",
    keyAfter: "để xem câu mẫu.",
    examplesMenu: "Câu mẫu",
    footer: "Luxe Nano, 18 MB, chạy trên máy bạn",
    loading: "Đang tải model",
    failed: "Không tải hoặc chạy được model. Kiểm tra mạng rồi thử lại.",
    retry: "Thử lại",
    truncated: "Câu quá dài, phần cuối chưa được đọc.",
    notCommandNote: "Model này chỉ hiểu lệnh, không trò chuyện hay trả lời câu hỏi.",
    time: (ms) => `${ms} ms trên máy bạn`,
    report: "Báo câu hiểu sai",
    reportNote: "Câu này sẽ hiện công khai trên GitHub khi bạn gửi.",
    issueTitle: "Hiểu sai",
    issueBody: (text, intent) => `Câu: ${text}\nModel hiểu: ${intent}\nMong đợi: `,
    smallTalk: "Câu xã giao",
    unsure: "Model không chắc câu này.",
    theme: { dark: "Giao diện tối", light: "Giao diện sáng" },
    labels: { T: "Tên việc", W: "Khi nào", K: "Việc đã có", C: "Nội dung", S: "Bước", B: "Nhắc trước", D: "Thời lượng", Q: "Cần tìm / mở", P: "Nơi" },
    remind: "Có nhắc",
    repeat: { daily: "Lặp lại hằng ngày", weekly: "Lặp lại hằng tuần", monthly: "Lặp lại hằng tháng" },
    priority: { low: "Ưu tiên thấp", medium: "Ưu tiên vừa", high: "Ưu tiên cao" },
    status: { todo: "Trạng thái: cần làm", in_progress: "Trạng thái: đang làm", done: "Trạng thái: đã xong" },
  },
  en: {
    title: "Luxe Nano: type a command and see what the model understands",
    heading: "Type a command and see what the model understands",
    field: "Command",
    hint: "Type a command and the model marks the words it understands.",
    film: "Luxe Nano also runs inside the Luxe new tab.",
    store: "Get Luxe from the Chrome Web Store",
    play: "Play video",
    pause: "Pause video",
    mute: "Mute",
    unmute: "Unmute",
    keyBefore: "Press",
    tabAfter: "to try this one,",
    keyAfter: "to see examples.",
    examplesMenu: "Examples",
    footer: "Luxe Nano, 18 MB, runs on your device",
    loading: "Loading the model",
    failed: "The model could not be loaded or run. Check your connection and try again.",
    retry: "Try again",
    truncated: "The sentence is too long, so its end was not read.",
    notCommandNote: "This model only understands commands. It does not chat or answer questions.",
    time: (ms) => `${ms} ms on your device`,
    report: "Report a wrong reading",
    reportNote: "This sentence will be public on GitHub once you submit it.",
    issueTitle: "Wrong reading",
    issueBody: (text, intent) => `Sentence: ${text}\nModel read it as: ${intent}\nExpected: `,
    smallTalk: "Small talk",
    unsure: "The model is not sure about this one.",
    theme: { dark: "Dark", light: "Light" },
    labels: { T: "Title", W: "When", K: "Existing task", C: "Content", S: "Step", B: "Remind before", D: "Duration", Q: "Target", P: "Place" },
    remind: "Reminder on",
    repeat: { daily: "Repeats daily", weekly: "Repeats weekly", monthly: "Repeats monthly" },
    priority: { low: "Low priority", medium: "Medium priority", high: "High priority" },
    status: { todo: "Status: to do", in_progress: "Status: in progress", done: "Status: done" },
  },
};

const COMMANDS = [
  { intent: "create_task", vi: "Tạo việc", en: "New task", example: { vi: "5 rưỡi chiều mai đón con, nhắc trước nửa tiếng", en: "call the bank tomorrow 2pm, remind me 30 minutes before" } },
  { intent: "set_reminder", vi: "Đặt nhắc", en: "Reminder", example: { vi: "nhắc việc báo cáo thuế lúc 3h chiều mai", en: "remind me about the tax report at 3pm tomorrow" } },
  { intent: "update_task", vi: "Sửa việc", en: "Edit task", example: { vi: "doi hop team sang thu 5", en: "move the team meeting to Thursday" } },
  { intent: "complete_task", vi: "Xong việc", en: "Mark done", example: { vi: "xong mua sữa rồi nha", en: "I finished buying milk" } },
  { intent: "delete_task", vi: "Xoá việc", en: "Delete task", example: { vi: "bỏ việc mua sữa giúp mình", en: "remove buy milk from my list" } },
  { intent: "list_tasks", vi: "Xem việc", en: "List tasks", example: { vi: "chiều nay mình có việc gì", en: "what do I have this afternoon" } },
  { intent: "break_down", vi: "Chia bước", en: "Add steps", example: { vi: "tách việc họp team thành đặt phòng, gửi lịch, soạn nội dung", en: "split team meeting into book a room, send invites, write the agenda" } },
  { intent: "start_focus", vi: "Tập trung", en: "Focus", example: { vi: "cho mình nửa tiếng tập trung làm báo cáo thuế", en: "focus on the tax report for 30 minutes" } },
  { intent: "pause_focus", vi: "Tạm dừng", en: "Pause", example: { vi: "dừng đồng hồ một lát", en: "pause the focus session" } },
  { intent: "resume_focus", vi: "Tiếp tục", en: "Resume", example: { vi: "chạy tiếp phiên tập trung đi", en: "resume my focus session" } },
  { intent: "stop_focus", vi: "Kết thúc", en: "End focus", example: { vi: "kết thúc phiên tập trung", en: "end the focus session" } },
  { intent: "set_timer", vi: "Hẹn giờ", en: "Timer", example: { vi: "hẹn giờ 10 phút luộc trứng", en: "10 minute timer to boil eggs" } },
  { intent: "add_note", vi: "Ghi chú", en: "Note", example: { vi: "note lại giúp mình khách thích màu xanh, size 42", en: "note that the client likes blue, size 42" } },
  { intent: "find_note", vi: "Tìm ghi chú", en: "Find note", example: { vi: "tìm ghi chú về hợp đồng Minh Long", en: "find my note about the Acme contract" } },
  { intent: "add_mantra", vi: "Mantra", en: "Mantra", example: { vi: "thêm mantra Chậm mà chắc", en: "add the mantra One thing at a time" } },
  { intent: "add_quote", vi: "Trích dẫn", en: "Quote", example: { vi: "lưu quote Có công mài sắt có ngày nên kim", en: "save the quote Well begun is half done" } },
  { intent: "open_site", vi: "Mở trang", en: "Open site", example: { vi: "mở youtube giúp mình", en: "open youtube for me" } },
  { intent: "search_web", vi: "Tìm web", en: "Web search", example: { vi: "tra google cách nấu phở bò", en: "google how to make pasta" } },
  { intent: "play_music", vi: "Bật nhạc", en: "Play music", example: { vi: "bật nhạc lofi nhẹ nhàng", en: "play some lofi music" } },
  { intent: "stop_music", vi: "Tắt nhạc", en: "Stop music", example: { vi: "tắt nhạc đi", en: "stop the music" } },
  { intent: "get_weather", vi: "Thời tiết", en: "Weather", example: { vi: "cuối tuần Đà Lạt có mưa không", en: "will it rain in Da Lat this weekend" } },
  { intent: "change_background", vi: "Hình nền", en: "Background", example: { vi: "đổi hình nền sang biển", en: "change the background to the beach" } },
  { intent: "set_theme", vi: "Sáng tối", en: "Theme", example: { vi: "bật chế độ tối", en: "turn on dark mode" } },
  { intent: "small_talk", vi: "Xã giao", en: "Small talk", example: { vi: "cảm ơn nha", en: "thank you" } },
  { intent: "none", vi: "Không phải lệnh", en: "Not a command", example: { vi: "tại sao trời xanh", en: "why is the sky blue" } },
];

const $ = (id) => document.getElementById(id);
const input = $("input");
const mirror = $("mirror");
const menu = $("menu");
const grid = $("grid");
const key = $("key");
const element = (tag, text, className = "") => {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
};

const savedLang = () => {
  try {
    return localStorage.getItem("luxe-nano-lang");
  } catch {
    return null;
  }
};
let lang = savedLang() || (navigator.language.startsWith("vi") ? "vi" : "en");
let t = TEXT[lang];

let worker;
let ready = false;
let failure = "";
let percent = null;
let id = 0;
let last = null; // { text, result, ms } of the newest answer
let marked = new Set();
let debounce;
let announceTimer;
let example = 0; // the one shown as the placeholder
// What the model can do; replaced by the loaded vocabulary's list.
let known = ["none", "create_task", "set_reminder", "update_task", "complete_task", "start_focus", "break_down", "add_note", "add_mantra", "add_quote"];
const available = () => COMMANDS.filter((command) => known.includes(command.intent));
const rotation = () => available().map((command) => command.example[lang]);

// Offsets from the model are into the NFC form of the text.
const sentence = () => input.value.normalize("NFC");

const drawMarks = (fresh = new Set()) => {
  const text = sentence();
  const seen = {};
  const nodes = [];
  let at = 0;
  for (const span of last?.result.spans ?? []) {
    seen[span.label] = (seen[span.label] ?? 0) + 1;
    // While the next answer is on its way, keep only the marks that still sit on their words.
    if (text.slice(span.start, span.end) !== span.text) continue;
    const mark = element("mark", "", span.label);
    if (fresh.has(span.label + seen[span.label])) mark.classList.add("new");
    const anchor = element("span", "", "anchor");
    anchor.append(markGlyph(span.label));
    mark.append(anchor, span.text);
    nodes.push(text.slice(at, span.start), mark);
    at = span.end;
  }
  // The zero width space gives an empty field the height of one line.
  mirror.replaceChildren(...nodes, `${text.slice(at)}\u200b`);
};

const hasText = () => input.value.trim() !== "";
const nameOf = (intent) => (intent === "small_talk" ? t.smallTalk : (COMMANDS.find((c) => c.intent === intent)?.[lang] ?? intent));

// Hint, progress, failure and the answer share the space under the field.
const drawStatus = () => {
  const loading = percent === null ? t.loading : `${t.loading}, ${percent}%`;
  const message = failure ? `${t.failed} (${failure})` : !ready ? loading : last?.result.truncated ? t.truncated : "";
  if ($("status").textContent !== message) $("status").textContent = message;
  $("retry").hidden = !failure;
  $("hint").hidden = Boolean(hasText() || failure || !ready);
  $("keyline").hidden = Boolean(hasText() || failure);
  $("line").hidden = Boolean(!last || failure);
  $("legend").hidden = Boolean(!last || failure);
  $("note").hidden = Boolean(!last || failure);
};

// Several tasks in one command read better as title and time pairs.
const ordered = (spans) => {
  const titles = spans.filter((s) => s.label === "T");
  const whens = spans.filter((s) => s.label === "W");
  if (titles.length < 2 || titles.length !== whens.length) return spans;
  return [...titles.flatMap((title, i) => [title, whens[i]]), ...spans.filter((s) => s.label !== "T" && s.label !== "W")];
};

const drawResult = () => {
  const query = new URLSearchParams({ title: t.issueTitle });
  if (last) {
    query.set("title", `${t.issueTitle}: ${last.text.slice(0, 60)}`);
    query.set("body", t.issueBody(last.text, last.result.intent));
  }
  $("report").href = `https://github.com/nguyentrunghieutcu/luxe-nano/issues/new?${query}`;
  $("feedback").hidden = !last;
  if (!last) {
    clearTimeout(announceTimer);
    $("announce").textContent = "";
    return;
  }

  const { result, ms } = last;
  const flags = [result.remind && t.remind, t.repeat[result.repeat], t.priority[result.priority], t.status[result.status], t.theme[result.theme]].filter(Boolean);
  $("intent").textContent = nameOf(result.intent);
  $("flags").textContent = flags.map((flag) => `, ${flag.toLocaleLowerCase(lang)}`).join("");
  $("time").textContent = t.time(ms.toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }));
  $("note").textContent = [result.intent === "none" && t.notCommandNote, result.sure === false && t.unsure].filter(Boolean).join(" ");
  // Each label is named once here; the sentence itself only carries its shape.
  $("legend").replaceChildren(
    ...[...new Set(result.spans.map((s) => s.label))].map((label) => {
      const entry = element("span", "", label);
      entry.append(markGlyph(label), t.labels[label]);
      return entry;
    }),
  );

  clearTimeout(announceTimer);
  announceTimer = setTimeout(() => {
    const spans = ordered(result.spans).map((s) => `${t.labels[s.label]}: ${s.text}`);
    $("announce").textContent = [nameOf(result.intent), $("note").textContent, ...spans, ...flags].filter(Boolean).join(". ");
  }, 500);
};

const send = () => {
  const text = sentence();
  id++;
  if (!text.trim()) {
    last = null;
    marked = new Set();
    drawMarks();
    drawResult();
    drawStatus();
  } else if (ready) {
    worker.postMessage({ id, text });
  }
};

const startWorker = () => {
  worker?.terminate();
  ready = false;
  failure = "";
  percent = null;
  drawStatus();
  worker = new Worker(new URL("./worker.js", import.meta.url), { type: "module" });
  worker.onerror = (event) => {
    failure = event.message || "worker.js";
    ready = false;
    drawStatus();
  };
  worker.onmessage = ({ data }) => {
    if (data.type === "progress") percent = data.percent;
    if (data.type === "error") {
      failure = data.message;
      ready = false;
    }
    if (data.type === "ready") {
      startFilm(); // only now, so it does not slow the model down
      ready = true;
      known = data.intents;
      buildMenu();
      send();
    }
    if (data.type === "result") {
      if (data.id !== id) return;
      // id is unchanged since send(), so the field still holds the parsed sentence.
      last = { text: sentence(), result: data.result, ms: data.ms };
      const count = {};
      const keys = new Set(data.result.spans.map((s) => s.label + (count[s.label] = (count[s.label] ?? 0) + 1)));
      const fresh = new Set([...keys].filter((key) => !marked.has(key)));
      marked = keys;
      drawMarks(fresh);
      drawResult();
    }
    drawStatus();
  };
};

const changed = (delay) => {
  id++; // an answer still in flight is for an older sentence
  drawMarks();
  clearTimeout(debounce);
  if (hasText()) debounce = setTimeout(send, delay);
  else send(); // the hint returns at once
  drawStatus();
};

const film = $("film");
const drawFilm = () => {
  $("play").classList.toggle("paused", film.paused);
  $("play").setAttribute("aria-label", film.paused ? t.play : t.pause);
  $("sound").classList.toggle("muted", film.muted);
  $("sound").setAttribute("aria-label", film.muted ? t.unmute : t.mute);
};
// One cut per language; a change of language starts the other one from the top.
const loadFilm = () => {
  film.src = `promo-${lang}.mp4`;
};
const startFilm = () => {
  if (film.src) return;
  loadFilm();
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) film.play().catch(() => {}); // refused: the button stays
};
film.addEventListener("play", drawFilm);
film.addEventListener("pause", drawFilm);
film.addEventListener("volumechange", drawFilm);
$("play").addEventListener("click", () => {
  if (!film.src) loadFilm();
  if (film.paused) film.play();
  else film.pause();
});
// Browsers only autoplay without sound, so the visitor turns it on; the film then starts over with its music.
$("sound").addEventListener("click", () => {
  if (!film.src) loadFilm();
  film.muted = !film.muted;
  if (film.muted) return;
  film.currentTime = 0;
  film.play().catch(() => {});
});

const setLang = (next) => {
  // An example in the field follows the language; the visitor's own words stay.
  const shown = COMMANDS.find((command) => command.example[lang] === input.value);
  lang = next;
  t = TEXT[lang];
  document.documentElement.lang = lang;
  document.title = t.title;
  input.setAttribute("aria-label", t.field);
  grid.setAttribute("aria-label", t.examplesMenu);
  key.setAttribute("aria-label", `${t.examplesMenu} (/)`);
  buildMenu();
  for (const node of document.querySelectorAll("[data-t]")) node.textContent = t[node.dataset.t];
  for (const button of document.querySelectorAll("[data-lang]")) button.setAttribute("aria-pressed", button.dataset.lang === lang);
  drawMarks();
  drawResult();
  drawStatus();
  film.poster = `promo-${lang}.jpg`;
  if (film.src && !film.src.endsWith(`promo-${lang}.mp4`)) {
    const playing = !film.paused;
    loadFilm();
    if (playing) film.play().catch(() => {});
  }
  drawFilm();
  showExample(example);
  if (shown && input.value !== shown.example[lang]) {
    input.value = shown.example[lang];
    changed(0);
  }
};

for (const button of document.querySelectorAll("[data-lang]")) {
  button.addEventListener("click", () => {
    setLang(button.dataset.lang);
    try {
      localStorage.setItem("luxe-nano-lang", lang);
    } catch {
      // Storage is blocked: the choice lasts for this visit only.
    }
  });
}

const openMenu = () => {
  menu.hidden = false;
  key.setAttribute("aria-expanded", "true");
  grid.scrollTop = 0;
  grid.firstChild.focus({ preventScroll: true });
};
const closeMenu = (refocus = true) => {
  menu.hidden = true;
  key.setAttribute("aria-expanded", "false");
  showExample(example); // drop the preview
  if (refocus) input.focus();
};

function buildMenu() {
  const focused = [...grid.children].indexOf(document.activeElement);
  grid.replaceChildren(
    ...available().map((command) => {
      const item = element("button", "");
      item.type = "button";
      item.tabIndex = -1;
      item.setAttribute("role", "menuitem");
      item.setAttribute("aria-description", command.example[lang]);
      item.append(tileGlyph(command.intent), element("span", command[lang]));
      const preview = () => (input.placeholder = command.example[lang]);
      item.addEventListener("pointerenter", preview);
      item.addEventListener("focus", preview);
      item.addEventListener("click", () => {
        input.value = command.example[lang];
        closeMenu();
        changed(0);
      });
      return item;
    }),
  );
  if (focused >= 0) grid.children[focused].focus();
}

grid.addEventListener("keydown", (event) => {
  const items = [...grid.children];
  const at = items.indexOf(document.activeElement);
  const columns = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
  const count = items.length;
  const column = at % columns;
  // Up and down stay in their column; a short last row takes the last tile.
  const below = at + columns < count ? at + columns : Math.floor(at / columns) < Math.floor((count - 1) / columns) ? count - 1 : column;
  const above = at >= columns ? at - columns : column + columns * Math.floor((count - 1 - column) / columns);
  const to = { ArrowRight: (at + 1) % count, ArrowLeft: (at - 1 + count) % count, ArrowDown: below, ArrowUp: above, Home: 0, End: count - 1 }[event.key];
  if (to !== undefined) {
    event.preventDefault();
    items[to].focus();
  } else if (event.key === "Escape") {
    event.preventDefault();
    closeMenu();
  } else if (event.key === "Tab") {
    closeMenu(); // Tab then moves on from the field
  }
});
key.addEventListener("click", () => (menu.hidden ? openMenu() : closeMenu()));
document.addEventListener("pointerdown", (event) => {
  if (!menu.hidden && !menu.contains(event.target) && !key.contains(event.target)) closeMenu(false);
});
document.addEventListener("keydown", (event) => {
  if (event.key !== "/" || event.ctrlKey || event.metaKey || event.altKey || input.value || !menu.hidden) return;
  event.preventDefault();
  openMenu();
});

input.addEventListener("input", (event) => {
  // Touch keyboards often give no usable keydown, so a lone "/" is also caught here.
  if (event.data === "/" && input.value === "/") {
    input.value = "";
    openMenu();
  }
  // Pasted line breaks; assigning only then leaves the caret and the IME alone otherwise.
  if (/[\r\n]/.test(input.value)) input.value = input.value.replace(/[\r\n]+/g, " ");
  changed(60);
});
/** Types the example that is showing as the placeholder. */
function fillShown() {
  input.value = rotation()[example];
  input.focus();
  input.setSelectionRange(input.value.length, input.value.length);
  changed(0);
}
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.isComposing) event.preventDefault();
  // Only while the field is empty; with text in it, Tab moves on as usual.
  if (event.key === "Tab" && !input.value && !event.shiftKey && !event.ctrlKey && !event.metaKey && !event.altKey) {
    event.preventDefault();
    fillShown();
  }
});
$("tab").addEventListener("click", fillShown);

const showExample = (index) => {
  example = index % rotation().length;
  input.placeholder = rotation()[example];
};
const still = matchMedia("(prefers-reduced-motion: reduce)");
setInterval(() => {
  if (!input.value && menu.hidden && !still.matches) showExample(example + 1);
}, 4000);

$("retry").addEventListener("click", startWorker);
setLang(lang);
startWorker();
if (matchMedia("(hover: hover)").matches) input.focus();
