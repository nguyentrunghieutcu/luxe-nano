"""Packs the training code into one Colab notebook, so it runs without access to this repository."""
import base64, glob, io, json, zipfile
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in ["data/generate.py", "data/words.txt", "data/massive.py", *sorted(glob.glob("data/seeds/*.tsv")), "train/prepare_base.py", "train/vocab.py", "train/common.py", "train/train.py", "eval/commands.tsv", "eval/blind.tsv", "eval/notes.tsv", "eval/people.tsv", "eval/test.tsv"]: z.write(f)
blob = base64.b64encode(buf.getvalue()).decode()
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}
text = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
cells = [
    text("# Luxe Nano: train on Colab\n\nChoose **Runtime > Change runtime type > T4 GPU**, then **Runtime > Run all**. Allow about an hour and a half. The last cell downloads `luxe-nano.zip`; Colab deletes it when the session ends, so keep the tab open. Turn a `.pt` file into the browser model with `train/export.py`, using the `vocab.json` from the same zip."),
    code(f"import base64, io, os, zipfile\nos.makedirs('/content/luxe-nano/build', exist_ok=True); os.chdir('/content/luxe-nano')\nzipfile.ZipFile(io.BytesIO(base64.b64decode('{blob}'))).extractall('.')\nimport torch; print(torch.__version__, torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NO GPU: change the runtime to T4')"),
    code("!pip -q install sentencepiece\n!python train/prepare_base.py\n!mkdir -p massive && curl -s https://amazon-massive-nlu-dataset.s3.amazonaws.com/amazon-massive-dataset-1.1.tar.gz | tar -xz -C massive\n!python data/massive.py massive/1.1/data\n!python data/generate.py build/train.jsonl 1200000 21\n!python train/vocab.py build/train.jsonl data/words.txt"),
    code("# 1. Teacher: all 12 layers\n!python -u train/train.py build/train.jsonl 9000 12 256 build/teacher.pt"),
    code("# 2. Small models that learn from the teacher\n!python -u train/train.py build/train.jsonl 14000 6 256 build/nano-6.pt build/teacher.pt\n!python -u train/train.py build/train.jsonl 14000 4 256 build/nano-4.pt build/teacher.pt"),
    code("import zipfile\nwith zipfile.ZipFile('luxe-nano.zip', 'w', zipfile.ZIP_DEFLATED) as z:\n    for f in ['build/nano-6.pt', 'build/nano-4.pt', 'build/vocab.json']: z.write(f)\nfrom google.colab import files; files.download('luxe-nano.zip')"),
]
json.dump({"nbformat": 4, "nbformat_minor": 5, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"}, "kernelspec": {"name": "python3", "display_name": "Python 3"}}, "cells": [{**c, "id": f"c{i}"} for i, c in enumerate(cells)]}, open("train/luxe_nano_colab.ipynb", "w"), ensure_ascii=False, indent=1)
