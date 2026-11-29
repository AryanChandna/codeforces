#!/usr/bin/env python3
"""Tracks progress through curriculum.tsv: one problem to learn each concept,
then 2-3 practice problems on the same idea.

A problem counts as solved when src/P<id>.java has an Accepted line in its
Codeforces log (written by scripts/cflog.py). Run with no args to regenerate
README.md; run with --next to print the next unsolved problem.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    rows = []
    with open(os.path.join(ROOT, "curriculum.tsv")) as f:
        next(f)  # header
        for line in f:
            concept, role, pid, rating, name = line.rstrip("\n").split("\t")
            title, desc = concept.split("|", 1)
            rows.append(dict(concept=title, desc=desc, role=role, pid=pid, rating=rating, name=name))
    return rows


def solved_ids():
    ids = set()
    src = os.path.join(ROOT, "src")
    for fn in os.listdir(src):
        m = re.fullmatch(r"P(\d+[A-Z]\d?)\.java", fn)
        if m:
            with open(os.path.join(src, fn)) as f:
                head = f.read(4000)
            if re.search(r"^// \S+ \S+\s+Accepted\b", head, re.M):
                ids.add(m.group(1))
    return ids


def url(pid):
    c, i = re.match(r"(\d+)(\w+)", pid).groups()
    return f"https://codeforces.com/problemset/problem/{c}/{i}"


def write_readme(rows, done):
    n = sum(1 for r in rows if r["pid"] in done)
    out = [
        "# Codeforces practice",
        "",
        "A concept-by-concept path picked from [Simple training for beginners](https://codeforces.com/blog/entry/82143).",
        "For each concept: solve the **learn** problem first, then the practice problems that use the same idea.",
        "",
        "Solutions live in `src/P<id>.java`. Each one is submitted to Codeforces first; once Accepted,",
        "its submission log is added at the top of the file and it is pushed here.",
        "",
        f"## Progress: {n}/{len(rows)}",
    ]
    concept = None
    for r in rows:
        if r["concept"] != concept:
            concept = r["concept"]
            group = [x for x in rows if x["concept"] == concept]
            k = sum(1 for x in group if x["pid"] in done)
            out += ["", f"### {concept} ({k}/{len(group)})", f"_{r['desc']}_", ""]
        box = "x" if r["pid"] in done else " "
        tag = "📘 learn" if r["role"] == "learn" else "practice"
        out.append(f"- [{box}] {tag} — [{r['pid']} {r['name']}]({url(r['pid'])}) `{r['rating']}`")
    out.append("")
    with open(os.path.join(ROOT, "README.md"), "w") as f:
        f.write("\n".join(out))
    return n


def main():
    rows, done = load(), solved_ids()
    nxt = next((r for r in rows if r["pid"] not in done), None)
    if "--next" in sys.argv:
        if nxt:
            print(f"{nxt['pid']} — {nxt['name']} ({nxt['concept']}) {url(nxt['pid'])}")
        else:
            print("Curriculum complete!")
        return
    n = write_readme(rows, done)
    print(f"Solved {n}/{len(rows)}.",
          f"Next: {nxt['pid']} — {nxt['name']} [{nxt['concept']}, {nxt['role']}]" if nxt else "All done!")


if __name__ == "__main__":
    main()
