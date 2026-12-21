#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OTAK SKILL — alat wajib-baca-ulang skill untuk Muse.

Ide: ingatan bukan bukti baca. Setiap job baru, Muse harus membaca ulang PENUH
skill yang relevan lewat alat ini, dan `gate` menolak mulai kerja sebelum semua
bagian terbaca pada versi file yang sekarang. Bacaan job lama tidak dihitung.

Perintah (python3 brain.py [--home DIR] <perintah>):
  job "<ringkasan permintaan>"   mulai job baru: tampilkan SEMUA skill + pilih yang wajib dibaca
  route "<teks>"                 sama, tanpa mengubah state
  read NAMA [--part N|--all]     baca skill per bagian (tercatat); --extras / --extra FILE untuk file pendukung
  gate                           cek semua skill wajib sudah terbaca penuh (exit 0 = lulus)
  add NAMA...                    tambah skill wajib di tengah job (domain baru)
  reread [--all | NAMA...]       tandai wajib baca ulang (setelah konteks diringkas / merasa lupa)
  checkpoint [--note T]          cek file berubah + tampilkan aturan keras tiap skill wajib
  finish                         penutup job: aturan untuk cek hasil + baris bukti baca
  rules NAMA [--max N]           tampilkan baris aturan keras sebuah skill
  outline NAMA                   daftar heading + nomor bagian
  sweep [next|status|reset] [--n K]   sapuan penuh SEMUA skill, bertahap
  session [--new]                awal sesi: status, skill berubah, sapuan jatuh tempo
  status                         ringkasan keadaan
  index                          indeks ulang + laporan skill baru/berubah/hilang
  list [--kind topic|skill]      daftar semua skill
  health [--n K] [--all]         v4 L3: skor kesehatan skill dari sinyal nyata + umur file
  matrix [--n K]                 v4 L5: pasangan skill yang paling sering wajib bersama
  gaps [--n K]                   v4 L6: kandidat celah (lama tak tersentuh, sering gagal gate, berubah)
  recommend [--n K]              v4 L7: rekomendasi perbaikan heuristik berbasis sinyal
  cache [status|clear]           v4 L1: status cache indeks (mtime+hash) / kosongkan cache

Upgrade v4 (2026-12-21): L1 cache indeks + scan paralel, L2 signal tracking
(.skill-brain/signals.json), L3 health, L4 routing semantik TF-IDF, L5 matrix,
L6 gaps, L7 recommend (heuristik terukur, bukan ML). Cache TIDAK pernah
memalsukan bacaan: read tetap mengeluarkan isi skill penuh ke konteks.

Data: ~/workspace/.skill-brain/{registry.json,ledger.json}. Hanya membaca file
skill yang terdaftar; tidak menjalankan apa pun dari dalam skill.
Env: MUSE_HOME (home lain), BRAIN_CHUNK (ukuran bagian, default 16000 karakter).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # pragma: no cover
    pass

SELF = Path(__file__).resolve()
SKILL_DIR = SELF.parent.parent
DATA_REL = "workspace/.skill-brain"
CHUNK = max(500, int(os.environ.get("BRAIN_CHUNK", "16000") or 16000))
T_WAJIB = 4.0
T_MAYBE = 2.0
T_SAFE = 3.0
MAX_WAJIB = 8
MAX_MAYBE = 6
SWEEP_DUE = 24 * 3600
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}

STOP = set(
    "yang dan di ke dari untuk dengan ini itu atau pada ada akan saya aku kamu kita mau bikin buat "
    "buatkan bikinin tolong dong ya nih sih lah deh kok the a an of to in for and or on with is are "
    "be it this that you your i me my please can could would just some any".split()
)
SHORT_OK = {"ai", "ui", "ux", "3d", "js", "vr", "ar", "hr", "qr", "tv", "pr"}


# ---------------------------------------------------------------- util
def die(msg: str, code: int = 2):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def pop_home(argv):
    home, out, i = None, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--home" and i + 1 < len(argv):
            home = argv[i + 1]
            i += 2
            continue
        if a.startswith("--home="):
            home = a.split("=", 1)[1]
            i += 1
            continue
        out.append(a)
        i += 1
    return Path(home or os.environ.get("MUSE_HOME") or Path.home()).expanduser().resolve(), out


def jload(p: Path, default):
    try:
        return json.loads(p.read_text("utf-8"))
    except (OSError, ValueError):
        return default


def jsave(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), "utf-8")
    os.replace(tmp, p)


def now() -> float:
    return time.time()


def ago(t) -> str:
    if not t:
        return "belum pernah"
    d = max(0, now() - t)
    if d < 90:
        return f"{int(d)} detik lalu"
    if d < 5400:
        return f"{int(d // 60)} menit lalu"
    if d < 172800:
        return f"{d / 3600:.1f} jam lalu"
    return f"{d / 86400:.1f} hari lalu"


def ktok(size: int) -> str:
    return f"{size / 3500:.1f}k"


