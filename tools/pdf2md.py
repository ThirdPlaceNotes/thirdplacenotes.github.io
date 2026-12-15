import pymupdf, sys, re

def style(sp):
    f = sp["font"]
    return ("Bold" in f, "Italic" in f)

def lines_of(path):
    d = pymupdf.open(path)
    out = []
    for pno, p in enumerate(d):
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].replace("​", "")]
                txt = "".join(s["text"] for s in spans).replace("​", "")
                if not txt.strip():
                    continue
                if all(s["size"] < 10 or s["font"].startswith("Calibri") for s in spans):
                    continue
                out.append(dict(p=pno, x=l["bbox"][0], y=l["bbox"][1], x1=l["bbox"][2],
                                size=max(s["size"] for s in spans), spans=spans, text=txt))
    return out

def md_inline(spans):
    # merge into runs of (bold, italic, text)
    runs = []
    for s in spans:
        t = s["text"].replace("​", "")
        if not t: continue
        st = style(s)
        if not t.strip() and runs:
            runs[-1][2] += t; continue
        if runs and runs[-1][:2] == list(st):
            runs[-1][2] += t
        else:
            runs.append([st[0], st[1], t])
    res = ""
    for b, i, t in runs:
        lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
        core = t.strip()
        if not core: res += t; continue
        mark = ("**" if b else "") + ("*" if i else "")
        res += lead + mark + core + mark[::-1] + trail
    return res

MARK = re.compile(r"^\s*(•|●|\d+\.)\s*")

def convert(path):
    L = lines_of(path)
    title, meta, blocks = [], [], []
    cur = None  # current block dict(kind, text)
    in_works = False
    prev = None
    def flush():
        nonlocal cur
        if cur: blocks.append(cur)
        cur = None
    def join(a, b):
        if not a: return b
        if a.endswith(" "): return a + b
        if in_works:
            last = a.split()[-1] if a.split() else ""
            # a URL broken across lines joins with no space
            if ("/" in last or last.startswith("www.")) and not last.endswith((".", ",")):
                return a + b
            if last.endswith("-") and "/" in last:
                return a + b
        return a + " " + b
    for ln in L:
        txt = ln["text"].strip()
        if ln["size"] > 20:
            if not blocks and not meta and cur is None:
                title.append(txt); prev = ln; continue
            if cur is None and blocks and blocks[-1]["kind"] == "h2" and prev is not None and prev["size"] > 20 and ln["p"] == prev["p"] and ln["y"] - prev["y"] < 60:
                blocks[-1]["text"] += " " + txt; prev = ln; continue
            flush(); blocks.append(dict(kind="h2", text=txt)); prev = ln; continue
        if title and len(meta) < 2 and not blocks and cur is None and all(style(s)[0] for s in ln["spans"] if s["text"].strip()):
            meta.append(txt); prev = ln; continue
        if re.fullmatch(r"works cited", txt, re.I) and ln["x"] > 200:
            flush(); in_works = True; blocks.append(dict(kind="works")); prev = ln; continue
        # spans with list marker removed
        spans = ln["spans"]
        m = MARK.match(ln["text"].replace("​",""))
        new_para = True
        if prev is not None and cur is not None:
            if ln["p"] == prev["p"]:
                new_para = (ln["y"] - prev["y"]) > 26
            else:
                pt = prev["text"].rstrip()
                new_para = prev["x1"] < 460 and pt.endswith((".", ":", "?", "!", "”", '"'))
        if m and ln["x"] > 80:
            flush()
            # strip marker from spans
            rest = []; stripped = False; acc = ""
            for s in spans:
                if not stripped:
                    t = s["text"].replace("​", "")
                    acc += t
                    if MARK.match(acc) and MARK.match(acc).end() <= len(acc) and acc.strip() not in ("",) and (len(acc.strip()) > len(MARK.match(acc).group(0).strip()) or False):
                        cut = MARK.match(acc).end() - (len(acc) - len(t))
                        s = dict(s, text=t[max(cut,0):]); stripped = True
                    else:
                        continue
                rest.append(s)
            kind = "ol" if m.group(1)[0].isdigit() else "ul"
            cur = dict(kind=kind, text=md_inline(rest))
        elif cur is not None and cur["kind"] in ("ul", "ol") and ln["x"] > 100 and not new_para:
            cur["text"] = join(cur["text"], md_inline(spans))
        elif cur is not None and not new_para and cur["kind"] in ("p", "w"):
            cur["text"] = join(cur["text"], md_inline(spans))
        else:
            flush(); cur = dict(kind="w" if in_works else "p", text=md_inline(spans))
        prev = ln
    flush()
    return title, meta, blocks

def to_md(title, meta, blocks):
    out = []
    lastkind = None
    for b in blocks:
        k = b["kind"]
        t = re.sub(r"\*\*(\s*)\*\*", r"\1", b.get("text", "")).strip()
        t = re.sub(r"\s+", " ", t)
        t = re.sub(r"(?<!\*)\*(\s+)\*(?!\*)", r"\1", t)
        if k == "h2": out.append(f"\n## {t}\n")
        elif k == "works": out.append("\n## Works Cited {.works-cited}\n")
        elif k == "ul": out.append(("\n" if lastkind not in ("ul",) else "") + f"- {t}")
        elif k == "ol": out.append(("\n" if lastkind not in ("ol",) else "") + f"1. {t}")
        else: out.append(f"\n{t}")
        lastkind = k
    return "\n".join(out).strip() + "\n"

if __name__ == "__main__":
    t, m, b = convert(sys.argv[1])
    print("TITLE:", t); print("META:", m)
    print(to_md(t, m, b))
