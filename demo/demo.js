const TEXT = {
  vi: {
    title: "Luxe Nano: gõ một câu lệnh, xem model hiểu gì",
    heading: "Gõ một câu lệnh, xem model hiểu gì",
    lead: "Model 17 MB chạy ngay trong trình duyệt của bạn. Câu bạn gõ không được gửi đi đâu.",
    field: "Câu lệnh",
    loading: "Đang tải model",
    failed: "Không tải hoặc chạy được model. Kiểm tra mạng rồi thử lại.",
    retry: "Thử lại",
    truncated: "Câu quá dài, phần cuối chưa được đọc.",
    notCommand: "Không phải lệnh",
    notCommandNote: "Model này chỉ hiểu lệnh, không trò chuyện hay trả lời câu hỏi.",
    time: (ms) => `${ms} ms trên máy bạn`,
    examples: "Câu ví dụ",
    raw: "Kết quả thô (JSON)",
    copy: "Sao chép",
    copied: "Đã chép",
    wrongTitle: "Model này có thể sai",
    wrongText: "Model đúng hoàn toàn 88,5% trên 78 câu thi kín do dự án tự viết. Điểm tin cậy vẫn có thể cao khi hiểu sai, nên hãy để người dùng xác nhận trước khi thay đổi dữ liệu.",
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
    lead: "A 17 MB model running in your browser. What you type is not sent anywhere.",
    field: "Command",
    loading: "Loading the model",
    failed: "The model could not be loaded or run. Check your connection and try again.",
    retry: "Try again",
    truncated: "The sentence is too long, so its end was not read.",
    notCommand: "Not a command",
    notCommandNote: "This model only understands commands. It does not chat or answer questions.",
    time: (ms) => `${ms} ms on your device`,
    examples: "Examples",
    raw: "Raw result (JSON)",
    copy: "Copy",
    copied: "Copied",
    wrongTitle: "This model can be wrong",
    wrongText: "The model is exactly right on 88.5% of 78 blind test sentences written by the project. Its confidence can stay high when it is wrong, so let people confirm before any data changes.",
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
  "5 rưỡi chiều mai đón con, nhắc trước nửa tiếng",
  "mai đi khám răng, chiều thứ 6 nộp thuế",
  "doi hop team sang thu 5",
  "xong mua sữa rồi nha",
  "cho mình nửa tiếng tập trung làm báo cáo thuế",
  "tách việc họp team thành đặt phòng, gửi lịch, soạn nội dung",
  "note lại giúp mình khách thích màu xanh, size 42",
  "thêm mantra Chậm mà chắc",
  "call the bank tomorrow 2pm, remind me 30 minutes before",
  "tại sao trời xanh",
];

const $ = (id) => document.getElementById(id);
const input = $("input");
const mirror = $("mirror");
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

// Keeps a label near the right edge inside the field.
const placeTags = () => {
  const edge = mirror.getBoundingClientRect().right - 4;
  for (const tag of mirror.querySelectorAll(".tag")) {
    tag.style.translate = "";
    const over = tag.getBoundingClientRect().right - edge;
    if (over > 0) tag.style.translate = `${-over}px`;
  }
};

const drawStatus = () => {
  const loading = percent === null ? t.loading : `${t.loading}, ${percent}%`;
  const message = failure ? `${t.failed} (${failure})` : !ready ? loading : last?.result.truncated ? t.truncated : "";
  if ($("status").textContent !== message) $("status").textContent = message;
  $("retry").hidden = !failure;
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
  $("result").hidden = $("raw").hidden = !last;
  if (!last) {
    clearTimeout(announceTimer);
    $("announce").textContent = "";
    return;
  }

  const { result, ms } = last;
  const none = result.intent === "none";
  $("intent").textContent = none ? t.notCommand : t.intents[result.intent];
  $("note").textContent = none ? t.notCommandNote : "";
  const rows = ordered(result.spans);
  $("found").replaceChildren(...rows.flatMap((s) => [element("dt", t.labels[s.label], s.label), element("dd", s.text)]));
  const flags = [result.remind && t.remind, t.repeat[result.repeat], t.priority[result.priority], t.status[result.status]].filter(Boolean);
  $("flags").replaceChildren(...flags.map((flag) => element("li", flag)));
  $("time").textContent = t.time(ms.toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }));
  $("json").textContent = JSON.stringify(result, null, 2);

  clearTimeout(announceTimer);
  announceTimer = setTimeout(() => {
    const parts = [$("intent").textContent, $("note").textContent, ...rows.map((s) => `${t.labels[s.label]}: ${s.text}`), ...flags];
    $("announce").textContent = parts.filter(Boolean).join(". ");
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
  debounce = setTimeout(send, delay);
};

const setLang = (next) => {
  lang = next;
  t = TEXT[lang];
  document.documentElement.lang = lang;
  document.title = t.title;
  input.setAttribute("aria-label", t.field);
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

input.addEventListener("input", () => {
  // Pasted line breaks; assigning only then leaves the caret and the IME alone otherwise.
  if (/[\r\n]/.test(input.value)) input.value = input.value.replace(/[\r\n]+/g, " ");
  changed(60);
});
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.isComposing) event.preventDefault();
});

$("examples").append(
  ...EXAMPLES.map((example) => {
    const button = element("button", example);
    button.type = "button";
    button.addEventListener("click", () => {
      input.value = example;
      changed(0);
      $("field").scrollIntoView({ block: "nearest" });
    });
    const item = document.createElement("li");
    item.append(button);
    return item;
  }),
);

for (const [button, source] of [["copy-json", "json"], ["copy-command", "command"]]) {
  $(button).addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($(source).textContent);
    } catch {
      getSelection().selectAllChildren($(source)); // no clipboard access: leave it ready to copy by hand
      return;
    }
    $(button).textContent = t.copied;
    setTimeout(() => ($(button).textContent = t.copy), 1500);
  });
}

$("retry").addEventListener("click", startWorker);
new ResizeObserver(placeTags).observe(mirror);
document.fonts.ready.then(placeTags);

input.value = EXAMPLES[lang === "vi" ? 0 : 8];
setLang(lang);
startWorker();