def norm(s: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", s.lower()))


def toks(s: str):
    out = []
    for t in re.findall(r"[a-z0-9]+", s.lower()):
        if t in STOP:
            continue
        if len(t) < 3 and t not in SHORT_OK:
            continue
        out.append(t)
    return out


def fuzzy(tok: str, terms) -> float:
    if tok in terms:
        return 1.0
    if len(tok) >= 6:
        p = tok[:6]
        for t in terms:
            if len(t) >= 6 and t[:6] == p:
                return 0.6
    return 0.0


# ---------------------------------------------------------------- file parsing
def chunk(text: str):
    """Pecah teks jadi bagian ~CHUNK karakter di batas baris. Return [(isi, baris_awal, baris_akhir)]."""
    parts, cur, size, first, last = [], [], 0, 1, 0
    for i, line in enumerate(text.splitlines(keepends=True), 1):
        pieces = [line[k:k + CHUNK] for k in range(0, len(line), CHUNK)] or [line]
        for pc in pieces:
            if cur and size + len(pc) > CHUNK:
                parts.append(("".join(cur), first, last))
                cur, size, first = [], 0, i
            cur.append(pc)
            size += len(pc)
            last = i
    if cur or not parts:
        parts.append(("".join(cur), first, last))
    return parts


def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    fm = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fm


def yaml_desc(path: Path) -> str:
    try:
        lines = path.read_text("utf-8").splitlines()
    except OSError:
        return ""
    for i, line in enumerate(lines):
        m = re.match(r"^description:\s*(.*)$", line)
        if not m:
            continue
        v = m.group(1).strip()
        if v in (">", "|", ">-", "|-"):
            buf = []
            for nxt in lines[i + 1:]:
                if nxt.startswith((" ", "\t")):
                    buf.append(nxt.strip())
                else:
                    break
            return " ".join(buf)
        if v.startswith('"'):
            try:
                return json.loads(v)
            except ValueError:
                return v.strip('"')
        return v.strip("'")
    return ""


def parse_index_desc(home: Path) -> dict:
    p = home / "workspace" / "all-skills-active.md"
    res = {}
    try:
        text = p.read_text("utf-8", errors="replace")
    except OSError:
        return res
    for m in re.finditer(r"^- `~/([^`]+)`(?: \(\d+ B\))?(?: — (.+))?$", text, re.M):
        res[m.group(1)] = (m.group(2) or "").strip()
    return res


def clean(s: str, n: int = 400) -> str:
    return " ".join(str(s).split())[:n]


# ---------------------------------------------------------------- v4 L1: cache indeks
CACHE_STATS = {"hit": 0, "miss": 0}

def _cache_path(home: Path) -> Path:
    return data_dir(home) / "cache.json"

def _load_cache(home: Path) -> dict:
    c = jload(_cache_path(home), {})
    if c.get("schema") != 1 or not isinstance(c.get("files"), dict):
        return {"schema": 1, "files": {}}
    return c

def scan(home: Path) -> dict:
    """Indeks semua skill. v4 L1: hasil parse per file di-cache di
    .skill-brain/cache.json, divalidasi mtime_ns+size (hash sha tetap
    disimpan dan dipakai gate). Scan file diparalelkan. Cache hanya
    mempercepat indeks/routing; read tetap mencetak isi skill penuh."""
    idxdesc = parse_index_desc(home)
    cache = _load_cache(home)
    files_cache = cache["files"]
    tasks = []  # (kind, name, path)

    def queue(kind, name, path):
        if path.is_file():
            tasks.append((kind, name, path))

    queue("index", "index", home / "workspace" / "all-skills-active.md")
    tdir = home / "memory" / "topics"
    if tdir.is_dir():
        for p in sorted(tdir.glob("*.md")):
            queue("topic", p.stem, p)
    cdir = home / "workspace" / "custom-skills"
    if cdir.is_dir():
        for d in sorted(cdir.iterdir()):
            if d.is_dir() and (d / "SKILL.md").is_file():
                queue("skill", d.name, d / "SKILL.md")

    def parse_one(task):
        kind, name, path = task
        rel = path.relative_to(home).as_posix()
        try:
            st = path.stat()
        except OSError:
            return None
        hit = files_cache.get(rel)
        if hit and hit.get("mtime_ns") == st.st_mtime_ns and hit.get("size") == st.st_size \
                and hit.get("kind") == kind and hit.get("name") == name:
            CACHE_STATS["hit"] += 1
            entry = dict(hit["entry"])
            # deskripsi dari indeks bisa berubah tanpa file skill berubah
            if idxdesc.get(rel):
                entry["desc"] = clean(idxdesc[rel])
            return rel, entry, None
        CACHE_STATS["miss"] += 1
        data = path.read_bytes()
        text = data.decode("utf-8", errors="replace")
        fm = frontmatter(text)
        desc = idxdesc.get(rel, "") or fm.get("description", "")
        if kind == "skill" and not desc:
            desc = yaml_desc(path.parent / "skill.yaml")
        if not desc:
            for line in text.splitlines():
                t = line.strip()
                if t and not t.startswith(("#", "<!--", "---", "|", ">", "`")):
                    desc = t
                    break
        heads = [h.strip() for h in re.findall(r"^#{1,3}\s+(.+)$", text, re.M)][:80]
        extras = []
        if kind == "skill":
            d = path.parent
            extras = sorted(
                q.relative_to(d).as_posix()
                for q in d.rglob("*.md")
                if q.name != "SKILL.md" and not any(x in SKIP_DIRS for x in q.parts)
            )[:300]
        eid = "index" if kind == "index" else f"{kind}:{name}"
        entry = {
            "id": eid, "kind": kind, "name": name, "path": rel,
            "sha": hashlib.sha256(data).hexdigest(), "size": len(data),
            "lines": text.count("\n") + (1 if text and not text.endswith("\n") else 0),
            "parts": len(chunk(text)), "desc": clean(desc), "headings": heads, "extras": extras,
            "mtime": st.st_mtime,
        }
        rec = {"mtime_ns": st.st_mtime_ns, "size": st.st_size, "kind": kind,
               "name": name, "entry": entry}
        return rel, entry, rec

    reg, dirty = {}, False
    with ThreadPoolExecutor(max_workers=min(8, max(1, len(tasks)))) as ex:
        for res in ex.map(parse_one, tasks):
            if res is None:
                continue
            rel, entry, rec = res
            reg[entry["id"]] = entry
            if rec is not None:
                files_cache[rel] = rec
                dirty = True
    live = {t[2].relative_to(home).as_posix() for t in tasks}
    for rel in list(files_cache):
        if rel not in live:
            del files_cache[rel]
            dirty = True
    if dirty:
        try:
            jsave(_cache_path(home), cache)
        except OSError:
            pass
    return reg


def canonical(reg: dict) -> list:
    """Satu entri per isi unik (sha). Utamakan skill daripada topic."""
    best = {}
    for e in reg.values():
        cur = best.get(e["sha"])
        rank = {"skill": 0, "topic": 1, "index": 2}[e["kind"]]
        if cur is None or rank < {"skill": 0, "topic": 1, "index": 2}[cur["kind"]]:
            best[e["sha"]] = e
    return sorted(best.values(), key=lambda e: (e["kind"] != "index", e["kind"], e["name"]))


def same_sha_ids(reg: dict, e: dict) -> list:
    return [x["id"] for x in reg.values() if x["sha"] == e["sha"]]


def resolve(reg: dict, name: str) -> dict:
    n = name.strip().lower().strip("`")
    if n in reg:
        return reg[n]
    nn = n.replace("_", "-")
    cands = [e for e in reg.values() if e["name"].lower().replace("_", "-") == nn]
    if not cands:
        cands = [e for e in reg.values() if nn in e["name"].lower().replace("_", "-")]
    uniq = {}
    for e in cands:
        uniq.setdefault(e["sha"], e)
        if e["kind"] == "skill":
            uniq[e["sha"]] = e
    cands = list(uniq.values())
    if len(cands) == 1:
        return cands[0]
    if not cands:
        die(f"skill '{name}' tidak ditemukan. Lihat daftar: brain.py list")
    die(f"nama '{name}' ambigu: " + ", ".join(e["id"] for e in cands) + ". Pakai nama lengkap.")


# ---------------------------------------------------------------- state
def data_dir(home: Path) -> Path:
    return home / DATA_REL


def load_ledger(home: Path) -> dict:
    led = jload(data_dir(home) / "ledger.json", {})
    led.setdefault("schema", 1)
    led.setdefault("session", None)
    led.setdefault("job_counter", 0)
    led.setdefault("job", None)
    led.setdefault("history", [])
    led.setdefault("last_read", {})
    led.setdefault("sweep", None)
    led.setdefault("sweep_last_full", None)
    return led


def save_ledger(home: Path, led: dict):
    led["history"] = led["history"][-100:]
    jsave(data_dir(home) / "ledger.json", led)


def save_registry(home: Path, reg: dict):
    """Tulis snapshot hanya kalau isinya berubah (hindari churn di disk)."""
    p = data_dir(home) / "registry.json"
    if jload(p, {}).get("entries") == reg:
        return
    jsave(p, {"schema": 1, "built": now(), "entries": reg})


def load_triggers() -> dict:
    return jload(SKILL_DIR / "triggers.json", {})


# ---------------------------------------------------------------- routing
def score_entry(e, qtoks, qnorm, trig, explicit_only):
    name = e["name"]
    s, why = 0.0, []
    nm = norm(name.replace("_", " ").replace("-", " "))
    if nm and f" {nm} " in f" {qnorm} ":
        s += 10
        why.append("nama disebut")
    for ph in trig.get(name, []):
        pn = norm(ph)
        if pn and f" {pn} " in f" {qnorm} ":
            s += 4
            why.append(f'frasa "{ph}"')
    if name in explicit_only:
        return s, why
    name_t = set(toks(name.replace("_", " ").replace("-", " ")))
    desc_t = set(toks(e["desc"]))
    trig_t = {t for ph in trig.get(name, []) for t in toks(ph)}
    head_t = {t for h in e["headings"] for t in toks(h)}
    hs, hits = 0.0, []
    for tok, w in qtoks:
        best, kind = 0.0, ""
        for label, terms, wt in (("nama", name_t, 3.0), ("pemicu", trig_t, 2.0), ("deskripsi", desc_t, 1.5)):
            m = fuzzy(tok, terms)
            if m and wt * m > best:
                best, kind = wt * m, label
        if best:
            s += best * w
            hits.append(f"{kind}:{tok}")
        m = fuzzy(tok, head_t)
        if m:
            hs += 0.4 * m * w
    s += min(hs, 3.0)
    if hits:
        why.append(", ".join(hits[:6]))
    return s, why



# ---------------------------------------------------------------- v4 L4: routing semantik TF-IDF
def semantic_scores(reg: dict, qtoks, trig) -> dict:
    """Cosine TF-IDF (stdlib murni) antara teks job dan dokumen skill
    (nama+deskripsi+heading+pemicu). Pelengkap skor kata kunci, bukan
    pengganti; tanpa embedding/API luar."""
    docs = {}
    for e in canonical(reg):
        if e["kind"] == "index" or e["name"] == "skill-brain":
            continue
        text = " ".join([e["name"].replace("_", " ").replace("-", " ")] * 3 +
                        [e["desc"]] * 2 + e["headings"] + trig.get(e["name"], []))
        docs[e["id"]] = Counter(toks(text))
    if not docs or not qtoks:
        return {}
    df = Counter()
    for c in docs.values():
        df.update(c.keys())
    n = len(docs)
    idf = {t: math.log((n + 1) / (df[t] + 1)) + 1.0 for t in df}
    q = Counter()
    for t, w in qtoks:
        q[t] += w
    qv = {t: c * idf.get(t, math.log(n + 1) + 1.0) for t, c in q.items()}
    qn = math.sqrt(sum(v * v for v in qv.values())) or 1.0
    out = {}
    for eid, c in docs.items():
        dot = sum(qv[t] * (1 + math.log(c[t])) * idf[t] for t in qv if t in c)
        if dot <= 0:
            continue
        dn = math.sqrt(sum(((1 + math.log(v)) * idf[t]) ** 2 for t, v in c.items())) or 1.0
        out[eid] = dot / (qn * dn)
    return out


def route(reg: dict, job_text: str, led: dict):
    cfg = load_triggers()
    trig, syn = cfg.get("skills", {}), cfg.get("synonyms", {})
    explicit_only, default = set(cfg.get("explicit_only", [])), cfg.get("default")
    qnorm = norm(job_text)
    base = list(dict.fromkeys(toks(job_text)))
    qtoks, seen = [(t, 1.0) for t in base], set(base)
    for t in base:
        for key, alts in syn.items():
            if t == key or (len(t) >= 6 and len(key) >= 6 and t[:6] == key[:6]):
                for alt in alts:
                    for u in toks(alt):
                        if u not in seen:
                            seen.add(u)
                            qtoks.append((u, 0.8))
    sem = semantic_scores(reg, qtoks, trig)
    scored = []
    for e in canonical(reg):
        if e["kind"] == "index" or e["name"] == "skill-brain":
            continue
        s, why = score_entry(e, qtoks, qnorm, trig, explicit_only)
        cos = sem.get(e["id"], 0.0)
        if cos >= 0.08 and e["name"] not in explicit_only:
            bonus = min(4.5, cos * 9.0)
            s += bonus
            why = why + [f"semantik {cos:.2f} (+{bonus:.1f})"]
        if s > 0:
            scored.append((s, e, why))
    scored.sort(key=lambda x: (-x[0], x[1]["name"]))
    wajib = [x for x in scored if x[0] >= T_WAJIB][:MAX_WAJIB]
    ids = {x[1]["id"] for x in wajib}
    if len(wajib) < 2:  # jaring pengaman: jangan sampai terlewat
        for x in scored[:2]:
            if x[0] >= T_SAFE and x[1]["id"] not in ids:
                wajib.append(x)
                ids.add(x[1]["id"])
    pool = [x for x in scored if x[1]["id"] not in ids and x[0] >= T_MAYBE]
    for x in list(pool):  # skill berubah sejak terakhir dibaca: naikkan jadi wajib
        lr = led["last_read"].get(x[1]["id"])
        if lr and lr.get("sha") != x[1]["sha"]:
            wajib.append((x[0], x[1], x[2] + ["berubah sejak terakhir dibaca"]))
            pool.remove(x)
            ids.add(x[1]["id"])
    if not wajib and default:
        d = [e for e in canonical(reg) if e["name"] == default]
        if d:
            wajib.append((0.0, d[0], ["cadangan: tidak ada skill spesifik yang cocok"]))
    wajib.sort(key=lambda x: -x[0])
    return wajib, pool[:MAX_MAYBE]


def brain_cmd() -> str:
    return f"python3 {SELF}"


# ---------------------------------------------------------------- tampilan
def print_roster(reg, led):
    canon = [e for e in canonical(reg) if e["kind"] != "index"]
    topics = [e for e in canon if e["kind"] == "topic"]
    skills = [e for e in canon if e["kind"] == "skill"]
    print(f"DAFTAR SEMUA SKILL AKTIF ({len(canon)}): baca sekilas, jangan dilewati")
    for title, group in (("TOPIC", topics), ("CUSTOM + BAWAAN", skills)):
        print(f"\n{title} ({len(group)})")
        for e in group:
            lr = led["last_read"].get(e["id"])
            flag = " [BERUBAH]" if lr and lr.get("sha") != e["sha"] else ""
            print(f"- {e['name']} (~{ktok(e['size'])} tok){flag} — {e['desc'][:80]}")


def print_route(wajib, maybe, reg, led):
    print(f"WAJIB BACA PENUH ({len(wajib)}):")
    if not wajib:
        print("  (tidak ada yang cocok; pakai `list` untuk memilih manual lalu `add`)")
    for i, (s, e, why) in enumerate(wajib, 1):
        print(f"{i:>2}. {e['name']}  [{e['kind']}] skor {s:.1f} · ~{ktok(e['size'])} tok · {e['parts']} bagian")
        if why:
            print(f"    alasan: {'; '.join(why)}")
        print(f"    -> brain.py read {e['name']}")
    if maybe:
        print("\nMUNGKIN RELEVAN (tinjau; kalau ya, `add NAMA` lalu baca penuh):")
        for s, e, why in maybe:
            print(f"  - {e['name']} (skor {s:.1f}) — {e['desc'][:70]}")


def rules_for(text: str, n: int):
    up = re.compile(r"\b(WAJIB|MUTLAK|DILARANG|HARUS|JANGAN|TIDAK BOLEH|TANPA KECUALI|NEVER|MUST|ALWAYS|FORBIDDEN|REQUIRED|DO NOT|MAX FULL)\b")
    low = re.compile(r"\b(wajib|mutlak|dilarang|harus|jangan|tidak boleh|tanpa kecuali|never|must|always|forbidden|required|do not)\b", re.I)
    head_rule = re.compile(r"ATURAN|MUTLAK|WAJIB|RULE|SYARAT|LARANGAN|BATAS|NON-NEGOTIABLE", re.I)
    seen, strong, weak, in_code, window = set(), [], [], False, 0
    for line in text.splitlines():
        st = line.strip()
        if st.startswith("```"):
            in_code = not in_code
            continue
        if in_code or len(st) < 8:
            continue
        if st.startswith("#"):
            window = 12 if head_rule.search(st) else 0
            continue
        if st.startswith(("|", "<!--", "---")):
            continue
        s = re.sub(r"^[-*>\d.)\s]+", "", st).replace("**", "").replace("`", "")[:220]
        key = s.lower()[:80]
        if key in seen or len(s) < 8:
            continue
        if up.search(s) or window > 0:
            strong.append(s)
            seen.add(key)
            window -= 1 if window > 0 else 0
        elif low.search(s):
            weak.append(s)
            seen.add(key)
    return (strong + weak)[:n]


def entry_text(home: Path, e: dict) -> str:
    return (home / e["path"]).read_text("utf-8", errors="replace")


def needed_ids(job: dict) -> list:
    return list(dict.fromkeys(job["required"] + job["extra"]))


def gate_rows(reg, job):
    rows, ok = [], True
    for eid in needed_ids(job):
        e = reg.get(eid)
        if not e:
            rows.append((eid, "HILANG", "skill sudah tidak ada")); ok = False
            continue
        r = job["reads"].get(eid)
        if not r or not r.get("done"):
            rows.append((e["name"], "BELUM", f"0/{e['parts']} bagian -> read {e['name']}")); ok = False
        elif r["sha"] != e["sha"]:
            rows.append((e["name"], "BERUBAH", f"file berubah setelah dibaca -> reread {e['name']}")); ok = False
        elif len(set(r["done"])) < e["parts"]:
            nxt = min(set(range(1, e["parts"] + 1)) - set(r["done"]))
            rows.append((e["name"], "SEBAGIAN", f"{len(set(r['done']))}/{e['parts']} bagian -> read {e['name']} --part {nxt}")); ok = False
        else:
            rows.append((e["name"], "OK", f"{e['parts']}/{e['parts']} bagian"))
    return rows, ok


def proof_line(rows) -> str:
    return "Skill dibaca: " + ", ".join(r[0] for r in rows if r[1] == "OK")


def close_job(led, job, note="", home=None):
    if home is not None:
        try:
            record_job_signal(home, led, job)
        except Exception:
            pass  # sinyal tidak boleh menggagalkan job
    led["history"].append({
        "id": job["id"], "text": job["text"][:200], "skills": [x for x in needed_ids(job)],
        "gate_ok": bool(job.get("gate_ok")), "checkpoints": job.get("checkpoints", 0),
        "started": job["started"], "ended": now(), "note": note,
    })


# ---------------------------------------------------------------- perintah
def cmd_route(home, a):
    reg, led = scan(home), load_ledger(home)
    text = " ".join(a.text).strip()
    if not text:
        die('tulis teks: brain.py route "..."')
    wajib, maybe = route(reg, text, led)
    print_route(wajib, maybe, reg, led)


def cmd_job(home, a):
    text = " ".join(a.text).strip()
    if not text:
        die('tulis ringkasan permintaan Juant: brain.py job "..."')
    reg, led = scan(home), load_ledger(home)
    old = led.get("job")
    if old and not old.get("finished"):
        close_job(led, old, "diganti job baru tanpa finish", home)
    led["job_counter"] += 1
    jid = f"j{led['job_counter']:04d}"
    wajib, maybe = route(reg, text, led)
    led["job"] = {
        "id": jid, "text": text, "started": now(), "required": [e["id"] for _, e, _ in wajib],
        "maybe": [e["id"] for _, e, _ in maybe], "extra": [], "reads": {}, "checkpoints": 0, "gate_ok": False,
    }
    if led.get("session"):
        led["session"]["jobs"] = led["session"].get("jobs", 0) + 1
    save_ledger(home, led)
    print(f"=== JOB {jid} — OTAK SKILL ===")
    print(f"Permintaan: {text[:300]}")
    print(f"Alat: {brain_cmd()} <perintah>   (di bawah ditulis singkat: brain.py)\n")
    if not a.no_roster:
        print_roster(reg, led)
        print()
    print_route(wajib, maybe, reg, led)
    print(f"""
KONTRAK JOB {jid}:
 1. Baca PENUH semua skill WAJIB di atas: `brain.py read NAMA` diulang sampai bagian terakhir.
    Bacaan job lama dan ingatan tidak dihitung.
 2. `brain.py gate` harus LULUS sebelum mengerjakan apa pun.
 3. Domain baru muncul di tengah job: `brain.py add NAMA`, lalu baca penuh.
 4. Checkpoint tiap deliverable, tiap ~10 langkah alat, dan setelah konteks diringkas: `brain.py checkpoint`.
    Kalau isi skill sudah tidak ada di konteks: `brain.py reread --all`, lalu baca ulang.
 5. Sebelum jawaban akhir: `brain.py finish`, lalu awali jawaban dengan baris "Skill dibaca: ...".""")


def mark_complete(reg, led, job, e):
    r = job["reads"][e["id"]]
    r["complete"], r["t"] = True, now()
    for oid in same_sha_ids(reg, e):
        led["last_read"][oid] = {"sha": e["sha"], "t": now()}
        if oid != e["id"] and oid in needed_ids(job):
            job["reads"][oid] = dict(r)


def print_part(e, n, total, a_line, b_line, content):
    print(f"[OTAK SKILL] {e['name']} ({e['id']}) — bagian {n}/{total} — baris {a_line}-{b_line} — sha {e['sha'][:8]} — ~{ktok(e['size'])} tok")
    print("-" * 60)
    print(content, end="" if content.endswith("\n") else "\n")
    print("-" * 60)


def cmd_read(home, a):
    reg, led = scan(home), load_ledger(home)
    e = resolve(reg, a.name)
    if a.extras:
        if not e["extras"]:
            print(f"{e['name']}: tidak ada file pendukung (.md).")
        else:
            print(f"File pendukung {e['name']} ({len(e['extras'])}); baca bila SKILL.md menyuruh:")
            for x in e["extras"]:
                print(f"  - {x}")
            print(f"Baca: brain.py read {e['name']} --extra <file> [--part N]")
        return
    if a.extra:
        if a.extra not in e["extras"]:
            die(f"'{a.extra}' bukan file pendukung {e['name']}. Lihat: brain.py read {e['name']} --extras")
        p = (home / e["path"]).parent / a.extra
        parts = chunk(p.read_text("utf-8", errors="replace"))
        n = a.part or 1
        if not 1 <= n <= len(parts):
            die(f"bagian {n} tidak ada (1-{len(parts)})")
        c, x, y = parts[n - 1]
        print(f"[OTAK SKILL] {e['name']}/{a.extra} — bagian {n}/{len(parts)} — baris {x}-{y} (file pendukung, tidak dicatat di gate)")
        print("-" * 60)
        print(c, end="" if c.endswith("\n") else "\n")
        print("-" * 60)
        if n < len(parts):
            print(f"lanjut: brain.py read {e['name']} --extra {a.extra} --part {n + 1}")
        return
    text = entry_text(home, e)
    parts = chunk(text)
    total = len(parts)
    job = led.get("job")
    rd = None
    if job:
        rd = job["reads"].get(e["id"])
        if rd and rd["sha"] != e["sha"]:
            rd = None
        if rd is None:
            rd = {"sha": e["sha"], "total": total, "done": [], "complete": False, "t": now()}
            job["reads"][e["id"]] = rd
        if e["id"] not in needed_ids(job):
            job["extra"].append(e["id"])
    if a.all:
        todo = list(range(1, total + 1))
    elif a.part:
        if not 1 <= a.part <= total:
            die(f"bagian {a.part} tidak ada (1-{total})")
        todo = [a.part]
    else:
        done = set(rd["done"]) if rd else set()
        left = sorted(set(range(1, total + 1)) - done)
        todo = [left[0]] if left else [1]
    for n in todo:
        c, x, y = parts[n - 1]
        print_part(e, n, total, x, y, c)
        if rd is not None and n not in rd["done"]:
            rd["done"].append(n)
    if rd is not None and len(set(rd["done"])) >= total and not rd["complete"]:
        mark_complete(reg, led, job, e)
    last = todo[-1]
    if rd is not None and len(set(rd["done"])) >= total:
        print(f"[OTAK SKILL] {e['name']}: SELESAI dibaca penuh ({total}/{total}) pada job {job['id']}.")
    elif job is None:
        print("(belum ada job aktif: jalankan `brain.py job \"...\"` supaya bacaan tercatat di gate)")
        if last < total:
            print(f"lanjut: brain.py read {e['name']} --part {last + 1}")
    else:
        nxt = min(set(range(1, total + 1)) - set(rd["done"]))
        print(f"lanjut: brain.py read {e['name']} --part {nxt}   ({len(set(rd['done']))}/{total} bagian terbaca)")
    if e["extras"]:
        print(f"File pendukung: {len(e['extras'])} file .md (baca bila SKILL.md menyuruh): brain.py read {e['name']} --extras")
    save_ledger(home, led)


def cmd_gate(home, a):
    reg, led = scan(home), load_ledger(home)
    job = led.get("job")
    if not job:
        print("GATE: tidak ada job aktif. Jalankan: brain.py job \"<ringkasan permintaan>\"")
        sys.exit(2)
    rows, ok = gate_rows(reg, job)
    print(f"GATE job {job['id']}:")
    for name, st, info in rows:
        print(f"  [{st:<8}] {name} — {info}")
    job["gate_ok"] = ok
    save_ledger(home, led)
    if ok:
        print(f"GATE LULUS — boleh mengerjakan job {job['id']}.")
        print(proof_line(rows))
        return
    print("GATE GAGAL — baca yang kurang dulu. Dilarang mengerjakan job sebelum gate lulus.")
    sys.exit(1)


def cmd_add(home, a):
    reg, led = scan(home), load_ledger(home)
    job = led.get("job")
    if not job:
        die('belum ada job aktif: brain.py job "..."')
    for name in a.names:
        e = resolve(reg, name)
        if e["id"] not in needed_ids(job):
            job["extra"].append(e["id"])
        print(f"+ {e['name']} jadi WAJIB ({e['parts']} bagian) -> brain.py read {e['name']}")
    job["gate_ok"] = False
    save_ledger(home, led)


def cmd_reread(home, a):
    reg, led = scan(home), load_ledger(home)
    job = led.get("job")
    if not job:
        die("belum ada job aktif")
    if a.all or not a.names:
        ids = needed_ids(job)
    else:
        ids = [resolve(reg, n)["id"] for n in a.names]
    for eid in ids:
        job["reads"].pop(eid, None)
        e = reg.get(eid)
        print(f"- wajib baca ulang: {e['name'] if e else eid}")
    job["gate_ok"] = False
    save_ledger(home, led)
    print("Baca ulang dengan `brain.py read NAMA`, lalu `brain.py gate`.")


def cmd_rules(home, a):
    reg = scan(home)
    e = resolve(reg, a.name)
    rs = rules_for(entry_text(home, e), a.max)
    print(f"ATURAN KERAS {e['name']} ({len(rs)} baris teratas; ini ringkasan, BUKAN pengganti baca penuh):")
    for r in rs:
        print(f" - {r}")


def cmd_checkpoint(home, a):
    reg, led = scan(home), load_ledger(home)
    job = led.get("job")
    if not job:
        die('belum ada job aktif: brain.py job "..."')
    changed = []
    for eid in needed_ids(job):
        e, r = reg.get(eid), job["reads"].get(eid)
        if e and r and r["sha"] != e["sha"]:
            job["reads"].pop(eid)
            changed.append(e["name"])
    job["checkpoints"] += 1
    if a.note:
        job.setdefault("notes", []).append(a.note[:200])
    rows, ok = gate_rows(reg, job)
    job["gate_ok"] = ok
    save_ledger(home, led)
    print(f"=== CHECKPOINT {job['checkpoints']} — job {job['id']} ===")
    if changed:
        print("SKILL BERUBAH sejak dibaca, wajib baca ulang: " + ", ".join(changed))
    total = 0
    for eid in needed_ids(job):
        e = reg.get(eid)
        if not e:
            continue
        rs = rules_for(entry_text(home, e), 10)
        if not rs or total >= 100:
            continue
        print(f"\n[{e['name']}]")
        for r in rs:
            if total >= 100:
                break
            print(f" - {r}")
            total += 1
    print("\nTanya diri sendiri: apakah yang sedang saya kerjakan melanggar salah satu aturan di atas?")
    print("Isi skill sudah hilang dari konteks (diringkas)? Jalankan `brain.py reread --all`, baca ulang, lalu `brain.py gate`.")
    print("Status gate: " + ("LULUS" if ok else "BELUM LULUS (lihat `brain.py gate`)"))


def cmd_finish(home, a):
    reg, led = scan(home), load_ledger(home)
    job = led.get("job")
    if not job:
        die("belum ada job aktif")
    rows, ok = gate_rows(reg, job)
    print(f"=== FINISH job {job['id']} ===")
    total = 0
    for eid in needed_ids(job):
        e = reg.get(eid)
        if not e:
            continue
        rs = rules_for(entry_text(home, e), 6)
        if rs and total < 60:
            print(f"\n[{e['name']}] cocokkan hasil dengan aturan ini:")
            for r in rs:
                if total >= 60:
                    break
                print(f" - {r}")
                total += 1
    print()
    if ok:
        print(proof_line(rows))
        print("^ awali jawaban akhir dengan baris ini.")
    else:
        bad = [r[0] for r in rows if r[1] != "OK"]
        print("PERINGATAN: gate TIDAK lulus saat finish. Belum terbaca penuh: " + ", ".join(bad))
        print("Jujur ke Juant: sebut skill mana yang belum terbaca penuh, jangan klaim sudah.")
    job["finished"], job["gate_ok"] = now(), ok
    close_job(led, job, "finish", home)
    led["job"] = None
    save_ledger(home, led)


def cmd_outline(home, a):
    reg = scan(home)
    e = resolve(reg, a.name)
    text = entry_text(home, e)
    parts = chunk(text)
    print(f"OUTLINE {e['name']} — {e['lines']} baris, {len(parts)} bagian")
    for i, line in enumerate(text.splitlines(), 1):
        if re.match(r"^#{1,3}\s+", line):
            part = next((n for n, (_, x, y) in enumerate(parts, 1) if x <= i <= y), 1)
            print(f"  L{i:<5} b{part}  {line[:100]}")


def sweep_order(reg):
    return [e["id"] for e in canonical(reg)]


def cmd_sweep(home, a):
    reg, led = scan(home), load_ledger(home)
    act = a.action or "next"
    sw = led.get("sweep")
    if act == "reset":
        led["sweep"] = None
        save_ledger(home, led)
        print("Sapuan di-reset.")
        return
    if act == "status":
        due = (not led["sweep_last_full"]) or now() - led["sweep_last_full"] > SWEEP_DUE
        print(f"Sapuan penuh terakhir: {ago(led['sweep_last_full'])} — {'JATUH TEMPO' if due else 'masih berlaku'} (batas {SWEEP_DUE // 3600} jam)")
        if sw:
            print(f"Sapuan berjalan: skill {sw['i'] + 1}/{len(sw['order'])}, bagian berikutnya {sw['part']}")
        else:
            print("Tidak ada sapuan berjalan. Mulai: brain.py sweep")
        return
    if not sw:
        order = sweep_order(reg)
        tp = sum(reg[i]["parts"] for i in order)
        tt = sum(reg[i]["size"] for i in order)
        sw = led["sweep"] = {"started": now(), "order": order, "i": 0, "part": 1, "shas": {}}
        print(f"SAPUAN PENUH dimulai: {len(order)} skill, {tp} bagian, ~{tt / 3500:.0f}k token. Ulangi `brain.py sweep` sampai selesai.\n")
    printed = 0
    while sw["i"] < len(sw["order"]) and printed < max(1, a.n):
        eid = sw["order"][sw["i"]]
        e = reg.get(eid)
        if not e:
            sw["i"] += 1
            sw["part"] = 1
            continue
        if sw["shas"].get(eid) not in (None, e["sha"]):
            sw["part"] = 1
            print(f"(catatan: {e['name']} berubah di tengah sapuan, dibaca ulang dari bagian 1)")
        sw["shas"][eid] = e["sha"]
        parts = chunk(entry_text(home, e))
        n = sw["part"]
        c, x, y = parts[n - 1]
        print(f"[SAPUAN {sw['i'] + 1}/{len(sw['order'])}]")
        print_part(e, n, len(parts), x, y, c)
        printed += 1
        if n >= len(parts):
            led["last_read"][eid] = {"sha": e["sha"], "t": now()}
            sw["i"] += 1
            sw["part"] = 1
        else:
            sw["part"] = n + 1
    if sw["i"] >= len(sw["order"]):
        led["sweep_last_full"] = now()
        led["sweep"] = None
        print(f"SAPUAN PENUH SELESAI: {len(sw['order'])} skill terbaca semua. Dicatat sekarang.")
    else:
        left = sum(reg[i]["parts"] for i in sw["order"][sw["i"]:] if i in reg) - (sw["part"] - 1)
        print(f"Sisa sekitar {left} bagian. Lanjut: brain.py sweep   (atau --n 3 untuk 3 bagian sekali jalan)")
    save_ledger(home, led)


def changed_since_read(reg, led):
    out = []
    for e in canonical(reg):
        lr = led["last_read"].get(e["id"])
        if lr and lr.get("sha") != e["sha"]:
            out.append(e["name"])
    return out


def cmd_session(home, a):
    reg, led = scan(home), load_ledger(home)
    if a.new or not led.get("session"):
        led["session"] = {"id": "s" + datetime.now().strftime("%Y%m%d-%H%M%S"), "started": now(), "jobs": 0}
    old = jload(data_dir(home) / "registry.json", {}).get("entries", {})
    save_registry(home, reg)
    save_ledger(home, led)
    canon = [e for e in canonical(reg) if e["kind"] != "index"]
    due = (not led["sweep_last_full"]) or now() - led["sweep_last_full"] > SWEEP_DUE
    ch = changed_since_read(reg, led)
    print(f"=== SESI {led['session']['id']} — OTAK SKILL ===")
    print(f"Skill terindeks: {len(canon)} unik ({len([e for e in canon if e['kind'] == 'topic'])} topic, {len([e for e in canon if e['kind'] == 'skill'])} custom+bawaan)")
    if old:
        new = [e["name"] for i, e in reg.items() if i not in old]
        mod = [e["name"] for i, e in reg.items() if i in old and old[i]["sha"] != e["sha"]]
        if new or mod:
            print(f"Sejak indeks terakhir: baru {new or '-'}, berubah {mod or '-'}")
    if ch:
        print("Berubah sejak terakhir kamu baca (wajib baca penuh saat dipakai): " + ", ".join(ch))
    print(f"Sapuan penuh terakhir: {ago(led['sweep_last_full'])} -> " + ("JATUH TEMPO: jalankan `brain.py sweep` sampai SELESAI" if due else "masih berlaku"))
    print("\nIngat: tiap pesan Juant yang minta kerja/jawaban = job baru -> `brain.py job \"...\"` -> baca penuh -> `gate` -> kerja -> `finish`.")


def cmd_status(home, a):
    reg, led = scan(home), load_ledger(home)
    job = led.get("job")
    canon = [e for e in canonical(reg) if e["kind"] != "index"]
    print(f"Skill unik: {len(canon)} | job selesai tercatat: {len(led['history'])} | sapuan penuh: {ago(led['sweep_last_full'])}")
    if job:
        rows, ok = gate_rows(reg, job)
        print(f"Job aktif {job['id']}: gate {'LULUS' if ok else 'BELUM LULUS'} ({sum(1 for r in rows if r[1] == 'OK')}/{len(rows)} skill wajib terbaca) — {job['text'][:80]}")
    else:
        print("Tidak ada job aktif.")
    ch = changed_since_read(reg, led)
    if ch:
        print("Berubah sejak terakhir dibaca: " + ", ".join(ch))


def cmd_index(home, a):
    reg = scan(home)
    old = jload(data_dir(home) / "registry.json", {}).get("entries", {})
    save_registry(home, reg)
    led = load_ledger(home)
    save_ledger(home, led)
    canon = [e for e in canonical(reg) if e["kind"] != "index"]
    print(f"Otak skill: {len(canon)} skill unik terindeks ({len(reg)} entri; entri kembar isi dihitung satu).")
    print(f"Cache indeks v4: {CACHE_STATS['hit']} hit, {CACHE_STATS['miss']} miss (validasi mtime+size, sha tetap dicatat).")
    if old:
        new = [e["name"] for i, e in reg.items() if i not in old]
        mod = [e["name"] for i, e in reg.items() if i in old and old[i]["sha"] != e["sha"]]
        gone = [old[i]["name"] for i in old if i not in reg]
        print(f"Baru: {new or '-'} | Berubah: {mod or '-'} | Hilang: {gone or '-'}")


def cmd_list(home, a):
    reg, led = scan(home), load_ledger(home)
    if a.kind:
        reg = {k: v for k, v in reg.items() if v["kind"] == a.kind}
    print_roster(reg, led)


# ---------------------------------------------------------------- v4 L2: signal tracking
def _signals_path(home: Path) -> Path:
    return data_dir(home) / "signals.json"

def load_signals(home: Path, led=None) -> dict:
    sig = jload(_signals_path(home), {})
    if sig.get("schema") != 1:
        sig = {"schema": 1, "skills": {}, "pairs": {}, "jobs_recorded": 0, "backfilled": False}
    if not sig.get("backfilled") and led is not None:
        # backfill sekali dari riwayat job yang sudah tercatat di ledger lama
        for h in led.get("history", []):
            _apply_job_signal(sig, h.get("skills", []), bool(h.get("gate_ok")), h.get("ended"))
        sig["backfilled"] = True
        try:
            jsave(_signals_path(home), sig)
        except OSError:
            pass
    return sig

def _apply_job_signal(sig, skill_ids, gate_ok, when):
    ids = list(dict.fromkeys(skill_ids))
    sig["jobs_recorded"] = sig.get("jobs_recorded", 0) + 1
    for eid in ids:
        st = sig["skills"].setdefault(eid, {"jobs": 0, "gate_ok": 0, "gate_fail": 0, "last_job": None})
        st["jobs"] += 1
        st["gate_ok" if gate_ok else "gate_fail"] += 1
        if when:
            st["last_job"] = max(st.get("last_job") or 0, when)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            key = "|".join(sorted((ids[i], ids[j])))
            sig["pairs"][key] = sig["pairs"].get(key, 0) + 1

def record_job_signal(home: Path, led, job):
    sig = load_signals(home, led)
    _apply_job_signal(sig, needed_ids(job), bool(job.get("gate_ok")), now())
    jsave(_signals_path(home), sig)

# ---------------------------------------------------------------- v4 L3: health dashboard
def health_rows(home: Path, reg, led):
    sig = load_signals(home, led)
    rows = []
    for e in canonical(reg):
        if e["kind"] == "index":
            continue
        st = sig["skills"].get(e["id"], {})
        jobs = st.get("jobs", 0)
        gate_total = st.get("gate_ok", 0) + st.get("gate_fail", 0)
        gate_rate = (st.get("gate_ok", 0) / gate_total) if gate_total else None
        lr = led["last_read"].get(e["id"])
        changed = bool(lr and lr.get("sha") != e["sha"])
        mtime = e.get("mtime")
        if not mtime:
            try:
                mtime = (home / e["path"]).stat().st_mtime
            except OSError:
                mtime = None
        age_days = (now() - mtime) / 86400 if mtime else 999
        # skor 0-100 dari komponen terukur; bobot dinyatakan terbuka
        recency = 1.0 if age_days < 7 else 0.7 if age_days < 28 else 0.45 if age_days < 84 else 0.25
        usage = min(1.0, jobs / 8) if jobs else 0.15
        gate = gate_rate if gate_rate is not None else 0.6
        fresh = 0.3 if changed else 1.0
        burden = 1.0 if e["parts"] <= 2 else 0.8 if e["parts"] <= 4 else 0.6
        score = round(100 * (0.25 * recency + 0.30 * usage + 0.25 * gate + 0.10 * fresh + 0.10 * burden))
        rows.append({"e": e, "score": score, "jobs": jobs, "gate_rate": gate_rate,
                     "changed": changed, "age_days": age_days, "last_job": st.get("last_job")})
    rows.sort(key=lambda r: (r["score"], r["e"]["name"]))
    return rows, sig

def cmd_health(home, a):
    reg, led = scan(home), load_ledger(home)
    rows, sig = health_rows(home, reg, led)
    avg = sum(r["score"] for r in rows) / max(1, len(rows))
    print(f"HEALTH DASHBOARD v4 — {len(rows)} skill, rata-rata skor {avg:.1f}/100, "
          f"{sig.get('jobs_recorded', 0)} job tercatat di sinyal.")
    print("Skor = 25% umur file + 30% pemakaian job + 25% lulus gate + 10% tidak berubah + 10% beban bagian.")
    show = rows if a.all else rows[:a.n]
    print(f"\n{'SKILL':<38} {'SKOR':>4} {'JOB':>4} {'GATE':>6} {'UMUR':>8}  CATATAN")
    for r in show:
        gate = f"{r['gate_rate']:.0%}" if r["gate_rate"] is not None else "-"
        note = "BERUBAH sejak dibaca" if r["changed"] else ("belum pernah wajib" if not r["jobs"] else "")
        print(f"{r['e']['name'][:38]:<38} {r['score']:>4} {r['jobs']:>4} {gate:>6} {r['age_days']:>6.0f}h  {note}")
    if not a.all and len(rows) > a.n:
        print(f"... {len(rows) - a.n} skill lain lebih sehat (lihat semua: brain.py health --all)")

# ---------------------------------------------------------------- v4 L5: interaction matrix
def cmd_matrix(home, a):
    reg, led = scan(home), load_ledger(home)
    sig = load_signals(home, led)
    pairs = sorted(sig["pairs"].items(), key=lambda kv: -kv[1])[:a.n]
    print(f"INTERACTION MATRIX v4 — pasangan skill paling sering wajib bersama "
          f"(dari {sig.get('jobs_recorded', 0)} job tercatat):")
    if not pairs:
        print("  (belum ada data pasangan; sinyal terkumpul tiap job selesai)")
    for key, cnt in pairs:
        x, y = key.split("|", 1)
        nx = reg[x]["name"] if x in reg else x
        ny = reg[y]["name"] if y in reg else y
        print(f"  {cnt:>3}x  {nx}  +  {ny}")

# ---------------------------------------------------------------- v4 L6: predictive gaps
def cmd_gaps(home, a):
    reg, led = scan(home), load_ledger(home)
    rows, sig = health_rows(home, reg, led)
    print("PREDICTIVE GAPS v4 — kandidat celah dari sinyal nyata (heuristik, bukan ramalan ML):")
    changed = [r for r in rows if r["changed"]]
    failing = [r for r in rows if r["gate_rate"] is not None and r["gate_rate"] < 0.7 and r["jobs"] >= 2]
    never = [r for r in rows if not r["jobs"]]
    stale = [r for r in rows if r["age_days"] >= 84]
    heavy = [r for r in rows if r["e"]["parts"] >= 5 and r["jobs"] >= 2]
    def show(title, items, fmt):
        print(f"\n{title} ({len(items)}):")
        for r in items[:a.n]:
            print("  - " + fmt(r))
        if not items:
            print("  - tidak ada")
    show("Berubah sejak terakhir dibaca (risiko basi saat dipakai)", changed,
         lambda r: f"{r['e']['name']} — baca penuh saat berikutnya wajib")
    show("Sering gagal gate (routing/beban baca bermasalah)", failing,
         lambda r: f"{r['e']['name']} — lulus gate {r['gate_rate']:.0%} dari {r['jobs']} job")
    show("Beban baca berat dan sering wajib (kandidat dipecah/diringkas)", heavy,
         lambda r: f"{r['e']['name']} — {r['e']['parts']} bagian, {r['jobs']} job")
    show("Belum pernah wajib di job tercatat (routing lemah atau memang jarang relevan)", never,
         lambda r: f"{r['e']['name']} — skor kesehatan {r['score']}")
    show("File tua >=84 hari (periksa masih relevan)", stale,
         lambda r: f"{r['e']['name']} — umur {r['age_days']:.0f} hari")

# ---------------------------------------------------------------- v4 L7: rekomendasi heuristik
def cmd_recommend(home, a):
    reg, led = scan(home), load_ledger(home)
    rows, sig = health_rows(home, reg, led)
    recs = []
    for r in rows:
        name = r["e"]["name"]
        if r["changed"]:
            recs.append((90, f"REREAD {name}: file berubah sejak terakhir dibaca; baca penuh sebelum dipakai lagi."))
        if r["gate_rate"] is not None and r["gate_rate"] < 0.7 and r["jobs"] >= 2:
            recs.append((80, f"REVIEW {name}: lulus gate hanya {r['gate_rate']:.0%}; periksa pemicu routing/ukuran skill."))
        if r["e"]["parts"] >= 5 and r["jobs"] >= 3:
            recs.append((70, f"SPLIT {name}: {r['e']['parts']} bagian dan sering wajib ({r['jobs']} job); pertimbangkan pecah detail ke file pendukung."))
        if not r["jobs"] and r["age_days"] >= 28:
            recs.append((50, f"TRIGGERS {name}: belum pernah wajib dan file berumur {r['age_days']:.0f} hari; tambah frasa pemicu di triggers.json atau arsipkan."))
        if r["score"] < 45 and r["jobs"] >= 2:
            recs.append((60, f"UPDATE {name}: skor kesehatan {r['score']}/100 padahal dipakai {r['jobs']} job."))
    recs.sort(key=lambda x: -x[0])
    print("REKOMENDASI v4 — aturan heuristik berbasis sinyal terukur (bukan ML, tidak mengubah file apa pun):")
    if not recs:
        print("  Tidak ada rekomendasi; sinyal masih bersih/tipis.")
    for prio, text in recs[:a.n]:
        print(f"  [{prio}] {text}")

# ---------------------------------------------------------------- v4 L1: cache command
def cmd_cache(home, a):
    act = a.action or "status"
    p = _cache_path(home)
    if act == "clear":
        try:
            p.unlink()
            print("Cache indeks dikosongkan; scan berikutnya membangun ulang.")
        except OSError:
            print("Cache indeks sudah kosong.")
        return
    reg = scan(home)
    cache = _load_cache(home)
    size = p.stat().st_size if p.is_file() else 0
    print(f"CACHE v4: {len(cache['files'])} file ter-cache ({size} byte) di {p}")
    print(f"Scan terakhir proses ini: {CACHE_STATS['hit']} hit, {CACHE_STATS['miss']} miss dari {len(reg)} entri.")
    print("Validasi: mtime_ns+size per file; sha256 tetap disimpan untuk gate. Read tidak pernah dilayani dari cache.")


def build_parser():
    p = argparse.ArgumentParser(prog="brain.py", description="Otak Skill — wajib baca ulang skill.")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("job", cmd_job), ("route", cmd_route)):
        s = sub.add_parser(name)
        s.add_argument("text", nargs="+")
        if name == "job":
            s.add_argument("--no-roster", action="store_true", help="sembunyikan daftar semua skill")
        s.set_defaults(fn=fn)
    s = sub.add_parser("read")
    s.add_argument("name")
    s.add_argument("--part", type=int)
    s.add_argument("--all", action="store_true")
    s.add_argument("--extras", action="store_true")
    s.add_argument("--extra")
    s.set_defaults(fn=cmd_read)
    s = sub.add_parser("gate"); s.set_defaults(fn=cmd_gate)
    s = sub.add_parser("add"); s.add_argument("names", nargs="+"); s.set_defaults(fn=cmd_add)
    s = sub.add_parser("reread"); s.add_argument("names", nargs="*"); s.add_argument("--all", action="store_true"); s.set_defaults(fn=cmd_reread)
    s = sub.add_parser("checkpoint"); s.add_argument("--note"); s.set_defaults(fn=cmd_checkpoint)
    s = sub.add_parser("finish"); s.set_defaults(fn=cmd_finish)
    s = sub.add_parser("rules"); s.add_argument("name"); s.add_argument("--max", type=int, default=15); s.set_defaults(fn=cmd_rules)
    s = sub.add_parser("outline"); s.add_argument("name"); s.set_defaults(fn=cmd_outline)
    s = sub.add_parser("sweep"); s.add_argument("action", nargs="?", choices=["next", "status", "reset"]); s.add_argument("--n", type=int, default=2); s.set_defaults(fn=cmd_sweep)
    s = sub.add_parser("session"); s.add_argument("--new", action="store_true"); s.set_defaults(fn=cmd_session)
    s = sub.add_parser("status"); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("index"); s.set_defaults(fn=cmd_index)
    s = sub.add_parser("list"); s.add_argument("--kind", choices=["topic", "skill", "index"]); s.set_defaults(fn=cmd_list)
    s = sub.add_parser("health"); s.add_argument("--n", type=int, default=15); s.add_argument("--all", action="store_true"); s.set_defaults(fn=cmd_health)
    s = sub.add_parser("matrix"); s.add_argument("--n", type=int, default=15); s.set_defaults(fn=cmd_matrix)
    s = sub.add_parser("gaps"); s.add_argument("--n", type=int, default=10); s.set_defaults(fn=cmd_gaps)
    s = sub.add_parser("recommend"); s.add_argument("--n", type=int, default=15); s.set_defaults(fn=cmd_recommend)
    s = sub.add_parser("cache"); s.add_argument("action", nargs="?", choices=["status", "clear"]); s.set_defaults(fn=cmd_cache)
    return p


def main(argv=None) -> int:
    home, rest = pop_home(list(sys.argv[1:] if argv is None else argv))
    a = build_parser().parse_args(rest)
    a.fn(home, a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
