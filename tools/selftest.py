"""自测：注入的语料内段落必须被检出；无关评测题必须通过。"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = os.path.join(HERE, "tools", "_eval.jsonl")
co = os.path.join(HERE, "tools", "_corpus.jsonl")
secret = ("The quenching dynamics of the anomalous viscosity solution depends on "
          "lattice entanglement and the specific phase boundary conditions observed")
with open(ev, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps({"id": "q1", "text": secret}) + "\n")
    f.write(json.dumps({"id": "q2", "text": "Completely unrelated evaluation question about "
                                            "chess openings and medieval history"}) + "\n")
with open(co, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps({"id": "doc1", "text": secret}) + "\n")
    f.write(json.dumps({"id": "doc2", "text": "Unrelated corpus document about pottery"}) + "\n")

r = subprocess.run([sys.executable, os.path.join(HERE, "tools", "contamination.py"),
                    "--eval", ev, "--corpus", co], capture_output=True, text=True, timeout=300)
out = json.loads(r.stdout)
assert out["verdict"] == "未通过", out
assert out["contaminated_items"] == 1, out
print("selftest OK:", json.dumps({"contaminated": out["contaminated_items"]}))
