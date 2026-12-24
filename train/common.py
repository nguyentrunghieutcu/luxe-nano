import json, re, unicodedata
import torch, torch.nn as nn, torch.nn.functional as F

INTENTS = ["none", "create_task", "set_reminder", "complete_task", "update_task", "start_focus", "break_down", "add_note", "add_mantra", "add_quote",
           "delete_task", "list_tasks", "pause_focus", "resume_focus", "stop_focus", "set_timer", "open_site", "search_web", "play_music", "stop_music",
           "get_weather", "change_background", "set_theme", "find_note", "small_talk"]
THEME = ["none", "dark", "light"]
PRIORITY = ["none", "low", "medium", "high"]
REPEAT = ["none", "daily", "weekly", "monthly"]
STATUS = ["none", "todo", "in_progress", "done"]
TAGS = ["O"] + [f"{b}-{t}" for t in "TWKCSBDQP" for b in "BI"]
HEADS = {"intent": INTENTS, "priority": PRIORITY, "repeat": REPEAT, "status": STATUS, "remind": [0, 1], "theme": THEME}
# Which spans each command can have; anything else the tagger says is ignored.
ALLOWED = {"create_task": "TWB", "set_reminder": "KWB", "complete_task": "K", "update_task": "KW", "start_focus": "DK", "break_down": "KS", "add_note": "C", "add_mantra": "C", "add_quote": "C",
           "delete_task": "KW", "list_tasks": "WK", "set_timer": "DT", "open_site": "Q", "search_web": "Q", "play_music": "Q", "get_weather": "WP", "change_background": "Q", "find_note": "Q"}
SINGLE = "KCQPD"  # at most one per command, so pieces of it belong together
# A title or step cut in two by a word or two is one piece, unless one of these words stands between the parts.
SPLIT = ["và", "va", "rồi", "roi", "với", "voi", "and", "then", "sau", "xong", "or", "hoặc", "hoac"]
MAX_LEN = 96
WORD = re.compile(r"[^\W_]+(?:[\u0300-\u036f][^\W_]*)*|[^\w\s]|_")


class Tokenizer:
    """Unigram segmentation of single words; the same algorithm as web/luxe-nano.js."""

    def __init__(self, path="build/vocab.json"):
        v = json.load(open(path))
        self.base = v["base"]
        self.score = {p: (i + 3, s) for i, (p, s) in enumerate(v["pieces"])}
        self.longest = max(len(p) for p in self.score)
        self.cache = {}

    def word(self, w):
        if w in self.cache: return self.cache[w]
        s = "▁" + unicodedata.normalize("NFKC", w)
        best = [(0.0, 0, 0)] + [(-1e9, 0, 2)] * len(s)
        for end in range(1, len(s) + 1):
            for start in range(max(0, end - self.longest), end):
                hit = self.score.get(s[start:end])
                if hit: score, tid = best[start][0] + hit[1], hit[0]
                elif end - start == 1: score, tid = best[start][0] - 25.0, 2
                else: continue
                if score > best[end][0]: best[end] = (score, start, tid)
        out, end = [], len(s)
        while end: out.append(best[end][2]); end = best[end][1]
        self.cache[w] = out[::-1]
        return self.cache[w]

    def encode(self, words):
        ids, first = [1], []
        for w in words:
            piece = self.word(w)
            if len(ids) + len(piece) > MAX_LEN: break
            first.append(len(ids)); ids += piece
        return ids, first


