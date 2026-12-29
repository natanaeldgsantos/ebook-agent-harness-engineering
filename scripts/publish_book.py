"""Adapta Markdown canônico (GFM) ao Quarto em um ambiente temporário."""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
UNNUMBERED = {
    "index.md", "preface.md", "introduction.md", "table_of_contents.md",
}


def prepare(source: Path, target: Path) -> None:
    """Copiar fontes e adaptar apenas a cópia destinada à publicação."""
    for name in ("book", "assets", "references"):
        shutil.copytree(source / name, target / name)
    for name in ("_quarto.yml", "index.qmd"):
        shutil.copy2(source / name, target / name)
    for path in (target / "book").rglob("*.md"):
        content = path.read_text(encoding="utf-8")
        if path.parent == target / "book" and path.name in UNNUMBERED:
            content = re.sub(r"^(# [^\n]+)", r"\1 {.unnumbered}", content, count=1)
        content = re.sub(r"(?m)^```mermaid[ \t]*$", "```{mermaid}", content)
        # The included home page is rendered from the project root, not book/.
        home = target / "book" / "index.md"
        root_index = target / "index.qmd"
        render_dir = target if path == home else path.parent

        def rebase_navigation(line: str) -> str:
            if not line.startswith("**Agent Harness Engineering** ·"):
                return line

            def replace_link(match):
                destination = (path.parent / match.group(2)).resolve()
                if destination == home.resolve():
                    destination = root_index.resolve()
                relative = Path(os.path.relpath(destination, render_dir)).as_posix()
                return f"[{match.group(1)}]({relative})"

            return re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", replace_link, line)

        content = "\n".join(rebase_navigation(line) for line in content.splitlines()) + "\n"
        path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["render", "preview"])
    args = parser.parse_args()
    quarto = shutil.which("quarto")
    if not quarto:
        parser.error("Quarto não encontrado. Instale-o antes de publicar.")
    with tempfile.TemporaryDirectory(prefix="harness_book_") as tmp:
        stage = Path(tmp)
        prepare(ROOT, stage)
        subprocess.run([quarto, args.action], cwd=stage, check=True)
        if args.action == "render":
            shutil.copytree(stage / "dist", ROOT / "dist", dirs_exist_ok=True)


if __name__ == "__main__":
    main()
