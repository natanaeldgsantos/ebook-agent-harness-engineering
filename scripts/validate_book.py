"""Validação estrutural local, sem dependências externas."""
from pathlib import Path
import os
import re
import sys

from validate_editorial import validate_editorial
from sync_toc import chapter_status, expected_toc, PENDING_STATUSES, DEVELOPED_STATUSES

ROOT = Path(__file__).resolve().parents[1]
errors = []
chapters = sorted((ROOT / "book").glob("part_*/*.md"))
numbers = [int(path.name.split("_", 1)[0]) for path in chapters]
if numbers != list(range(1, 19)):
    errors.append(f"Capítulos esperados de 01 a 18; encontrados: {numbers}")
config = (ROOT / "_quarto.yml").read_text(encoding="utf-8")
configured = re.findall(r"^\s*- ((?:book/[^\s]+\.md)|index\.qmd)\s*$", config, re.M)
for name in configured:
    if not (ROOT / name).is_file():
        errors.append(f"Arquivo da configuração não encontrado: {name}")
expected = {"index.qmd", "book/preface.md", "book/introduction.md", "book/table_of_contents.md"}
expected.update(p.relative_to(ROOT).as_posix() for p in chapters)
expected.update(p.relative_to(ROOT).as_posix() for p in (ROOT / "book/appendices").glob("*.md"))
if set(configured) != expected or len(configured) != len(expected):
    errors.append("A lista de renderização difere dos arquivos esperados.")
try:
    original_toc, expected = expected_toc(ROOT)
    if original_toc != expected:
        errors.append("Marcadores do sumário desatualizados: execute python scripts/sync_toc.py.")
except (OSError, ValueError) as error:
    errors.append(str(error))
toc_path = ROOT / "book/table_of_contents.md"
toc_body = "\n".join(line for line in toc_path.read_text(encoding="utf-8").splitlines() if not line.startswith("**Agent Harness Engineering** ·")) if toc_path.is_file() else ""
toc_links = re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", toc_body)
for chapter in chapters:
    relative = chapter.relative_to(ROOT / "book").as_posix()
    if toc_links.count(relative) != 1:
        errors.append(f"Capítulo ausente ou duplicado no sumário: {relative}")
pages = [ROOT / ("book/index.md" if name == "index.qmd" else name) for name in configured]
for i, page in enumerate(pages):
    if not page.is_file():
        continue

    def nav_link(label, target):
        if page == target:
            return f"**{label}**"
        relative = Path(os.path.relpath(target, page.parent)).as_posix()
        return f"[{label}]({relative})"

    items = [
        "**Agent Harness Engineering**",
        nav_link("Início", ROOT / "book/index.md"),
        nav_link("Sumário", ROOT / "book/table_of_contents.md"),
    ]
    if i > 0:
        items.append(nav_link("← Anterior", pages[i - 1]))
    if i + 1 < len(pages):
        items.append(nav_link("Próximo →", pages[i + 1]))
    expected_nav = " · ".join(items)
    lines = page.read_text(encoding="utf-8").strip().splitlines()
    if len(lines) < 5 or lines[2] != expected_nav or lines[-1] != expected_nav:
        errors.append(f"Navegação superior/inferior incorreta: {page.relative_to(ROOT)}")

# O roadmap é atualizado conforme cada capítulo evolui.
allowed_status = PENDING_STATUSES | DEVELOPED_STATUSES
roadmap_text = (ROOT / "editorial/roadmap.md").read_text(encoding="utf-8")
roadmap_rows = re.findall(r"^\|\s*(\d{2})\s*\|[^|]+\|\s*([^|]+)\|", roadmap_text, re.M)
roadmap = {int(number): status.strip().split(" — ", 1)[0].casefold() for number, status in roadmap_rows}
if len(roadmap_rows) != len(chapters) or set(roadmap) != set(numbers):
    errors.append("O roadmap não contém exatamente os capítulos cadastrados.")
for chapter, number in zip(chapters, numbers):
    content = chapter.read_text(encoding="utf-8")
    status = chapter_status(content)
    if status not in allowed_status:
        errors.append(f"Status editorial inválido ou ausente: {chapter.name}")
    elif status != roadmap.get(number):
        errors.append(f"Status editorial divergente do roadmap: {chapter.name}")
    elif status in DEVELOPED_STATUSES and len(content.split()) < 1000:
        errors.append(f"Capítulo em revisão ou aprovado incompleto: {chapter.name}")
for path in ROOT.rglob("*.md"):
    if "dist" in path.relative_to(ROOT).parts:
        continue
    content = path.read_text(encoding="utf-8")
    if "book" in path.relative_to(ROOT).parts:
        if re.search(r"^# .*\{\.unnumbered\}\s*$|^\x60\x60\x60\{mermaid\}\s*$", content, re.M):
            errors.append(f"Sintaxe específica do Quarto no Markdown canônico: {path.relative_to(ROOT)}")
    if not content.startswith("# "):
        errors.append(f"Título H1 inicial ausente: {path.relative_to(ROOT)}")
    if len(re.findall(r"^\x60\x60\x60", content, re.M)) % 2:
        errors.append(f"Blocos de código não balanceados: {path.relative_to(ROOT)}")
    for link in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", content):
        if not re.match(r"^(https?://|mailto:|#)", link):
            target = (path.parent / link.split("#", 1)[0]).resolve()
            if not target.exists():
                errors.append(f"Link local inválido em {path.relative_to(ROOT)}: {link}")
errors.extend(validate_editorial(ROOT))
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"OK: {len(chapters)} capítulos; configuração, links locais, status, marcadores do sumário, cabeçalhos, rodapés Markdown e gates editoriais verificados.")
