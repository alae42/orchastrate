"""Build the submission archives (run from the repository root).

    python code/package_submission.py code         # -> code.zip (contents of code/ at the zip root)
    python code/package_submission.py transcript   # -> agent-trace.zip and chat_transcript.zip
    python code/package_submission.py transcript --antigravity ID[,ID...]   # also stage Antigravity conversations

Both commands scan the staged files for API keys and refuse to zip if any are found.
Close the Claude Code sessions before `transcript` so their logs are complete.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))
import config

REPO = config.REPO_ROOT
STAGE = REPO / "submission-stage"

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{24,}"),            # DeepSeek / OpenAI style keys
    re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),        # Google API keys
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),     # Anthropic keys
    re.compile(r"gsk_[A-Za-z0-9]{20,}"),           # Groq keys
    re.compile(r"xai-[A-Za-z0-9]{20,}"),           # xAI keys
    re.compile(r"gh[po]_[A-Za-z0-9]{30,}"),        # GitHub tokens
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),   # GitHub fine-grained PATs
    re.compile(r"AKIA[0-9A-Z]{16}"),               # AWS access key IDs
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    # NAME_API_KEY=value with a real value. Session logs store line breaks as the two characters
    # "\n", so a backslash cannot start or be part of a value (real keys never contain one).
    # A value must also contain a digit: real keys do, prose such as "KEY= followed by" does not.
    re.compile(r"(?i)(DEEPSEEK|GEMINI|GROQ|GROCK|XAI|OPENAI|ANTHROPIC)_API_KEY[ \t]*=[ \t]*(?=[^\s\"'<\\]{8,})[^\s\"'<\\]*\d"),
]
# Made-up values typed while testing this scanner (they appear in the session logs).
KNOWN_TEST_VALUES = ("abcd1234efgh5678", "qwertyuiop" "12345678")
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".venv", "node_modules", ".git"}
EXCLUDE_FILES = {".env"}


def _text_has_secret(text: str) -> str | None:
    for pat in SECRET_PATTERNS:
        if any(not any(t in m.group(0) for t in KNOWN_TEST_VALUES) for m in pat.finditer(text)):
            return pat.pattern[:30]
    return None


def scan_secrets(root: Path) -> list[str]:
    hits = []
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if not p.is_file() or (set(rel.parts) & EXCLUDE_DIRS) or p.suffix.lower() in {".jpg", ".png", ".mp4", ".zip", ".pyc", ".pyd"}:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        match = _text_has_secret(text)
        if match:
            hits.append(f"{p.relative_to(root)}: matches {match}")
    return hits


def final_run_id() -> str | None:
    runs = CODE_DIR / "runs"
    scored = sorted(p.name for p in runs.glob("*-scored")
                    if (p / "summary.json").exists() and "nollm" not in p.name and "replay" not in p.name)
    if not scored:
        scored = sorted(p.name for p in runs.glob("*-scored")
                        if (p / "summary.json").exists() and "replay" not in p.name)
    return scored[-1] if scored else None


def scored_case_ids() -> list[str]:
    """The exact scored case ids, read from dataset/marketing_requests.csv (where config finds it)."""
    import csv
    path = config.DATASET_DIR / "marketing_requests.csv"
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        return [r["case_id"] for r in csv.DictReader(fh) if r.get("case_id")]


def missing_scored_traces(trace_dir: Path, ids: list[str]) -> list[str]:
    return [cid for cid in ids if not (trace_dir / f"{cid}.json").is_file()]


def relativize_summary(path: Path) -> None:
    """summary.json records where output.csv was written; never ship an absolute local path."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    out = data.get("output")
    if isinstance(out, str) and (Path(out).is_absolute() or ":" in out or out.startswith(("\\", "/"))):
        p = Path(out)
        if out.startswith("\\\\") and not str(REPO).startswith("\\\\"):
            data["output"] = out.replace("\\", "/").rsplit("/", 1)[-1]
        else:
            try:
                data["output"] = p.resolve().relative_to(REPO.resolve()).as_posix()
            except (OSError, ValueError):
                data["output"] = out.replace("\\", "/").rsplit("/", 1)[-1]
        path.write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")


