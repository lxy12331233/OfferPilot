"""Small pre-commit guard for accidental personal data in repository files."""
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "phone": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "cookie": re.compile(r"(?i)\b(?:cookie|sessionid|authorization)\s*[:=]"),
    "resume": re.compile(r"(?i)(?:身份证(?:号码|号)|护照(?:号码|号)|出生日期\s*[:：]|手机号\s*[:：]|联系方式\s*[:：])"),
}


def scan_text(text):
    findings = []
    for name, pattern in PATTERNS.items():
        if pattern.search(text):
            findings.append(name)
    return findings


def scan_paths(paths):
    findings = {}
    for raw in paths:
        path = Path(raw)
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        hits = scan_text(text)
        if hits:
            findings[str(path)] = hits
    return findings


def staged_paths():
    result = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
                            check=True, capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if line]


def main():
    findings = scan_paths(staged_paths())
    if findings:
        for path, hits in findings.items():
            print(f"privacy guard blocked {path}: {', '.join(hits)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
