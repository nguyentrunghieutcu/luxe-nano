const TEXT = {
  vi: {
    title: "Luxe Nano: gõ một câu lệnh, xem model hiểu gì",
    heading: "Gõ một câu lệnh, xem model hiểu gì",
    field: "Câu lệnh",
    hint: "Gõ một câu lệnh, model tô màu những chữ nó hiểu.",
    keyBefore: "Bấm",
    tabAfter: "để thử câu này,",
    keyAfter: "để xem câu mẫu.",
    examplesMenu: "Câu mẫu",
    footer: "Luxe Nano, 17 MB, chạy trên máy bạn",
    loading: "Đang tải model",
    failed: "Không tải hoặc chạy được model. Kiểm tra mạng rồi thử lại.",
    retry: "Thử lại",
    truncated: "Câu quá dài, phần cuối chưa được đọc.",
    notCommand: "Không phải lệnh",
    notCommandNote: "Model này chỉ hiểu lệnh, không trò chuyện hay trả lời câu hỏi.",
    time: (ms) => `${ms} ms trên máy bạn`,
    report: "Báo câu hiểu sai",
    reportNote: "Câu này sẽ hiện công khai trên GitHub khi bạn gửi.",
    issueTitle: "Hiểu sai",
    issueBody: (text, intent) => `Câu: ${text}\nModel hiểu: ${intent}\nMong đợi: `,
    labels: { T: "Tên việc", W: "Khi nào", K: "Việc đã có", C: "Nội dung", S: "Bước", B: "Nhắc trước", D: "Thời lượng" },
    intents: {
      create_task: "Tạo việc mới",
      set_reminder: "Đặt nhắc",
      update_task: "Sửa việc",
      complete_task: "Đánh dấu xong",
      start_focus: "Bật tập trung",
      break_down: "Thêm các bước",
      add_note: "Ghi chú",
      add_mantra: "Lưu mantra",
      add_quote: "Lưu trích dẫn",
    },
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
    keyBefore: "Press",
    tabAfter: "to try this one,",
    keyAfter: "to see examples.",
    examplesMenu: "Examples",
    footer: "Luxe Nano, 17 MB, runs on your device",
    loading: "Loading the model",
    failed: "The model could not be loaded or run. Check your connection and try again.",
    retry: "Try again",
    truncated: "The sentence is too long, so its end was not read.",
    notCommand: "Not a command",
    notCommandNote: "This model only understands commands. It does not chat or answer questions.",
    time: (ms) => `${ms} ms on your device`,
    report: "Report a wrong reading",
    reportNote: "This sentence will be public on GitHub once you submit it.",
    issueTitle: "Wrong reading",
    issueBody: (text, intent) => `Sentence: ${text}\nModel read it as: ${intent}\nExpected: `,
    labels: { T: "Title", W: "When", K: "Existing task", C: "Content", S: "Step", B: "Remind before", D: "Duration" },
    intents: {
      create_task: "Create a task",
      set_reminder: "Set a reminder",
      update_task: "Update a task",
      complete_task: "Mark done",
      start_focus: "Start a focus session",
      break_down: "Add steps",
      add_note: "Take a note",
      add_mantra: "Save a mantra",
      add_quote: "Save a quote",
    },
    remind: "Reminder on",
    repeat: { daily: "Repeats daily", weekly: "Repeats weekly", monthly: "Repeats monthly" },
    priority: { low: "Low priority", medium: "Medium priority", high: "High priority" },
    status: { todo: "Status: to do", in_progress: "Status: in progress", done: "Status: done" },
  },
};

const EXAMPLES = [
  ["create_task", "5 rưỡi chiều mai đón con, nhắc trước nửa tiếng"],
  ["create_task", "mai đi khám răng, chiều thứ 6 nộp thuế"],
  ["set_reminder", "nhắc việc báo cáo thuế lúc 3h chiều mai"],
  ["update_task", "doi hop team sang thu 5"],
  ["complete_task", "xong mua sữa rồi nha"],
  ["start_focus", "cho mình nửa tiếng tập trung làm báo cáo thuế"],
  ["break_down", "tách việc họp team thành đặt phòng, gửi lịch, soạn nội dung"],
  ["add_note", "note lại giúp mình khách thích màu xanh, size 42"],
  ["add_mantra", "thêm mantra Chậm mà chắc"],
  ["add_quote", "lưu quote Có công mài sắt có ngày nên kim"],
  ["create_task", "call the bank tomorrow 2pm, remind me 30 minutes before"],
  ["none", "tại sao trời xanh"],
];