def stage_code() -> Path:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir()
    run_id = final_run_id()
    for src in CODE_DIR.rglob("*"):
        rel = src.relative_to(CODE_DIR)
        parts = set(rel.parts)
        if parts & EXCLUDE_DIRS or src.name in EXCLUDE_FILES or src.suffix == ".zip":
            continue
        if rel.parts[:2] == ("cache", "llm"):
            continue
        if rel.parts[0] == "runs":
            # keep only the run that produced output.csv (its summary, manifest, call log and eval call log)
            keep = run_id and len(rel.parts) >= 2 and rel.parts[1] in (run_id, f"{run_id}-eval") \
                and src.name in ("summary.json", "manifest.json", "llm_calls.jsonl")
            if not keep:
                continue
        dst = STAGE / rel
        if src.is_dir():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if rel.parts[0] == "runs" and src.name == "summary.json":
            relativize_summary(dst)
    return STAGE


def zip_dir(src: Path, out: Path, prefix: str = "") -> None:
    if out.exists():
        aside = out.with_suffix(".prev.zip")
        if aside.exists():
            aside.unlink()
        out.rename(aside)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                z.write(p, prefix + p.relative_to(src).as_posix())


def build_code_zip() -> int:
    # Check the exact scored traces BEFORE staging, scanning, or touching code.zip / code.prev.zip.
    ids = scored_case_ids()
    if len(ids) != 500:
        print(f"Refusing to ship code.zip: expected 500 scored case ids in dataset/marketing_requests.csv, found {len(ids)}")
        return 1
    absent = missing_scored_traces(CODE_DIR / "traces", ids)
    if absent:
        print(f"Refusing to ship code.zip: {len(absent)} scored traces missing under traces/ (e.g. {', '.join(absent[:5])})")
        return 1
    stage = stage_code()
    try:
        hits = scan_secrets(stage)
        if hits:
            print("Refusing to zip: possible secrets found:\n  " + "\n  ".join(hits))
            return 1
        required = ["README.md", "main.py", "requirements.txt", ".env.example", "evaluation/evaluation.md",
                    "evaluation/usage_report.md", "evaluation/main.py"]
        missing = [r for r in required if not (stage / r).exists()]
        if missing:
            print("Missing required files: " + ", ".join(missing))
            return 1
        out = REPO / "code.zip"
        zip_dir(stage, out)
        with zipfile.ZipFile(out) as z:
            bad = z.testzip()
            names = z.namelist()
        traces = sum(1 for n in names if n.startswith("traces/"))
        print(f"code.zip: {len(names)} files ({traces} traces, all {len(ids)} scored), integrity {'OK' if bad is None else 'BAD: ' + bad}")
        return 0 if bad is None else 1
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def claude_project_dirs() -> list[Path]:
    base = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".claude" / "projects"
    if not base.exists():
        return []
    key = re.sub(r"[^A-Za-z0-9]", "-", str(REPO)).lower()
    return [p for p in base.iterdir() if p.is_dir() and p.name.lower() == key]


def antigravity_dirs(ids: list[str]) -> list[Path]:
    """Antigravity conversation folders (brain/<conversation-id>) for the given ids, in any surface."""
    base = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".gemini"
    out = []
    for cid in ids:
        for app in ("antigravity", "antigravity-cli", "antigravity-ide"):
            d = base / app / "brain" / cid
            if (d / ".system_generated" / "logs" / "transcript.jsonl").exists():
                out.append(d)
                break
        else:
            print(f"Antigravity conversation {cid}: no transcript found")
    return out


def stage_antigravity(ids: list[str], trace_root: Path) -> int:
    """Copy each conversation's top-level transcript logs (transcript.jsonl and transcript_full.jsonl,
    skipping chunks/) under agent-trace/antigravity/<conversation-id>/."""
    copied = 0
    for conv in antigravity_dirs(ids):
        logs = conv / ".system_generated" / "logs"
        for name in ("transcript.jsonl", "transcript_full.jsonl"):
            f = logs / name
            if f.is_file():
                out = trace_root / "antigravity" / conv.name / f.relative_to(conv)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out)
                copied += 1
    return copied


