"""Downloads Multilingual-MiniLM (MIT, Microsoft) at a pinned revision and re-saves its weights safely.

The original is an old-style pickle, which could run code when loaded, so only plain tensor types are let through.
"""
import collections, os, pickle, types, urllib.request
import torch

URL = "https://huggingface.co/microsoft/Multilingual-MiniLM-L12-H384/resolve/6e8c1ec6b4ec4e3fc6eb7d2cd834fcd582b61daf/"
os.makedirs("base", exist_ok=True)
for name in ("sentencepiece.bpe.model", "pytorch_model.bin"):
    if name == "pytorch_model.bin" and os.path.exists("base/weights.pt"): continue
    if not os.path.exists("base/" + name): urllib.request.urlretrieve(URL + name, "base/" + name)

ALLOWED = {("collections", "OrderedDict"), ("torch._utils", "_rebuild_tensor_v2"), ("torch._utils", "_rebuild_parameter")} | {("torch", n) for n in ("FloatStorage", "LongStorage", "HalfStorage")}


class Safe(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) not in ALLOWED: raise pickle.UnpicklingError(f"blocked {module}.{name}")
        return super().find_class(module, name)


if not os.path.exists("base/weights.pt"):
    guard = types.SimpleNamespace(Unpickler=Safe, load=lambda f, **k: Safe(f, **k).load(), __name__="safe_pickle")
    state = torch.load("base/pytorch_model.bin", map_location="cpu", weights_only=False, pickle_module=guard)
    torch.save({k: v.clone().half() for k, v in state.items()}, "base/weights.pt")
    torch.load("base/weights.pt", weights_only=True)
    os.remove("base/pytorch_model.bin")
print("base ready")
