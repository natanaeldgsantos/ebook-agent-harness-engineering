"""Gates editoriais para capítulos iniciados a partir do 03.

Verifica a presença e a consistência de registros declarativos, não a
veracidade das fontes, a qualidade da revisão ou a identidade do aprovador.
"""
from pathlib import Path
import re

from sync_toc import chapter_status, DEVELOPED_STATUSES

FIRST_CHAPTER = 3
SPEC_SECTIONS = (
    "Objetivo", "Escopo", "Objetivos de aprendizagem", "Estrutura planejada",
    "Critérios de aceite", "Plano de verificação",
)
REVIEW_SECTIONS = (
    "Resultado", "Fontes e pesquisa", "Critérios de aceite",
    "Parecer e correções", "Verificações executadas", "Limitações e próximos passos",
)
CHAPTER_SECTIONS = (
    "Objetivos de aprendizagem", "Introdução", "Antipadrões",
    "Checklist de consolidação", "Síntese e próximo passo", "Referências",
)
REQUIRED_WORKFLOW_FILES = (
    "editorial/playbooks/develop_chapter.md", "editorial/agents/editor.md",
    "editorial/agents/researcher.md", "editorial/agents/reviewer.md",
    "editorial/specs/spec_template.md", "editorial/reviews/review_template.md",
)


def section(text, heading):
    match = re.search(rf"^## {re.escape(heading)}\s*$\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def check_sections(text, headings, label, errors):
    for heading in headings:
        if not section(text, heading):
            errors.append(f"{label}: seção ausente ou vazia: {heading}")


def field(text, label):
    match = re.search(rf"^- \*\*{re.escape(label)}:\*\* ([^\n]+)$", text, re.M)
    return match.group(1).strip() if match else ""


def criterion_rows(text):
    return re.findall(r"^\|\s*(CA-\d{2})\s*\|\s*([^|\n]+)\|\s*([^|\n]+)\|\s*$", section(text, "Critérios de aceite"), re.M)


def validate_editorial(root):
    errors = []
    for name in REQUIRED_WORKFLOW_FILES:
        if not (root / name).is_file():
            errors.append(f"Artefato do playbook ausente: {name}")
    bibliography = root / "book/appendices/references.md"
    biblio_text = bibliography.read_text(encoding="utf-8") if bibliography.is_file() else ""
    for chapter in sorted((root / "book").glob("part_*/*.md")):
        number = int(chapter.name.split("_", 1)[0])
        if number < FIRST_CHAPTER:
            continue  # 01 e 02 anteriores ao processo formalizado.
        label = f"Capítulo {number:02d}"
        content = chapter.read_text(encoding="utf-8")
        status = chapter_status(content)
        if status not in DEVELOPED_STATUSES | {"em escrita"}:
            continue
        spec_path = root / f"editorial/specs/chapter_{number:02d}.md"
        review_path = root / f"editorial/reviews/chapter_{number:02d}.md"
        spec = spec_path.read_text(encoding="utf-8") if spec_path.is_file() else ""
        if not spec:
            errors.append(f"{label}: especificação ausente")
        check_sections(spec, SPEC_SECTIONS, f"{label} — spec", errors)
        spec_rows = criterion_rows(spec)
        spec_ids = {rid for rid, *_ in spec_rows}
        if not spec_rows or len(spec_rows) != len(spec_ids):
            errors.append(f"{label}: critérios de aceite ausentes ou duplicados na spec")
        if status not in DEVELOPED_STATUSES:
            continue
        check_sections(content, CHAPTER_SECTIONS, label, errors)
        review = review_path.read_text(encoding="utf-8") if review_path.is_file() else ""
        if not review:
            errors.append(f"{label}: registro de revisão ausente")
        check_sections(review, REVIEW_SECTIONS, f"{label} — revisão", errors)
        outcome = section(review, "Resultado")
        if field(outcome, "Resultado da revisão técnica") != "encaminhar":
            errors.append(f"{label}: revisão técnica não encaminhada")
        if field(outcome, "Bloqueadores abertos") != "0":
            errors.append(f"{label}: bloqueadores não resolvidos ou não registrados")
        human = field(outcome, "Aprovação humana")
        if status == "em revisão" and human != "pendente":
            errors.append(f"{label}: aprovação humana deve permanecer pendente em revisão")
        if status == "aprovado" and (human != "registrada" or not field(outcome, "Referência da aprovação") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", field(outcome, "Data da aprovação"))):
            errors.append(f"{label}: aprovação humana sem registro, referência ou data")
        review_rows = criterion_rows(review)
        review_ids = {rid for rid, *_ in review_rows}
        if review_ids != spec_ids or len(review_rows) != len(review_ids):
            errors.append(f"{label}: critérios da revisão divergem da spec")
        if any(result.strip().casefold() != "atendido" or not evidence.strip() for _, result, evidence in review_rows):
            errors.append(f"{label}: critério de aceite pendente ou sem evidência")
        refs = section(content, "Referências")
        refs_appendix = section(biblio_text, label)
        urls = set(re.findall(r"\]\((https?://[^)\s]+)\)", refs))
        appendix_urls = set(re.findall(r"\]\((https?://[^)\s]+)\)", refs_appendix))
        if not urls or urls != appendix_urls:
            errors.append(f"{label}: referências do capítulo divergem do apêndice")
    return errors