def validate_log_txt(path: Path) -> list[str]:
    """Validate AGENTS.md log.txt rules: UTF-8 without BOM, LF, SESSION START, and 4 labels per turn."""
    problems: list[str] = []
    if not path.is_file():
        return ["log.txt is missing"]
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        problems.append("log.txt starts with a UTF-8 BOM")
    if b"\r\n" in raw:
        problems.append("log.txt contains CRLF line endings")
    text = raw.decode("utf-8", errors="replace")
    sections = re.split(r"(?m)^(?=## \[)", text)
    turns = [s for s in sections if s.startswith("## [")]
    if not any("SESSION START" in s.splitlines()[0] for s in turns):
        problems.append("log.txt has no SESSION START entry")
    labels = ("User Prompt:", "Agent Response Summary:", "Actions:", "Context:")
    placeholders = ("<actual request", "<what you did", "<coding harness>", "<runtime model identifier>")
    for sec in turns:
        head = sec.splitlines()[0]
        if "SESSION START" in head:
            continue
        positions = [sec.find(lbl) for lbl in labels]
        if any(p < 0 for p in positions):
            missing = [lbl for lbl, p in zip(labels, positions) if p < 0]
            problems.append(f"{head}: missing labels {missing}")
        elif positions != sorted(positions):
            problems.append(f"{head}: labels out of order")
        for p in placeholders:
            if p in sec:
                problems.append(f"{head}: contains template placeholder {p!r}")
    return problems


def build_transcript_zip(antigravity_ids: list[str] | None = None) -> int:
    log = REPO / "log.txt"
    log_problems = validate_log_txt(log)
    if log_problems:
        print("Refusing to zip: log.txt validation failed:\n  " + "\n  ".join(log_problems))
        return 1
    trace_root = REPO / "agent-trace"
    if trace_root.exists():
        shutil.rmtree(trace_root)
    try:
        dest = trace_root / "claude-code"
        dest.mkdir(parents=True)
        copied = 0
        for proj in claude_project_dirs():
            for f in proj.rglob("*.jsonl"):
                rel = f.relative_to(proj)
                if rel.parts and rel.parts[0] == "memory":
                    continue
                out = dest / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out)
                copied += 1
        if not copied:
            print("No Claude Code session files found for this checkout.")
            return 1
        ag = stage_antigravity(antigravity_ids or [], trace_root) if antigravity_ids else 0
        copied += ag
        hits = scan_secrets(trace_root)
        if hits:
            print("Refusing to zip: possible secrets in staged traces (redact them first):\n  " + "\n  ".join(hits))
            return 1
        agent_zip = REPO / "agent-trace.zip"
        zip_dir(trace_root, agent_zip, prefix="agent-trace/")
        outer = REPO / "chat_transcript.zip"
        if outer.exists():
            outer.unlink()
        with zipfile.ZipFile(outer, "w", compression=zipfile.ZIP_DEFLATED) as z:
            z.write(log, "log.txt")
            z.write(agent_zip, "agent-trace.zip")
        with zipfile.ZipFile(outer) as z:
            names = z.namelist()
            ok = z.testzip() is None
        print(f"agent-trace.zip: {copied} session files ({ag} from Antigravity); chat_transcript.zip: {names}, integrity {'OK' if ok else 'BAD'}")
        return 0 if ok and names == ["log.txt", "agent-trace.zip"] else 1
    finally:
        shutil.rmtree(trace_root, ignore_errors=True)


def _scan_zip_secrets(z: zipfile.ZipFile, label: str) -> list[str]:
    hits = []
    for info in z.infolist():
        if info.is_dir() or Path(info.filename).suffix.lower() in {".jpg", ".png", ".mp4", ".zip"}:
            continue
        text = z.read(info.filename).decode("utf-8", errors="ignore")
        match = _text_has_secret(text)
        if match:
            hits.append(f"{label}:{info.filename} matches {match}")
    return hits