const $ = (id) => document.getElementById(id);
const input = $("input");
const mirror = $("mirror");
const menu = $("menu");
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
    anchor.append(element("span", t.labels[span.label], "tag"));
    mark.append(anchor, span.text);
    nodes.push(text.slice(at, span.start), mark);
    at = span.end;
  }
  // The zero width space gives an empty field the height of one line.
  mirror.replaceChildren(...nodes, `${text.slice(at)}\u200b`);
  placeTags();
};

// Moves a label sideways when it would cover the one before it or leave the field.
const placeTags = () => {
  const edge = mirror.getBoundingClientRect().right - 4;
  const tags = [...mirror.querySelectorAll(".tag")];
  for (const tag of tags) tag.style.translate = "";
  let before = null;
  for (const tag of tags) {
    const box = tag.getBoundingClientRect();
    const sameLine = before && Math.abs(before.top - box.top) < 4;
    let shift = sameLine ? Math.max(0, before.right + 2 - box.left) : 0;
    if (box.right + shift > edge) shift = edge - box.right;
    if (shift) tag.style.translate = `${shift}px`;
    before = { top: box.top, right: box.right + shift };
  }
};

const hasText = () => input.value.trim() !== "";
const nameOf = (intent) => (intent === "none" ? t.notCommand : t.intents[intent]);

// Hint, progress, failure and the answer share the space under the field.
const drawStatus = () => {
  const loading = percent === null ? t.loading : `${t.loading}, ${percent}%`;
  const message = failure ? `${t.failed} (${failure})` : !ready ? loading : last?.result.truncated ? t.truncated : "";
  if ($("status").textContent !== message) $("status").textContent = message;
  $("retry").hidden = !failure;
  $("hint").hidden = Boolean(hasText() || failure || !ready);
  $("keyline").hidden = Boolean(hasText() || failure);
  $("line").hidden = Boolean(!last || failure);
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
  const flags = [result.remind && t.remind, t.repeat[result.repeat], t.priority[result.priority], t.status[result.status]].filter(Boolean);
  $("intent").textContent = nameOf(result.intent);
  $("flags").textContent = flags.map((flag) => `, ${flag.toLocaleLowerCase(lang)}`).join("");
  $("time").textContent = t.time(ms.toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }));
  $("note").textContent = result.intent === "none" ? t.notCommandNote : "";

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
      ready = true;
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

const setLang = (next) => {
  lang = next;
  t = TEXT[lang];
  document.documentElement.lang = lang;
  document.title = t.title;
  input.setAttribute("aria-label", t.field);
  menu.setAttribute("aria-label", t.examplesMenu);
  key.setAttribute("aria-label", `${t.examplesMenu} (/)`);
  menu.querySelectorAll("button").forEach((item, i) => (item.firstChild.textContent = nameOf(EXAMPLES[i][0])));
  for (const node of document.querySelectorAll("[data-t]")) node.textContent = t[node.dataset.t];
  for (const button of document.querySelectorAll("[data-lang]")) button.setAttribute("aria-pressed", button.dataset.lang === lang);
  drawMarks();
  drawResult();
  drawStatus();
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
  menu.scrollTop = 0;
  menu.querySelector("button").focus({ preventScroll: true });
};
const closeMenu = (refocus = true) => {
  menu.hidden = true;
  key.setAttribute("aria-expanded", "false");
  if (refocus) input.focus();
};

menu.append(
  ...EXAMPLES.map(([, text]) => {
    const item = element("button", "");
    item.type = "button";
    item.tabIndex = -1;
    item.setAttribute("role", "menuitem");
    item.append(element("span", ""), element("span", text));
    item.addEventListener("click", () => {
      input.value = text;
      closeMenu();
      changed(0);
    });
    return item;
  }),
);

menu.addEventListener("keydown", (event) => {
  const items = [...menu.children];
  const at = items.indexOf(document.activeElement);
  const to = { ArrowDown: at + 1, ArrowUp: at - 1, Home: 0, End: items.length - 1 }[event.key];
  if (to !== undefined) {
    event.preventDefault();
    items[(to + items.length) % items.length].focus();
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
  input.value = EXAMPLES[example][1];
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
  example = index % EXAMPLES.length;
  input.placeholder = EXAMPLES[example][1];
};
const still = matchMedia("(prefers-reduced-motion: reduce)");
setInterval(() => {
  if (!input.value && !still.matches) showExample(example + 1);
}, 4000);

$("retry").addEventListener("click", startWorker);
new ResizeObserver(placeTags).observe(mirror);
document.fonts.ready.then(placeTags);

showExample(lang === "vi" ? 0 : 8);
setLang(lang);
startWorker();
if (matchMedia("(hover: hover)").matches) input.focus();
