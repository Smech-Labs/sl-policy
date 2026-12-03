#!/usr/bin/env python3
"""Compute a Smech Labs Hardware Risk Rating from findings sheets.

Usage: rate-from-sheet.py STANDARD.toml [--legal LEGAL.toml] [--json]

Two sheets, one parser:
  * STANDARD sheet: needed for every level (1 to 6). Item, assessor, the
    documents (contracts, terms, datasheets) with file path and SHA-256, and
    the six axes A to F with score, finding and source.
  * LEGAL sheet: additionally needed for Level 5 and 6. Signed reviewers for
    contract, EU/Romanian law and US law, the documents they read, their own
    axis scores with findings and sources, and their legal determination.

Rules (see hardware-risk-rating-framework.md):
  * Worst axis wins: level = highest axis score.
  * A Hosted item is never Level 1 (best is Level 2).
  * If the standard sheet's worst axis is 5 or 6, a valid legal sheet is
    required. Without one the result is "invalid", never a Level 5 or 6.
  * When a valid legal sheet is given, its (verified) axis scores replace the
    standard sheet's scores. It can confirm, raise or lower the level.
  * An axis scored in the severe band gives Level 5 for a Hosted item and
    Level 6 for a Physical item. The score must say so: a Hosted sheet may use
    5 but not 6, a Physical sheet may use 6 but not 5, so no axis score ever
    names a level the item cannot have.
  * "unknown" counts as score 2.
  * Level 4 needs a non-empty exit_plan in the standard sheet.
  * Every document needs a title, an existing file (path relative to the sheet)
    and a matching sha256; on a mismatch the parser prints the real hash.
Exit status: 0 rating produced, 1 sheet invalid.
"""
import hashlib
import json
import os
import sys
import tomllib

AXES = ["A", "B", "C", "D", "E", "F"]
REQUIRED_DISCIPLINES = {"contract", "eu_ro_law", "us_law"}
ANSWERS = {"yes", "no", "unclear"}