def verify_submission() -> int:
    """Offline check (<5s): output.csv vs traces parity, code.zip, log.txt, and chat_transcript.zip."""
    import io
    from agent.output import check_csv, to_cells

    errors: list[str] = []
    ids = scored_case_ids()
    if len(ids) != 500:
        errors.append(f"dataset/marketing_requests.csv has {len(ids)} scored ids, expected 500")

    # 1. output.csv vs traces parity
    if not config.OUTPUT_CSV.is_file():
        errors.append(f"missing {config.OUTPUT_CSV}")
    else:
        errors.extend(check_csv(config.OUTPUT_CSV, ids))
        import csv
        with open(config.OUTPUT_CSV, encoding="utf-8", newline="") as fh:
            reader = list(csv.reader(fh))
        csv_rows = {rec[0]: rec for rec in reader[1:]}
        for cid in ids:
            tpath = config.TRACES_DIR / f"{cid}.json"
            if not tpath.is_file():
                errors.append(f"missing trace {cid}")
                continue
            trace_row = json.loads(tpath.read_text(encoding="utf-8")).get("row")
            if not trace_row or csv_rows.get(cid) != to_cells(trace_row):
                errors.append(f"output.csv parity mismatch on {cid}")
                break

    # 2. code.zip integrity, trace coverage, and secrets
    cz = REPO / "code.zip"
    if not cz.is_file():
        errors.append(f"missing {cz}")
    else:
        with zipfile.ZipFile(cz) as z:
            bad = z.testzip()
            if bad is not None:
                errors.append(f"code.zip corrupt entry: {bad}")
            names = set(z.namelist())
            for req in ("README.md", "main.py", "requirements.txt", ".env.example",
                        "evaluation/evaluation.md", "evaluation/usage_report.md"):
                if req not in names:
                    errors.append(f"code.zip missing {req}")
            if any(f"traces/{cid}.json" not in names for cid in ids):
                errors.append("code.zip missing scored trace(s)")
            errors.extend(_scan_zip_secrets(z, "code.zip"))

    # 3. log.txt + chat_transcript.zip
    log = REPO / "log.txt"
    errors.extend(validate_log_txt(log))
    if log.is_file():
        m = _text_has_secret(log.read_text(encoding="utf-8", errors="ignore"))
        if m:
            errors.append(f"log.txt matches secret pattern {m}")
    tz = REPO / "chat_transcript.zip"
    if not tz.is_file():
        errors.append(f"missing {tz}")
    else:
        with zipfile.ZipFile(tz) as z:
            bad = z.testzip()
            if bad is not None:
                errors.append(f"chat_transcript.zip corrupt entry: {bad}")
            if sorted(z.namelist()) != ["agent-trace.zip", "log.txt"]:
                errors.append(f"chat_transcript.zip entries {z.namelist()} != ['log.txt', 'agent-trace.zip']")
            if log.is_file() and "log.txt" in z.namelist() and z.read("log.txt") != log.read_bytes():
                errors.append("chat_transcript.zip log.txt is stale vs root log.txt")
            if "agent-trace.zip" in z.namelist():
                with zipfile.ZipFile(io.BytesIO(z.read("agent-trace.zip"))) as az:
                    abad = az.testzip()
                    if abad is not None:
                        errors.append(f"agent-trace.zip corrupt entry: {abad}")
                    errors.extend(_scan_zip_secrets(az, "agent-trace.zip"))

    if errors:
        print("VERIFY FAILED:")
        for e in errors[:20]:
            print("  -", e)
        return 1
    print(f"VERIFY PASS: output.csv ({len(ids)} rows parity OK), code.zip, log.txt, chat_transcript.zip all clean.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["code", "transcript", "verify"])
    ap.add_argument("--antigravity", default="", help="comma-separated Antigravity conversation ids to stage")
    args = ap.parse_args(argv)
    if args.what == "verify":
        return verify_submission()
    ids = [x.strip() for x in args.antigravity.split(",") if x.strip()]
    return build_code_zip() if args.what == "code" else build_transcript_zip(ids)


if __name__ == "__main__":
    sys.exit(main())
