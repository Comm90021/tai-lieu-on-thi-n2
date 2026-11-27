import sys, json, pathlib
sys.path.insert(0, r"d:\N2\_xu_ly_nghe\scripts")
sys.dont_write_bytecode = True
import validate_nghe as V

orig_read = pathlib.Path.read_text
fix = {"2011-12": {"4": 11}, "2018-12": {"5": 4}}
ky = sys.argv[1]

def patched(self, *a, **k):
    txt = orig_read(self, *a, **k)
    if self.name == "audit.json" and self.parent.name == ky:
        a_ = json.loads(txt)
        a_["counts"].update({kk: vv for kk, vv in fix[ky].items()})
        return json.dumps(a_, ensure_ascii=False)
    return txt

pathlib.Path.read_text = patched
V.save = lambda p, obj: None  # do not write validation.json
res = V.validate(ky)
print("ERRORS:", res["errors"])
