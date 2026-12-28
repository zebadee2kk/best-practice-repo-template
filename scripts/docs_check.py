#!/usr/bin/env python3
"""Check a repository's Markdown documents. Read-only, offline, standard library only.

    python docs_check.py [--root DIR] [--as-of YYYY-MM-DD] [--update-baseline]

Exit 0: no new findings. Exit 1: new findings. Exit 2: the check could not run.

Findings:
  link       a relative link to a file that is not in the repository
  anchor     a link to a heading that does not exist
  metadata   a living document without an owner, a status or a last-checked date
  stale      a living document whose last-checked date is older than max_age_days
  authority  two documents that claim one subject, or a declared authority that is gone

Settings are in .docs-check.json at the root of the checked repository:
  exclude        path patterns that are not checked (history, evidence, templates)
  living         path patterns of the "current" and "status" documents
  max_age_days   default 30
  authorities    subject -> path of the one document that is the authority for it
A document can also claim a subject itself, with a line "Authority for: <subject>".

Findings listed in .docs-check-baseline do not fail the run. Only new ones do.
"""
import argparse
import datetime
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

CONFIG = ".docs-check.json"
BASELINE = ".docs-check-baseline"
DEFAULTS = {
    "exclude": [],
    "living": ["PROJECT_STATUS.md", "ROADMAP.md"],
    "max_age_days": 30,
    "authorities": {},
}
MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]
DATE = re.compile(
    r"(\d{4}-\d{2}-\d{2})|(\d{1,2})(?:st|nd|rd|th)? (%s) (\d{4})|(%s) (\d{1,2}), (\d{4})"
    % ("|".join(MONTHS), "|".join(MONTHS)), re.I)
# "Owner: x", "**Owner:** x", "> Owner: x", "| Owner | x |"
FIELD = r"^[\s>*_|#-]*(?:%s)\s*\**\s*[:|]\s*\**\s*(.*)$"
CHECKED = r"last[ _-]?(?:checked|updated|reviewed|verified)|updated|as of|status date"
# Link text may hold one level of brackets, as in a badge: [![x](y)](z).
INLINE_LINK = re.compile(
    r"\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(\s*(<[^>\n]*>|[^()\s]*(?:\([^()\s]*\)[^()\s]*)*)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
BADGE_IMAGE = re.compile(r"!\[[^\[\]]*\]\(([^()\s]+)\)")
REFERENCE = re.compile(r"^ {0,3}\[[^\]^]+\]:\s+(<[^>\n]*>|\S+)")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def tracked_files(root):
    """Tracked and new, not ignored files. Names keep their case on every platform."""
    out = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True).stdout.decode("utf-8", "surrogateescape")
    return sorted(set(p for p in out.split("\0") if p and (root / p).exists()))


def matches(path, patterns):
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def prose_lines(text):
    """Yield (number, line) outside code blocks and HTML comments."""
    fence = None
    comment = False
    for number, line in enumerate(text.split("\n"), 1):
        opening = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence:
            if opening and opening[1].startswith(fence):
                fence = None
            continue
        if opening:
            fence = opening[1]
            continue
        if comment:
            if "-->" not in line:
                continue
            line = line.split("-->", 1)[1]
            comment = False
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            line = line.split("<!--", 1)[0]
            comment = True
        yield number, line


