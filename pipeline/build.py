"""Netlify build step: run spaCy + NLTK over the sample and write static JSON.

Owned by pipeline-engineer. Netlify runs ``python pipeline/build.py`` from the
repo root (Python 3.12, dependencies from ``requirements.txt``).

    load -> clean -> spaCy (nlp.pipe) -> NLTK -> aggregate -> write -> validate

Outputs (publish dir ``site/``, all git-ignored, rebuilt on every deploy):
``site/data/*.json`` (validated against ``schemas/``), ``site/patterns/``,
``site/nltk_data.zip``, ``site/py/`` (browser analyzer), ``site/examples/``.
Logs counts and timings only, never posting text (deploy logs may be public).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "pipeline"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import pandas as pd  # noqa: E402
from jsonschema import Draft202012Validator  # noqa: E402

import nlp_nltk as N  # noqa: E402
import nlp_spacy as S  # noqa: E402
from text_cleaning import clean, normalize_location  # noqa: E402

SCHEMA_VERSION = 1
SCHEMAS = ROOT / "schemas"
PATTERNS = ROOT / "patterns"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\(\d{3}\)\s?|\b\d{3}[\s.-])\d{3}[\s.-]\d{4}\b")
DATA_FILES = ("meta", "top_skills", "skill_phrases", "noun_phrases", "companies", "locations",
              "job_titles", "skills_by_title", "required_preferred", "sentiment", "top_words",
              "examples", "eval")
METHODS = {
    "top_skills": "spaCy EntityRuler finds skills; NLTK FreqDist counts postings",
    "skill_phrases": "NLTK bigram/trigram collocations (likelihood ratio)",
    "noun_phrases": "spaCy noun chunks",
    "companies": "spaCy NER (ORG) and the dataset's company column",
    "locations": "spaCy NER (GPE/LOC) and the dataset's location column",
    "job_titles": "spaCy EntityRuler (JOB_TITLE) on the posting title",
    "skills_by_title": "NLTK ConditionalFreqDist over spaCy skills",
    "required_preferred": "spaCy sentence context (lemmas)",
    "sentiment": "NLTK VADER",
    "top_words": "NLTK word_tokenize + stopwords + FreqDist",
}


def log(msg: str) -> None:
    print(f"[build] {msg}", flush=True)


def write_json(path: Path, obj: object) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True,
                               allow_nan=False), encoding="utf-8")


def load_postings(path: Path, limit: int | None) -> list[dict]:
    """Read the gzip CSV, clean descriptions, drop empty and duplicate postings."""
    df = pd.read_csv(path, dtype={"job_id": "string"}, keep_default_na=True)
    if limit:
        df = df.head(limit)
    rows, seen = [], set()
    for rec in df.to_dict("records"):
        text = clean(rec.get("description"))
        title = rec.get("title") if isinstance(rec.get("title"), str) else ""
        key = (title, text)
        if not text or key in seen:
            continue
        seen.add(key)
        company = rec.get("company_name")
        rows.append({"job_id": str(rec.get("job_id")), "title": title, "text": text,
                     "company": company.strip() if isinstance(company, str) and company.strip() else None,
                     "location": normalize_location(rec.get("location"))})
    return rows


def run_nlp(postings: list[dict], nlp, title_nlp, skill_words: set[str]) -> list[dict]:
    employers = {S.normalize_company(p["company"]) for p in postings if p["company"]} - {""}
    """spaCy + NLTK per posting; returns one record per posting."""
    out = []
    items = ((p["text"], i) for i, p in enumerate(postings))
    for doc, i in S.process(nlp, items):
        rec = S.extract(doc, skill_words, employers)
        rec.update(N.posting_nltk(postings[i]["text"]))
        tid = S.title_id(title_nlp, postings[i]["title"]) if postings[i]["title"] else None
        rec["title_id"] = tid or (rec["titles"][0]["id"] if rec["titles"] else None)
        rec["doc"] = doc if i < 3 else None
        out.append(rec)
    return out


def ranked(counter: Counter, n_total: int, limit: int, **extra) -> list[dict]:
    rows = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    return [{"name": k, "n_postings": v, "pct": N.pct(v, n_total), **extra} for k, v in rows]


def city_forms(loc_lists: list[list[str]]) -> dict[str, str]:
    """Map a bare city ("Austin") to its most common "City, ST" form ("Austin, TX")."""
    full = Counter(x for locs in loc_lists for x in locs if "," in x)
    best: dict[str, tuple[int, str]] = {}
    for name, k in full.items():
        city = name.split(",")[0]
        if city not in best or (k, name) > best[city]:
            best[city] = (k, name)
    return {city: name for city, (_, name) in best.items()}


def aggregate(postings: list[dict], recs: list[dict], meta: dict) -> dict:
    n = len(postings)
    skills_meta, titles_meta = meta["skills"], meta["job_titles"]
    skill_sets = [{s["id"] for s in r["skills"]} for r in recs]
    title_counts = Counter(r["title_id"] for r in recs if r["title_id"])
    levels: dict[str, Counter] = defaultdict(Counter)
    for r in recs:
        for s in r["skills"]:
            levels[s["id"]][s["level"]] += 1
    req_pref = []
    for sid, c in sorted(levels.items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))[:30]:
        total = sum(c.values())
        req_pref.append({"id": sid, "name": skills_meta[sid]["name"], "n_mentions": total,
                         "required_pct": N.pct(c["required"], total), "preferred_pct": N.pct(c["preferred"], total),
                         "unspecified_pct": N.pct(c["unspecified"], total)})
    org_df = Counter(o for r in recs for o in set(r["orgs"]))
    employers = {S.normalize_company(p["company"]) for p in postings if p["company"]} - {""}
    real_orgs = S.keep_single_word_orgs(org_df, (p["text"] for p in postings), employers)
    org_df = Counter({k: v for k, v in org_df.items() if k in real_orgs})
    forms = city_forms([r["locations"] for r in recs])
    loc_df = Counter(x for r in recs for x in {forms.get(y, y) for y in r["locations"]})
    col_comp = Counter(p["company"] for p in postings if p["company"])
    col_loc = Counter(p["location"] for p in postings)
    known = {p["pattern"] for p in S.read_patterns(PATTERNS) if isinstance(p["pattern"], str)}
    np_df = Counter(x for r in recs for x in r["noun_phrases"])
    sentences = [s for r in recs for s in r["sentences"]]
    return {
        "top_skills": N.top_skills(skill_sets, skills_meta),
        "job_titles": [{"id": t, "name": titles_meta[t]["name"], "n_postings": k, "pct": N.pct(k, n)}
                       for t, k in sorted(title_counts.items(), key=lambda kv: (-kv[1], kv[0]))],
        "skills_by_title": N.skills_by_title((r["title_id"], s) for r, s in zip(recs, skill_sets) if r["title_id"]),
        "required_preferred": req_pref,
        "companies": ranked(org_df, n, 20, source="ner") + ranked(col_comp, n, 20, source="column"),
        "locations": ranked(loc_df, n, 20, source="ner") + ranked(col_loc, n, 20, source="column"),
        "skill_phrases": N.skill_phrases(sentences, known, companies=list(col_comp)),
        "noun_phrases": [{"phrase": k, "n_postings": v, "pct": N.pct(v, n), "known_skill": k in known}
                         for k, v in sorted(np_df.items(), key=lambda kv: (-kv[1], kv[0]))[:30]],
        "top_words": N.top_words([r["words"] for r in recs]),
        "sentiment": N.sentiment_summary([r["sentiment"] for r in recs], [r["title_id"] or "unknown" for r in recs]),
        "_measures": N.measure_comparison(sentences, known=known, companies=list(col_comp)),
        "_n_untitled": n - sum(title_counts.values()),
    }


def write_examples(out: Path, postings: list[dict], recs: list[dict]) -> list[dict]:
    ex_dir = out / "examples"
    ex_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, (p, r) in enumerate(zip(postings, recs)):
        if r["doc"] is None:
            continue
        name = f"example-{i + 1}.html"
        (ex_dir / name).write_text(S.render_example(r["doc"], p["title"]), encoding="utf-8")
        rows.append({"file": f"examples/{name}", "title": p["title"], "n_skills": len(r["skills"]),
                     "n_entities": len(r["doc"].ents)})
    return rows


def copy_assets(out: Path) -> None:
    """Everything the browser needs must live in the publish dir."""
    pat = out / "patterns"
    pat.mkdir(parents=True, exist_ok=True)
    for name in ("skills.jsonl", "job_titles.jsonl", "skill_meta.json"):
        shutil.copyfile(PATTERNS / name, pat / name)
    py = out / "py"
    py.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "analyzer" / "analyzer.py", py / "analyzer.py")
    shutil.copyfile(ROOT / "pipeline" / "text_cleaning.py", py / "text_cleaning.py")
    with zipfile.ZipFile(out / "nltk_data.zip", "w", zipfile.ZIP_STORED) as zf:
        for f in sorted((ROOT / "nltk_data").rglob("*.zip")):
            info = zipfile.ZipInfo(f.relative_to(ROOT / "nltk_data").as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            zf.writestr(info, f.read_bytes())


def run_eval(nlp, meta: dict, agg: dict) -> dict:
    """eval-analyst's module (eval/evaluate.py), loaded by path."""
    spec = importlib.util.spec_from_file_location("project_eval", ROOT / "eval" / "evaluate.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.evaluate(nlp, PATTERNS, meta, agg["skill_phrases"], agg["_measures"])


def validate(data_dir: Path) -> list[str]:
    errors = []
    for name in DATA_FILES:
        schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        inst = json.loads((data_dir / f"{name}.json").read_text(encoding="utf-8"))
        errors += [f"{name}.json: {e.message} at {list(e.path)}" for e in Draft202012Validator(schema).iter_errors(inst)]
    for f in sorted(data_dir.glob("*.json")):
        text = f.read_text(encoding="utf-8")
        if EMAIL_RE.search(text) or PHONE_RE.search(text):
            errors.append(f"{f.name}: contains an email address or phone number")
    return errors


def sample_info(input_path: Path) -> dict:
    info_path = input_path.parent / "sample_info.json"
    if info_path.exists():
        return json.loads(info_path.read_text(encoding="utf-8"))
    return {"kind": "unknown", "label": "Unknown sample", "note": "data/sample_info.json missing"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build site/data from the postings sample")
    ap.add_argument("--input", type=Path, default=ROOT / "data" / "postings_sample.csv.gz")
    ap.add_argument("--out", type=Path, default=ROOT / "site")
    ap.add_argument("--limit", type=int, default=None, help="only the first N postings (tests)")
    args = ap.parse_args(argv)
    t0 = time.perf_counter()
    data_dir = args.out / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    postings = load_postings(args.input, args.limit)
    if not postings:
        raise SystemExit("no postings after cleaning")
    log(f"loaded {len(postings)} postings from {args.input.name}")
    N.init()
    meta = json.loads((PATTERNS / "skill_meta.json").read_text(encoding="utf-8"))
    nlp, title_nlp = S.build_nlp(PATTERNS), S.build_title_nlp(PATTERNS)
    skill_words = {p["pattern"] for p in S.read_patterns(PATTERNS) if isinstance(p["pattern"], str)}
    log(f"spaCy pipeline: {', '.join(nlp.pipe_names)}")
    log(f"spaCy worker processes: {S.n_processes()} (set SPACY_N_PROCESS to change)")
    t1 = time.perf_counter()
    recs = run_nlp(postings, nlp, title_nlp, skill_words)
    log(f"spaCy + NLTK per posting: {time.perf_counter() - t1:.1f}s ({len(recs) / (time.perf_counter() - t1):.0f} postings/s)")
    agg = aggregate(postings, recs, meta)
    info = sample_info(args.input)
    outputs = {k: v for k, v in agg.items() if not k.startswith("_")}
    outputs["examples"] = write_examples(args.out, postings, recs)
    outputs["eval"] = run_eval(nlp, meta, agg)
    outputs["meta"] = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "n_postings": len(postings),
        "n_postings_without_title_match": agg["_n_untitled"],
        "data_kind": info.get("kind", "unknown"),
        "data_label": info.get("label", ""),
        "data_note": info.get("note", ""),
        "source": "LinkedIn Job Postings (2023-2024) by arshkon, Kaggle — https://www.kaggle.com/datasets/arshkon/linkedin-job-postings",
        "license": "CC BY-SA 4.0",
        "spacy_version": version("spacy"),
        "spacy_model": f"{S.MODEL} {version(S.MODEL)}",
        "nltk_version": version("nltk"),
        "methods": METHODS,
    }
    for name, obj in outputs.items():
        write_json(data_dir / f"{name}.json", obj)
    copy_assets(args.out)
    errors = validate(data_dir)
    size = sum(f.stat().st_size for f in data_dir.glob("*.json"))
    log(f"wrote {len(outputs)} files to {data_dir} ({size / 1024:.0f} KB); nltk_data.zip "
        f"{(args.out / 'nltk_data.zip').stat().st_size / 1024:.0f} KB")
    if size > 1_000_000:
        errors.append(f"site/data is {size} bytes (> 1 MB budget)")
    if errors:
        for e in errors:
            log(f"ERROR {e}")
        return 1
    log(f"all files valid against schemas/ — total {time.perf_counter() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
