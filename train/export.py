"""python train/export.py MODEL.pt OUT_DIR -> luxe-nano.onnx (int8) and vocab.json, checked against the test sets."""
import json, os, shutil, sys, unicodedata
import numpy as np, onnx, onnxruntime as ort, torch
from onnxruntime.quantization import QuantType, quantize_dynamic
sys.path.insert(0, "train")
from common import *

src, out = sys.argv[1], sys.argv[2]
vocab = sys.argv[3] if len(sys.argv) > 3 else "build/vocab.json"
os.makedirs(out, exist_ok=True)
tok = Tokenizer(vocab)
saved = torch.load(src, weights_only=True)
model = LuxeNano(len(tok.base), saved["layers"])
model.load_state_dict({k: v.float() for k, v in saved["state"].items()})
model.eval()
names = ["tags", *HEADS]
fp32 = "build/fp32.onnx"
torch.onnx.export(model, (torch.ones(1, 12, dtype=torch.int64),), fp32, input_names=["ids"], output_names=names, dynamic_axes={"ids": {0: "b", 1: "n"}, "tags": {0: "b", 1: "n"}}, opset_version=17, dynamo=False)
quantize_dynamic(fp32, f"{out}/luxe-nano.onnx", weight_type=QuantType.QInt8, per_channel=True, reduce_range=False, op_types_to_quantize=["MatMul", "Gather", "Gemm"])
os.remove(fp32)

class Onnx:
    """Lets evaluate() score the exported file exactly as the browser will run it."""
    def __init__(self, path): self.s = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    def eval(self): pass
    def __call__(self, ids): return [torch.from_numpy(np.array(x)) for x in self.s.run(names, {"ids": ids.numpy()})]


int8 = Onnx(f"{out}/luxe-nano.onnx")
SETS = ("commands", "blind", "notes", "people", "test")
for label, m in (("float", model), ("int8 ", int8)):
    print(label, *(f"{n} {evaluate(m, tok, read_eval(f'eval/{n}.tsv'), 'cpu')['all']}" for n in SETS))

# `sure`: the lowest confidence at which 96% of the answers on the practice sets are right. The exam is not used.
scores = []
for n in ("commands", "blind", "people"): evaluate(int8, tok, read_eval(f"eval/{n}.tsv"), "cpu", scores=scores)
scores.sort(reverse=True)
right, sure = 0, 1.0
for i, (score, ok) in enumerate(scores, 1):
    right += ok
    if right / i >= 0.96: sure = score
print(f"sure at {sure:.3f}: {sum(s >= sure for s, _ in scores) / len(scores):.0%} of the practice sets")

v = json.load(open(vocab))
json.dump({"pieces": [p for p, _ in v["pieces"]], "scores": [round(s, 2) for _, s in v["pieces"]], "labels": {"tags": TAGS, **HEADS}, "decode": {"allowed": ALLOWED, "single": SINGLE, "split": SPLIT, "sure": round(sure, 3)}}, open(f"{out}/vocab.json", "w"), ensure_ascii=False, separators=(",", ":"))
print({f: f"{os.path.getsize(f'{out}/{f}')/1e6:.1f} MB" for f in os.listdir(out)})
