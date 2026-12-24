/**
 * Luxe Nano: turns a short Vietnamese or English command into an intent and the exact words that fill it.
 * It only copies spans out of the text, so it cannot make up a title or a date.
 *
 *   const nano = await createLuxeNano({ ort, model: modelBytes, vocab: await (await fetch("vocab.json")).json() });
 *   await nano.parse("mai 9h nhắc mình gọi khách");
 *   // { intent: "create_task", confidence: 0.99, remind: true, spans: [{ label: "W", text: "mai 9h", start, end }, ...] }
 *
 * Span labels: T new task, W date/time, K existing task, C note text, S checklist step, B time before, D duration.
 */
const WORD = /[\p{L}\p{N}]+(?:[\u0300-\u036f][\p{L}\p{N}]*)*|[^\p{L}\p{N}\s_]|_/gu;
const MAX_LEN = 96;
const UNK = 2;

/** Unigram (SentencePiece) segmentation of one word: the split with the best total score. */
const createTokenizer = ({ pieces, scores }) => {
  const table = new Map(pieces.map((piece, i) => [piece, [i + 3, scores[i]]]));
  const longest = pieces.reduce((n, piece) => Math.max(n, [...piece].length), 0);
  const cache = new Map();
  return (word) => {
    const known = cache.get(word);
    if (known) return known;
    const chars = [..."▁" + word.normalize("NFKC")];
    const best = [{ score: 0, from: 0, id: 0 }];
    for (let end = 1; end <= chars.length; end++) {
      best[end] = { score: -Infinity, from: 0, id: UNK };
      for (let start = Math.max(0, end - longest); start < end; start++) {
        const hit = table.get(chars.slice(start, end).join(""));
        if (!hit && end - start > 1) continue;
        const score = best[start].score + (hit ? hit[1] : -25);
        if (score > best[end].score) best[end] = { score, from: start, id: hit ? hit[0] : UNK };
      }
    }
    const ids = [];
    for (let end = chars.length; end > 0; end = best[end].from) ids.unshift(best[end].id);
    if (cache.size > 5000) cache.clear();
    cache.set(word, ids);
    return ids;
  };
};

const argmax = (values, from, size) => {
  let top = 0;
  for (let i = 1; i < size; i++) if (values[from + i] > values[from + top]) top = i;
  return top;
};
const probability = (values, index) => {
  const peak = Math.max(...values);
  let sum = 0;
  for (const v of values) sum += Math.exp(v - peak);
  return Math.exp(values[index] - peak) / sum;
};

export const createLuxeNano = async ({ ort, model, vocab, sessionOptions }) => {
  const session = await ort.InferenceSession.create(model, { executionProviders: ["wasm"], ...sessionOptions });
  const tokenize = createTokenizer(vocab);
  const { tags: tagNames, ...heads } = vocab.labels;

  const parse = async (input) => {
    const text = input.normalize("NFC");
    const words = [...text.matchAll(WORD)];
    const ids = [1];
    const first = [];
    for (const word of words) {
      const piece = tokenize(word[0]);
      if (ids.length + piece.length > MAX_LEN) break;
      first.push(ids.length);
      ids.push(...piece);
    }
    const out = await session.run({ ids: new ort.Tensor("int64", BigInt64Array.from(ids, BigInt), [1, ids.length]) });
    const result = {};
    for (const [name, labels] of Object.entries(heads)) result[name] = labels[argmax(out[name].data, 0, labels.length)];
    const { intent } = result;
    const confidence = probability(out.intent.data, heads.intent.indexOf(intent));
    // A field only means something for the actions that have it.
    const create = intent === "create_task";
    const spans = [];
    let previous = "O";
    first.forEach((position, i) => {
      const tag = tagNames[argmax(out.tags.data, position * tagNames.length, tagNames.length)];
      const end = words[i].index + words[i][0].length;
      if (tag !== "O" && intent !== "none") {
        if (tag[0] === "I" && previous.slice(2) === tag.slice(2)) spans.at(-1).end = end;
        else spans.push({ label: tag.slice(2), start: words[i].index, end });
      }
      previous = tag;
    });
    return {
      intent,
      confidence,
      remind: create && result.remind === 1,
      repeat: create ? result.repeat : "none",
      priority: create || intent === "update_task" ? result.priority : "none",
      status: intent === "update_task" ? result.status : "none",
      spans: spans.map((span) => ({ ...span, text: text.slice(span.start, span.end) })),
      truncated: first.length < words.length,
    };
  };
  return { parse, release: () => session.release() };
};
