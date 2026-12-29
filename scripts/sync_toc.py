"""Sincroniza os marcadores de capítulos pendentes no sumário."""
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PENDING_STATUSES = {"planejado", "em escrita"}
DEVELOPED_STATUSES = {"em revisão", "aprovado"}
STATUS_PATTERN = re.compile(r"^>\s*\*\*Status editorial:\*\*\s*([^\n]+)", re.M)
ENTRY_PATTERN = re.compile(
    r"^(- \[[^\]\n]+\]\((part_[^)\s]+\.md)\))(?:[ \t]+\[pending\])?[ \t]*$",
    re.M,
)


def chapter_status(content):
    match = STATUS_PATTERN.search(content)
    return match.group(1).strip().split(" — ", 1)[0].casefold() if match else None


def expected_toc(root):
    book = root / "book"
    original = (book / "table_of_contents.md").read_text(encoding="utf-8")
    statuses = {}
    for chapter in sorted(book.glob("part_*/*.md")):
        relative = chapter.relative_to(book).as_posix()
        status = chapter_status(chapter.read_text(encoding="utf-8"))
        if status not in PENDING_STATUSES | DEVELOPED_STATUSES:
            raise ValueError(f"Status editorial inválido: {relative}")
        statuses[relative] = status
    seen = set()

    def update(match):
        entry, relative = match.groups()
        if relative not in statuses or relative in seen:
            raise ValueError(f"Capítulo desconhecido ou duplicado no sumário: {relative}")
        seen.add(relative)
        return entry + (" [pending]" if statuses[relative] in PENDING_STATUSES else "")

    expected = ENTRY_PATTERN.sub(update, original)
    if seen != set(statuses):
        raise ValueError(f"Entradas ausentes ou malformadas no sumário: {sorted(set(statuses) - seen)}")
    return original, expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica sem modificar arquivos.")
    args = parser.parse_args()
    try:
        original, expected = expected_toc(ROOT)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    if original == expected:
        print("OK: sumário sincronizado.")
        return 0
    if args.check:
        print("Sumário desatualizado. Execute python scripts/sync_toc.py.", file=sys.stderr)
        return 1
    (ROOT / "book/table_of_contents.md").write_text(expected, encoding="utf-8")
    print("Sumário atualizado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
