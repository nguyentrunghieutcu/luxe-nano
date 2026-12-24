// Flat shapes as path data. A part is [path, colour token, flags]; "line" strokes it, "dash" dashes
// the stroke, "move" is the piece that shifts on hover.
const circle = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`;
const box = (x, y, w, h, r) =>
  `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 1 ${-r} ${r}h${2 * r - w}a${r} ${r} 0 0 1 ${-r} ${-r}v${2 * r - h}a${r} ${r} 0 0 1 ${r} ${-r}Z`;

const svg = (size, parts, className) => {
  const NS = "http://www.w3.org/2000/svg";
  const node = document.createElementNS(NS, "svg");
  node.setAttribute("viewBox", `0 0 ${size} ${size}`);
  node.setAttribute("class", className);
  node.setAttribute("aria-hidden", "true");
  for (const [d, colour, flags = ""] of parts) {
    const path = document.createElementNS(NS, "path");
    path.setAttribute("d", d);
    path.setAttribute("class", flags);
    path.style[flags.includes("line") ? "stroke" : "fill"] = colour ? `var(--${colour})` : "currentColor";
    node.append(path);
  }
  return node;
};

// One per span label, in the label's darker shade (the colour of its container).
const MARKS = {
  T: [["M1 1h10v10H1Z"]],
  W: [[circle(6, 6, 5.5)]],
  K: [["M6 0l6 6-6 6-6-6Z"]],
  C: [["M3 1h6a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H5l-4 3V3a2 2 0 0 1 2-2Z"]],
  S: [["M0 12V8h4V4h4V0h4v12Z"]],
  B: [["M0 9a6 6 0 0 1 12 0Z"]],
  D: [["M1 11V1a10 10 0 0 1 10 10Z"]],
  Q: [[circle(5, 5, 3.5), "", "line"], ["M7.5 7.5L11 11", "", "line"]],
  P: [["M6 0c2 3 4.500 5 4.500 7.500a4.500 4.500 0 0 1-9 0C1.500 5 4 3 6 0Z"]],
};

const page = "M8 4h16l8 8v24H8Z";
const music = [[circle(11, 30, 5) + circle(29, 27, 5), "violet"], ["M15 30V10l18-3v20", "B-ink", "line move"]];

// One per command: the shift on hover, then the parts.
const TILES = {
  create_task: [[0, -2], [box(6, 6, 28, 28, 4), "T-ink"], ["M20 13v14M13 20h14", "field", "line move"]],
  set_reminder: [[3, 0], ["M8 28a12 16 0 0 1 24 0Z", "W-ink"], ["M5 29h30", "ink", "line"], [circle(20, 35, 3.5), "violet", "move"]],
  update_task: [[3, 0], [box(3, 10, 20, 20, 3), "T"], [box(16, 10, 20, 20, 3), "T-ink", "move"]],
  complete_task: [[0, -2], [circle(20, 20, 16), "S-ink"], ["M12 20l6 6 10-11", "field", "line move"]],
  delete_task: [[3, 0], [box(7, 6, 26, 28, 4), "Q"], [box(3, 17, 34, 6, 3), "Q-ink", "move"]],
  list_tasks: [[3, 0], [circle(8, 10, 3) + circle(8, 20, 3) + circle(8, 30, 3), "violet"], ["M17 10h18M17 20h18M17 30h12", "ink", "line move"]],
  break_down: [[2, 2], [box(5, 5, 30, 14, 3), "K-ink"], [box(5, 22, 13, 13, 3), "K"], [box(22, 22, 13, 13, 3), "violet", "move"]],
  start_focus: [[3, -3], [circle(20, 20, 15), "D-ink", "line"], [circle(20, 20, 6), "violet", "move"]],
  pause_focus: [[0, -2], [circle(20, 20, 16), "D"], ["M15.500 14v12M24.500 14v12", "D-ink", "line move"]],
  resume_focus: [[2, 0], [circle(20, 20, 16), "D"], ["M15 12l14 8-14 8Z", "D-ink", "move"]],
  stop_focus: [[0, 2], [circle(20, 20, 16), "D"], [box(13, 13, 14, 14, 2), "D-ink", "move"]],
  set_timer: [[2, -2], [circle(20, 20, 16), "C-ink", "line"], ["M20 20V9a11 11 0 0 1 11 11Z", "violet", "move"]],
  add_note: [[2, -2], [page, "C"], ["M24 4l8 8h-8Z", "C-ink", "move"], ["M13 20h14M13 28h9", "C-ink", "line"]],
  find_note: [[-2, -2], [page, "C"], [circle(23, 24, 6) + "M27.500 28.500l6 6", "C-ink", "line move"]],
  add_mantra: [[0, -3], ["M5 30a15 15 0 0 1 30 0", "violet", "line"], ["M13 30a7 7 0 0 1 14 0", "B-ink", "line move"]],
  add_quote: [[2, -2], ["M5 30a14 14 0 0 1 14-14v14Z", "B-ink"], ["M22 30a14 14 0 0 1 14-14v14Z", "violet", "move"]],
  open_site: [[2, -2], [box(5, 12, 23, 23, 3), "P"], ["M19 5h16v16Z", "violet", "move"]],
  search_web: [[2, 2], [circle(17, 17, 11), "Q-ink", "line"], ["M26 26l9 9", "ink", "line move"]],
  play_music: [[0, -2], ...music],
  stop_music: [[2, 2], music[0], [music[1][0], "B-ink", "line"], ["M5 5l30 30", "Q-ink", "line move"]],
  get_weather: [[0, -3], ["M7 21a11 11 0 0 1 22 0Z", "W-ink", "move"], [box(10, 20, 27, 14, 7), "D-ink"]],
  change_background: [[0, -3], ["M2 34l12-18 9 12 5-6 11 12Z", "K-ink"], [circle(29, 11, 5), "W-ink", "move"]],
  set_theme: [[2, 0], [circle(20, 20, 15), "ink", "line"], ["M20 5a15 15 0 0 1 0 30Z", "ink", "move"]],
  small_talk: [[2, 2], [box(3, 6, 23, 17, 8) + "M7 19v9l8-6Z", "K-ink"], [box(16, 19, 21, 15, 7), "violet", "move"]],
  none: [[0, -2], [circle(20, 20, 15), "P-ink", "line dash move"]],
};

export const markGlyph = (label) => svg(12, MARKS[label] ?? MARKS.T, "glyph");

export const tileGlyph = (intent) => {
  const [[x, y], ...parts] = TILES[intent] ?? TILES.none;
  const node = svg(40, parts, "art");
  node.style.setProperty("--x", `${x}px`);
  node.style.setProperty("--y", `${y}px`);
  return node;
};