def load(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_item(item, label, problems, need_assessed=True):
    cls = str(item.get("class", "")).lower()
    if cls not in ("physical", "hosted"):
        problems.append(f'{label}: item.class must be "physical" or "hosted"')
    keys = ["name", "version"] + (["assessed_on"] if need_assessed else [])
    for k in keys:
        if blank(item.get(k)):
            problems.append(f"{label}: item.{k} is empty")
    return cls


def check_documents(sheet, base_dir, label, problems):
    docs = [d for d in sheet.get("documents", []) if not blank(d.get("title"))]
    if not docs:
        problems.append(f"{label}: no documents listed (contracts and other evidence are required)")
    for d in docs:
        t = d.get("title")
        if blank(d.get("path")):
            problems.append(f"{label}: document '{t}' has no path")
            continue
        fp = os.path.join(base_dir, d["path"])
        if not os.path.isfile(fp):
            problems.append(f"{label}: document '{t}': file not found: {d['path']}")
            continue
        real = sha256_of(fp)
        want = str(d.get("sha256", "")).strip().lower()
        if want != real:
            problems.append(f"{label}: document '{t}': sha256 is "
                            + ("empty" if not want else "wrong")
                            + f"; the file's real hash is {real}")
    return docs


def read_axes(sheet, label, problems, notes, cls=None):
    scores = {}
    axes = sheet.get("axes", {})
    for a in AXES:
        ax = axes.get(a)
        if not isinstance(ax, dict):
            problems.append(f"{label}: axis {a} is missing")
            continue
        for k in ("finding", "source"):
            if blank(ax.get(k)):
                problems.append(f"{label}: axis {a}: {k} is empty")
        raw = ax.get("score")
        if raw == "unknown":
            scores[a] = 2
            notes.append(f"{label}: axis {a} is unknown and was scored 2")
        elif isinstance(raw, int) and not isinstance(raw, bool) and 1 <= raw <= 6:
            if cls == "physical" and raw == 5:
                problems.append(f"{label}: axis {a}: score 5 is for Hosted items; "
                                "a Physical item's severe band is 6")
            elif cls == "hosted" and raw == 6:
                problems.append(f"{label}: axis {a}: score 6 is for Physical items; "
                                "a Hosted item's severe band is 5")
            scores[a] = raw
        else:
            problems.append(f'{label}: axis {a}: score must be 1 to 6 or "unknown", got {raw!r}')
    return scores


def check_legal(legal, std_item, base_dir, problems, notes):
    """Validate the legal sheet; return its axis scores or None."""
    L = "legal sheet"
    item = legal.get("item", {})
    check_item(item, L, problems, need_assessed=False)
    for k in ("name", "class", "version"):
        if str(item.get(k, "")).strip().lower() != str(std_item.get(k, "")).strip().lower():
            problems.append(f"{L}: item.{k} does not match the standard sheet")
    reviewers = [r for r in legal.get("reviewers", []) if not blank(r.get("name"))]
    signed = {r.get("discipline") for r in reviewers if r.get("signed") is True}
    missing = REQUIRED_DISCIPLINES - signed
    if missing:
        problems.append(f"{L}: no signed reviewer for: " + ", ".join(sorted(missing)))
    for r in reviewers:
        if blank(r.get("affiliation")):
            problems.append(f"{L}: reviewer {r.get('name')}: affiliation is empty")
    check_documents(legal, base_dir, L, problems)
    det = legal.get("determination", {})
    for k in ("breach_eu_ro_law", "breach_us_law"):
        if str(det.get(k, "")).lower() not in ANSWERS:
            problems.append(f'{L}: determination.{k} must be "yes", "no" or "unclear"')
        if blank(det.get(k + "_basis")):
            problems.append(f"{L}: determination.{k}_basis is empty")
    return read_axes(legal, L, problems, notes, str(std_item.get("class", "")).strip().lower())


def level_from(scores, cls):
    worst = max(scores.values())
    if worst >= 5:
        return (5 if cls == "hosted" else 6), worst
    level = worst
    if cls == "hosted" and level < 2:
        level = 2
    return level, worst


def rate(std, std_dir, legal=None, legal_dir=None):
    problems, notes = [], []
    S = "standard sheet"
    item = std.get("item", {})
    cls = check_item(item, S, problems)
    asr = std.get("assessor", {})
    for k in ("name", "role"):
        if blank(asr.get(k)):
            problems.append(f"{S}: assessor.{k} is empty")
    check_documents(std, std_dir, S, problems)
    std_scores = read_axes(std, S, problems, notes, cls)
    if len(std_scores) < len(AXES):
        return {"valid": False, "problems": problems, "notes": notes}

    if problems:
        return {"valid": False, "problems": problems, "notes": notes}

    std_level, std_worst = level_from(std_scores, cls if cls in ("hosted", "physical") else "physical")
    scores, used = std_scores, ["standard"]

    if legal is not None:
        lscores = check_legal(legal, item, legal_dir, problems, notes)
        if problems or lscores is None or len(lscores) < len(AXES):
            return {"valid": False, "problems": problems, "notes": notes}
        scores = lscores
        used.append("legal")
        notes.append("legal sheet scores replace the standard sheet's scores")
    elif std_worst >= 5:
        problems.append("the standard sheet's worst axis is 5 or 6: a valid legal "
                        "verification sheet is required (--legal LEGAL.toml)")
        return {"valid": False, "scores": std_scores, "worst_axis_score": std_worst,
                "problems": problems, "notes": notes}

    if problems:
        return {"valid": False, "problems": problems, "notes": notes}

    level, worst = level_from(scores, cls)
    if cls == "hosted" and max(scores.values()) < 2:
        notes.append("hosted items are never Level 1; rated 2")
    if level == 4 and blank(std.get("exit_plan")):
        return {"valid": False, "scores": scores, "worst_axis_score": worst,
                "problems": ["Level 4 needs a non-empty exit_plan in the standard sheet"],
                "notes": notes}
    return {"valid": True, "level": level, "class": cls, "scores": scores,
            "worst_axis_score": worst, "sheets": used, "notes": notes,
            "item": item.get("name"), "assessed_on": item.get("assessed_on")}


def main(argv):
    args = [a for a in argv[1:] if a != "--json"]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 1
    legal_path = None
    if "--legal" in args:
        i = args.index("--legal")
        if i + 1 >= len(args):
            print("--legal needs a file")
            return 1
        legal_path = args[i + 1]
        del args[i:i + 2]
    std_path = args[0]
    result = rate(load(std_path), os.path.dirname(os.path.abspath(std_path)),
                  load(legal_path) if legal_path else None,
                  os.path.dirname(os.path.abspath(legal_path)) if legal_path else None)
    if "--json" in argv:
        print(json.dumps(result, indent=2))
    elif result["valid"]:
        print(f"{result['item']} ({result['class']}), assessed {result['assessed_on']}: "
              f"LEVEL {result['level']}   [sheets: {' + '.join(result['sheets'])}]")
        print("axis scores: " + ", ".join(f"{a}={s}" for a, s in result["scores"].items()))
        for n in result["notes"]:
            print("note: " + n)
    else:
        print("INVALID SHEET, no rating assigned:")
        for p in result["problems"]:
            print("  - " + p)
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
