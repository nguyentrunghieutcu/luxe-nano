"""Cuts the 250k-piece multilingual vocabulary down to the pieces Vietnamese and English commands need."""
import json, sys, unicodedata
import sentencepiece as spm

sp = spm.SentencePieceProcessor(model_file="base/sentencepiece.bpe.model")
keep = set()


def add(word):
    for form in {word, word.lower(), word.capitalize(), word.upper()}:
        keep.update(sp.encode(form))


# 1. Everything the generated commands use; 2. word lists, so names and titles never seen in training still tokenise well.
seen = set()
for path in sys.argv[1:]:
    for line in open(path):
        seen.update(json.loads(line)["words"] if path.endswith(".jsonl") else [line.strip()])
for w in seen:
    add(w)
# 3. Single characters and the most common short pieces, as the fallback for any other word.
for i in range(sp.get_piece_size()):
    piece = sp.id_to_piece(i)
    body = piece.lstrip("▁")
    latin = body and all(ord(c) < 0x250 or 0x1E00 <= ord(c) < 0x1F00 or c == "₫" or 0x300 <= ord(c) < 0x370 for c in body)
    if latin and (len(body) <= 2 or (len(body) <= 4 and i < 30000) or i < 9000):
        keep.add(i)
keep -= {sp.unk_id(), sp.bos_id(), sp.eos_id()}
ids = sorted(keep)
# New ids: 0 pad, 1 cls, 2 unk, then pieces. `base` is the row in the original embedding (fairseq offset of 1).
json.dump({"pieces": [[sp.id_to_piece(i), round(sp.get_score(i), 3)] for i in ids], "base": [1, 0, 3] + [i + 1 for i in ids]}, open("build/vocab.json", "w"), ensure_ascii=False)
print("vocab", len(ids) + 3)
