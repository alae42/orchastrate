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
REPO = CODE_DIR.parent
STAGE = REPO / "submission-stage"

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{24,}"),            # DeepSeek / OpenAI style keys
    re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),        # Google API keys
    re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),     # Anthropic keys
    re.compile(r"gsk_[A-Za-z0-9]{20,}"),           # Groq keys
    re.compile(r"xai-[A-Za-z0-9]{20,}"),           # xAI keys
    # NAME_API_KEY=value with a real value. Session logs store line breaks as the two characters
    # "\n", so a backslash cannot start or be part of a value (real keys never contain one).
    # A value must also contain a digit: real keys do, prose such as "KEY= followed by" does not.
    re.compile(r"(?i)(DEEPSEEK|GEMINI|GROQ|GROCK|XAI|OPENAI|ANTHROPIC)_API_KEY[ \t]*=[ \t]*(?=[^\s\"'<\\]{8,})[^\s\"'<\\]*\d"),
]
# Made-up values typed while testing this scanner (they appear in the session logs).
KNOWN_TEST_VALUES = ("abcd1234efgh5678", "qwertyuiop" "12345678")
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".venv", "node_modules", ".git"}
EXCLUDE_FILES = {".env"}


def scan_secrets(root: Path) -> list[str]:
    hits = []
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() in {".jpg", ".png", ".mp4", ".zip"}:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pat in SECRET_PATTERNS:
            if any(not any(t in m.group(0) for t in KNOWN_TEST_VALUES) for m in pat.finditer(text)):
                hits.append(f"{p.relative_to(root)}: matches {pat.pattern[:30]}")
                break
    return hits


def final_run_id() -> str | None:
    runs = CODE_DIR / "runs"
    scored = sorted(p.name for p in runs.glob("*-scored") if (p / "summary.json").exists() and "nollm" not in p.name)
    if not scored:
        scored = sorted(p.name for p in runs.glob("*-scored") if (p / "summary.json").exists())
    return scored[-1] if scored else None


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
            # keep only the run that produced output.csv (its summary, call log and eval call log)
            keep = run_id and len(rel.parts) >= 2 and rel.parts[1] in (run_id, f"{run_id}-eval") \
                and src.name in ("summary.json", "llm_calls.jsonl")
            if not keep:
                continue
        dst = STAGE / rel
        if src.is_dir():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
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
    stage = stage_code()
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
    if traces < 500:
        print(f"Refusing to ship code.zip: expected at least 500 scored traces under traces/, found {traces}")
        shutil.rmtree(stage)
        out.unlink(missing_ok=True)
        return 1
    print(f"code.zip: {len(names)} files ({traces} traces), integrity {'OK' if bad is None else 'BAD: ' + bad}")
    shutil.rmtree(stage)
    return 0 if bad is None else 1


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


TEXT_SUFFIXES = {".jsonl", ".json", ".md", ".txt"}


def stage_antigravity(ids: list[str], trace_root: Path) -> int:
    """Copy each conversation's text files (transcript and artifacts, not screenshots) under
    agent-trace/antigravity/<conversation-id>/, keeping their paths inside the conversation."""
    copied = 0
    for conv in antigravity_dirs(ids):
        for f in conv.rglob("*"):
            if f.is_file() and f.suffix.lower() in TEXT_SUFFIXES:
                out = trace_root / "antigravity" / conv.name / f.relative_to(conv)
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out)
                copied += 1
    return copied


def build_transcript_zip(antigravity_ids: list[str] | None = None) -> int:
    trace_root = REPO / "agent-trace"
    if trace_root.exists():
        shutil.rmtree(trace_root)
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
    log = REPO / "log.txt"
    if not log.exists():
        print("log.txt is missing")
        return 1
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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["code", "transcript"])
    ap.add_argument("--antigravity", default="", help="comma-separated Antigravity conversation ids to stage")
    args = ap.parse_args(argv)
    ids = [x.strip() for x in args.antigravity.split(",") if x.strip()]
    return build_code_zip() if args.what == "code" else build_transcript_zip(ids)


if __name__ == "__main__":
    sys.exit(main())
