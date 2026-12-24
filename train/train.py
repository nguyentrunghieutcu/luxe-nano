"""python train/train.py TRAIN.jsonl STEPS [LAYERS] [BATCH] [OUT] [TEACHER.pt|-] [START.pt]

With a teacher, the small model also learns to copy the larger one's probabilities (distillation).
"""
import json, math, random, sys, time
import torch, torch.nn.functional as F
sys.path.insert(0, "train")
from common import *

path, steps = sys.argv[1], int(sys.argv[2])
layers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
batch = int(sys.argv[4]) if len(sys.argv) > 4 else 128
out = sys.argv[5] if len(sys.argv) > 5 else "build/luxe-nano.pt"
teacher_path = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != "-" else None
start = sys.argv[7] if len(sys.argv) > 7 else None  # continue from a trained model (same vocabulary)
device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
random.seed(1); torch.manual_seed(1)
tok = Tokenizer()
model = LuxeNano(len(tok.base), layers)
picked = {3: [0, 4, 8], 4: [0, 3, 6, 9], 6: [0, 2, 4, 6, 8, 10], 12: list(range(12))}[layers]
model.load_base(torch.load("base/weights.pt", weights_only=True), tok.base, picked)
if start: model.load_state_dict({k: v.float() for k, v in torch.load(start, weights_only=True)["state"].items()})
model.to(device)
teacher = None
if teacher_path:
    saved = torch.load(teacher_path, weights_only=True)
    teacher = LuxeNano(len(tok.base), saved["layers"])
    teacher.load_state_dict({k: v.float() for k, v in saved["state"].items()})
    teacher.to(device).eval()
print(device, f"{sum(p.numel() for p in model.parameters())/1e6:.1f}M params")

tag_id = {t: i for i, t in enumerate(TAGS)}
data = []
for line in open(path):
    r = json.loads(line)
    ids, first = tok.encode(r["words"])
    y = [-100] * len(ids)
    for i, t in zip(first, r["tags"] or ()): y[i] = tag_id[t]
    data.append((ids, y, [-100 if k in r.get("unknown", ()) else HEADS[k].index(r[k]) for k in HEADS]))
print("rows", len(data))
rows, blind, people = read_eval(), read_eval("eval/blind.tsv"), read_eval("eval/people.tsv")

head = [p for n, p in model.named_parameters() if n.startswith(("tag", "heads"))]
body = [p for n, p in model.named_parameters() if not n.startswith(("tag", "heads"))]
opt = torch.optim.AdamW([{"params": body, "lr": 6e-5 if start else 1.2e-4}, {"params": head, "lr": 2e-4 if start else 1e-3}], weight_decay=0.01)
warm = min(300, steps // 10)
sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min((s + 1) / warm, max(0.02, 0.5 * (1 + math.cos(math.pi * s / steps)))))
random.shuffle(data)
pos, t0, best = 0, time.time(), -1.0
for step in range(1, steps + 1):
    if pos + batch * 16 > len(data): random.shuffle(data); pos = 0
    if step % 16 == 1:  # batches of similar length waste less padding
        pool = sorted(data[pos : pos + batch * 16], key=lambda r: len(r[0])); pos += batch * 16
        groups = [pool[i : i + batch] for i in range(0, len(pool), batch)]; random.shuffle(groups)
    rowsb = groups[(step - 1) % 16]
    n = (max(len(r[0]) for r in rowsb) + 7) // 8 * 8
    ids = torch.tensor([r[0] + [0] * (n - len(r[0])) for r in rowsb], device=device)
    y = torch.tensor([r[1] + [-100] * (n - len(r[1])) for r in rowsb], device=device)
    h = torch.tensor([r[2] for r in rowsb], device=device)
    # Hide a few pieces: the model must lean on the sentence, not on titles it has memorised.
    ids = torch.where((torch.rand(ids.shape, device=device) < 0.04) & (ids > 2), torch.full_like(ids, 2), ids)
    model.train()
    if teacher:
        with torch.no_grad(), torch.autocast(device, dtype=torch.float16, enabled=device == "cuda"): t_tags, *t_heads = teacher(ids)
    with torch.autocast(device, dtype=torch.float16 if device == "cuda" else torch.bfloat16, enabled=device == "cuda"):
        tags, *heads = model(ids)
    loss = F.cross_entropy(tags.float().transpose(1, 2), y, label_smoothing=0.02, ignore_index=-100) + sum(F.cross_entropy(p.float(), h[:, i], label_smoothing=0.02) for i, p in enumerate(heads) if (h[:, i] >= 0).any()) * 0.5
    if teacher:
        real = (ids != 0).float()
        kd = lambda a, b: F.kl_div(F.log_softmax(a.float() / 2, -1), F.softmax(b.float() / 2, -1), reduction="none").sum(-1) * 4
        loss = 0.4 * loss + (kd(tags, t_tags) * real).sum() / real.sum() + 0.5 * sum(kd(a, b).mean() for a, b in zip(heads, t_heads))
    opt.zero_grad(); loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    opt.step(); sched.step()
    if step % max(200, steps // 12) == 0 or step == steps:
        print(step, f"loss {loss.item():.3f}", f"{time.time()-t0:.0f}s", "dev", evaluate(model, tok, rows, device)["all"], "people", evaluate(model, tok, people, device), flush=True)
torch.save({"state": {k: v.half().cpu() for k, v in model.state_dict().items()}, "layers": layers}, out)
print("dev   ", evaluate(model, tok, rows, device, show=20))
print("blind ", evaluate(model, tok, blind, device))
print("notes ", evaluate(model, tok, read_eval("eval/notes.tsv"), device))
print("people", evaluate(model, tok, people, device, show=200))
print("test  ", evaluate(model, tok, read_eval("eval/test.tsv"), device))