def slug(heading):
    """The anchor that GitHub makes for a heading."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(?<!\w)_{1,2}|_{1,2}(?!\w)", "", text.strip().lower())
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def anchors(text):
    found, seen = set(), {}
    previous = ""
    for _, line in prose_lines(text):
        heading = re.match(r"^ {0,3}#{1,6}\s+(.*?)(?:\s+#+)?\s*$", line)
        title = heading[1] if heading else None
        if title is None and previous.strip() and re.match(r"^ {0,3}(=+|-{2,})\s*$", line) \
                and not previous.lstrip().startswith(("|", "-", "*", ">", "#")):
            title = previous.strip()
        if title is not None:
            base = slug(title)
            count = seen.get(base, 0)
            seen[base] = count + 1
            found.add(f"{base}-{count}" if count else base)
        found.update(re.findall(r"<a\s[^>]*?(?:name|id)=[\"']([^\"']+)[\"']", line))
        previous = line
    return found


def links(text):
    for number, line in prose_lines(text):
        if "[" not in line:
            continue
        line = re.sub(r"(`+)(?:(?!\1).)+?\1", "``", line)
        for target in INLINE_LINK.findall(line) + BADGE_IMAGE.findall(line) + REFERENCE.findall(line):
            yield number, target.strip("<>")


def resolve(source, target):
    """Repository path for a relative link, or None when it leaves the repository."""
    parts = [] if target.startswith("/") else source.split("/")[:-1]
    for part in target.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)


def field(head, names):
    for line in head:
        found = re.match(FIELD % names, line, re.I)
        if found and found[1].strip(" |*_"):
            return found[1].strip(" |*_")
    return None


def parse_date(value):
    found = DATE.search(value or "")
    if not found:
        return None
    try:
        if found[1]:
            return datetime.date.fromisoformat(found[1])
        day, month, year = (found[2], found[3], found[4]) if found[2] else (found[6], found[5], found[7])
        return datetime.date(int(year), MONTHS.index(month.lower()) + 1, int(day))
    except ValueError:
        return None


def check(root, config, as_of):
    """Return findings as (key, line number, message). The key has no line number."""
    files = tracked_files(root)
    present = set(files)
    folders = {"/".join(p.split("/")[:i]) for p in files for i in range(1, p.count("/") + 1)} | {""}
    documents = [p for p in files if p.lower().endswith(".md")]
    checked = [p for p in documents if not matches(p, config["exclude"])]
    texts, anchor_cache = {}, {}

    def read(path):
        if path not in texts:
            texts[path] = (root / path).read_text(encoding="utf-8-sig", errors="replace").replace("\r", "")
        return texts[path]

    findings = []
    claims = {subject.strip().lower(): {path} for subject, path in config["authorities"].items()}
    for subject, path in config["authorities"].items():
        if path not in present:
            findings.append((f"authority|{path}|missing: {subject}", 0,
                             f"declared authority for '{subject}' does not exist"))

    for path in checked:
        text = read(path)
        for number, target in links(text):
            if not target or SCHEME.match(target) or target.startswith("//"):
                continue
            name, _, anchor = target.partition("#")
            name = unquote(name.split("?", 1)[0])
            destination = resolve(path, name) if name else path
            if destination is None:  # outside the repository: cannot be checked here
                continue
            if destination not in present and destination not in folders:
                findings.append((f"link|{path}|{target}", number, f"broken link: {target}"))
                continue
            if anchor and destination in present and destination.lower().endswith(".md"):
                if destination not in anchor_cache:
                    anchor_cache[destination] = anchors(read(destination))
                anchor = unquote(anchor)
                if anchor not in anchor_cache[destination] and anchor != "top":
                    findings.append((f"anchor|{path}|{target}", number, f"no such heading: {target}"))

        for number, line in prose_lines(text):
            claim = re.match(FIELD % r"authority[ _-]for", line, re.I)
            if claim:
                for subject in claim[1].strip(" |*_.").split(","):
                    claims.setdefault(subject.strip().lower(), set()).add(path)

        if matches(path, config["living"]):
            head = [line for number, line in prose_lines(text) if number <= 30]
            for label, names in (("owner", "owner|maintainer"), ("status", "status")):
                if not field(head, names):
                    findings.append((f"metadata|{path}|no {label}", 0, f"living document has no {label}"))
            when = parse_date(field(head, CHECKED))
            if not when:
                findings.append((f"metadata|{path}|no last-checked date", 0,
                                 "living document has no last-checked date"))
            elif (as_of - when).days > config["max_age_days"]:
                findings.append((f"stale|{path}|{when}", 0,
                                 f"last checked {when}, more than {config['max_age_days']} days ago"))

    for subject, paths in sorted(claims.items()):
        if len(paths) > 1:
            names = ", ".join(sorted(paths))
            findings.append((f"authority|{names}|{subject}", 0,
                             f"more than one authority for '{subject}': {names}"))
    return sorted(set(findings))


def load_config(root):
    config = dict(DEFAULTS)
    path = root / CONFIG
    if path.exists():
        given = json.loads(path.read_text(encoding="utf-8"))
        unknown = sorted(k for k in given if k not in DEFAULTS and k != "comment")
        if unknown:
            raise ValueError(f"unknown setting in {CONFIG}: {', '.join(unknown)}")
        config.update(given)
    return config


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--as-of", type=datetime.date.fromisoformat, default=datetime.date.today())
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        findings = check(root, load_config(root), args.as_of)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"docs_check could not run: {error}", file=sys.stderr)
        return 2

    baseline_path = root / BASELINE
    if args.update_baseline:
        keys = sorted({key for key, _, _ in findings})
        header = "# Known findings of docs_check.py. Remove a line when you fix it; do not add by hand.\n"
        baseline_path.write_text(header + "".join(k + "\n" for k in keys), encoding="utf-8", newline="\n")
        print(f"{BASELINE}: {len(keys)} findings recorded")
        return 0

    known = set()
    if baseline_path.exists():
        known = {line for line in baseline_path.read_text(encoding="utf-8").splitlines()
                 if line and not line.startswith("#")}
    new = [f for f in findings if f[0] not in known]
    for key, number, message in new:
        kind, path = key.split("|")[:2]
        print(f"{path}{':%d' % number if number else ''}: {kind}: {message}")
    fixed = len(known - {key for key, _, _ in findings})
    print(f"{len(new)} new, {len(findings) - len(new)} known, {fixed} in the baseline no longer found")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
