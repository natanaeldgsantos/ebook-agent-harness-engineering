"""Validação estrutural local, sem dependências externas."""
from pathlib import Path
import re
import sys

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
toc_path = ROOT / "book/table_of_contents.md"
toc_links = re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", toc_path.read_text(encoding="utf-8")) if toc_path.is_file() else []
for chapter in chapters:
    relative = chapter.relative_to(ROOT / "book").as_posix()
    if toc_links.count(relative) != 1:
        errors.append(f"Capítulo ausente ou duplicado no sumário: {relative}")
    if "[Sumário](../table_of_contents.md)" not in chapter.read_text(encoding="utf-8"):
        errors.append(f"Link de retorno ao sumário ausente: {relative}")
if numbers == list(range(1,19)):
    if len(chapters[0].read_text(encoding="utf-8").split()) < 1000:
        errors.append("Capítulo 01 incompleto.")
    for chapter in chapters[1:]:
        if not re.search(r"Status editorial:\*\* planejado", chapter.read_text(encoding="utf-8")):
            errors.append(f"Status planejado ausente: {chapter.name}")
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
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"OK: {len(chapters)} capítulos; configuração, links locais, status e Markdown verificados.")