class Layer(nn.Module):
    def __init__(self, d, heads, ff):
        super().__init__()
        self.h = heads
        self.q, self.k, self.v, self.o = (nn.Linear(d, d) for _ in range(4))
        self.n1, self.n2 = nn.LayerNorm(d, 1e-12), nn.LayerNorm(d, 1e-12)
        self.up, self.down = nn.Linear(d, ff), nn.Linear(ff, d)

    def forward(self, x, mask, drop):
        b, n, d = x.shape
        q, k, v = (f(x).view(b, n, self.h, d // self.h).transpose(1, 2) for f in (self.q, self.k, self.v))
        a = (q @ k.transpose(-1, -2)) / (d // self.h) ** 0.5 + mask
        y = (F.dropout(a.softmax(-1), drop, self.training) @ v).transpose(1, 2).reshape(b, n, d)
        x = self.n1(x + F.dropout(self.o(y), drop, self.training))
        return self.n2(x + F.dropout(self.down(F.gelu(self.up(x))), drop, self.training))


class LuxeNano(nn.Module):
    def __init__(self, vocab, layers=6, d=384, heads=12, ff=1536):
        super().__init__()
        self.emb, self.pos, self.norm = nn.Embedding(vocab, d), nn.Embedding(MAX_LEN, d), nn.LayerNorm(d, 1e-12)
        self.layers = nn.ModuleList(Layer(d, heads, ff) for _ in range(layers))
        self.tag = nn.Linear(d, len(TAGS))
        self.heads = nn.ModuleDict({k: nn.Linear(d, len(v)) for k, v in HEADS.items()})
        self.drop = 0.1

    def forward(self, ids):
        mask = (ids == 0)[:, None, None, :].to(self.emb.weight.dtype) * -1e4
        x = self.norm(self.emb(ids) + self.pos.weight[: ids.shape[1]])
        for layer in self.layers: x = layer(x, mask, self.drop)
        return (self.tag(x), *(self.heads[k](x[:, 0]) for k in HEADS))

    def load_base(self, state, base_rows, picked):
        """Copies the chosen layers of the pretrained encoder and only the embedding rows of the kept pieces."""
        g = lambda k: state.get("bert." + k, state.get(k))
        rows = torch.tensor(base_rows)
        with torch.no_grad():
            self.emb.weight.copy_(g("embeddings.word_embeddings.weight")[rows] + g("embeddings.token_type_embeddings.weight")[0])
            self.pos.weight.copy_(g("embeddings.position_embeddings.weight")[:MAX_LEN])
            self.norm.load_state_dict({p: g(f"embeddings.LayerNorm.{p}") for p in ("weight", "bias")})
            names = {"q": "attention.self.query", "k": "attention.self.key", "v": "attention.self.value", "o": "attention.output.dense", "n1": "attention.output.LayerNorm", "up": "intermediate.dense", "down": "output.dense", "n2": "output.LayerNorm"}
            for layer, i in zip(self.layers, picked):
                for mine, theirs in names.items():
                    getattr(layer, mine).load_state_dict({p: g(f"encoder.layer.{i}.{theirs}.{p}") for p in ("weight", "bias")})


def read_eval(path="eval/commands.tsv"):
    rows = []
    for line in open(path):
        if line.startswith("#") or not line.strip(): continue
        intent, flags, marked = line.rstrip("\n").split("\t")
        f = dict(x.split("=") if "=" in x else (x, 1) for x in flags.split())
        text, spans = "", []
        for m in re.finditer(r"\[([A-Z]):([^\]]+)\]|([^\[]+)", marked):
            if m[1]: spans.append((m[1], len(text), len(text) + len(m[2]))); text += m[2]
            else: text += m[3]
        rows.append({"text": text, "intent": intent, "priority": f.get("p", "none"), "repeat": f.get("r", "none"), "status": f.get("s", "none"), "theme": f.get("t", "none"), "remind": int(bool(f.get("m"))), "spans": [(l, text[a:b]) for l, a, b in spans]})
    return rows




def decode(text, matches, logits, intent):
    """Spans from the per-word scores, choosing only among the labels the command can have. Returns (spans, confidence)."""
    allowed = ALLOWED.get(intent, "")
    ids = [i for i, t in enumerate(TAGS) if t == "O" or t[2:] in allowed]
    probs = logits.softmax(-1)
    spans, prev, sure = [], "O", 1.0
    for m, row, p in zip(matches, logits, probs):
        best = max(ids, key=lambda i: row[i].item())
        sure = min(sure, p[best].item())
        t = TAGS[best]
        if t != "O":
            if t[0] == "I" and prev[2:] == t[2:]: spans[-1][2] = m.end()
            else: spans.append([t[2:], m.start(), m.end()])
        prev = t
    joined = []
    for s in spans:
        same = joined and joined[-1][0] == s[0]
        gap = text[joined[-1][2] : s[1]].strip() if same else ""
        near = same and re.fullmatch(r"[\w\s]*", gap) and len(gap.split()) <= (2 if s[0] in "TS" else 0) and not set(gap.lower().split()) & set(SPLIT)
        if same and (s[0] in SINGLE or near): joined[-1][2] = s[2]
        else: joined.append(s)
    return [(l, text[a:b]) for l, a, b in joined], sure


@torch.no_grad()
def evaluate(model, tok, rows, device, show=0, scores=None):
    model.eval()
    ok = {k: 0 for k in ["all", "spans", *HEADS]}
    bad = []
    for r in rows:
        text = unicodedata.normalize("NFC", r["text"])
        ms = list(WORD.finditer(text))
        ids, first = tok.encode([m[0] for m in ms])
        tags, *heads = model(torch.tensor([ids], device=device))
        pred = {k: HEADS[k][h[0].argmax().item()] for k, h in zip(HEADS, heads)}
        # Reminder, priority, repeat and status only mean something for the actions that have them.
        if pred["intent"] != "create_task": pred["remind"], pred["repeat"] = 0, "none"
        if pred["intent"] not in ("create_task", "update_task"): pred["priority"] = "none"
        if pred["intent"] != "update_task": pred["status"] = "none"
        if pred["intent"] != "set_theme": pred["theme"] = "none"
        got, sure = decode(text, ms, tags[0][first].float().cpu(), pred["intent"])
        sure *= heads[0][0].float().softmax(-1).max().item()
        hit = {k: pred[k] == r[k] for k in HEADS}
        hit["spans"] = sorted(got) == sorted(r["spans"])
        hit["all"] = all(hit.values())
        if scores is not None: scores.append((sure, hit["all"]))
        for k in ok: ok[k] += hit[k]
        if not hit["all"]: bad.append((r["text"], {k: (pred[k], r[k]) for k in HEADS if pred[k] != r[k]}, [] if hit["spans"] else [got, r["spans"]]))
    for b in bad[:show]: print("  x", *b)
    return {k: round(100 * v / len(rows), 1) for k, v in ok.items()}
