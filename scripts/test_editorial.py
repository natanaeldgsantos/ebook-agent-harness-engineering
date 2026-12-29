"""Testes do gate editorial com repositórios fictícios; não alteram o livro."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from validate_editorial import validate_editorial, REQUIRED_WORKFLOW_FILES, SPEC_SECTIONS, REVIEW_SECTIONS, CHAPTER_SECTIONS


class EditorialGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in REQUIRED_WORKFLOW_FILES:
            self.write(name, "# Artefato\n")
        self.chapter = "book/part_02_architecture/03_project_structure.md"
        self.spec = "editorial/specs/chapter_03.md"
        self.review = "editorial/reviews/chapter_03.md"
        self.url = "https://example.org/spec"
        self.write("book/appendices/references.md", f"# Referências\n\n## Capítulo 03\n\n- [Fonte]({self.url})\n")
        self.write(self.spec, "# Spec\n\n" + self.sections(SPEC_SECTIONS, {"Critérios de aceite": "| CA-01 | Critério | Teste |"}))
        self.write(self.review, self.review_text())
        self.write(self.chapter, self.chapter_text("em revisão"))

    def write(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def sections(self, headings, overrides=None):
        overrides = overrides or {}
        return "\n\n".join(f"## {name}\n\n{overrides.get(name, 'Texto fictício.')}" for name in headings) + "\n"

    def chapter_text(self, status):
        return f"# Capítulo\n\n> **Status editorial:** {status}\n\n" + self.sections(CHAPTER_SECTIONS, {"Referências": f"- [Fonte]({self.url})"})

    def review_text(self, human="pendente", blockers="0", outcome="encaminhar", criterion="CA-01", evidence="Teste executado", result="atendido", extra=""):
        metadata = f"- **Resultado da revisão técnica:** {outcome}\n- **Bloqueadores abertos:** {blockers}\n- **Aprovação humana:** {human}{extra}"
        return "# Revisão\n\n" + self.sections(REVIEW_SECTIONS, {"Resultado": metadata, "Critérios de aceite": f"| {criterion} | {result} | {evidence} |"})

    def assert_rejected(self, fragment):
        self.assertTrue(any(fragment in error for error in validate_editorial(self.root)))

    def test_valid_review(self):
        self.assertEqual(validate_editorial(self.root), [])

    def test_legacy_and_planned_need_no_spec(self):
        (self.root / self.spec).unlink()
        (self.root / self.review).unlink()
        self.write(self.chapter, self.chapter_text("planejado"))
        self.write("book/part_01_foundations/02_agent_runtime.md", self.chapter_text("em revisão"))
        self.assertEqual(validate_editorial(self.root), [])

    def test_missing_spec(self):
        (self.root / self.spec).unlink()
        self.assert_rejected("especificação ausente")

    def test_writing_requires_spec_not_review(self):
        self.write(self.chapter, self.chapter_text("em escrita"))
        (self.root / self.review).unlink()
        self.assertEqual(validate_editorial(self.root), [])
        (self.root / self.spec).unlink()
        self.assert_rejected("especificação ausente")

    def test_missing_review(self):
        (self.root / self.review).unlink()
        self.assert_rejected("registro de revisão ausente")

    def test_blocker(self):
        self.write(self.review, self.review_text(blockers="1", outcome="bloquear"))
        self.assert_rejected("bloqueadores não resolvidos")
        self.assert_rejected("revisão técnica não encaminhada")

    def test_criteria_mismatch(self):
        self.write(self.review, self.review_text(criterion="CA-02"))
        self.assert_rejected("critérios da revisão divergem")

    def test_criteria_pending(self):
        self.write(self.review, self.review_text(result="pendente"))
        self.assert_rejected("critério de aceite pendente")

    def test_unrecorded_human_approval(self):
        self.write(self.chapter, self.chapter_text("aprovado"))
        self.assert_rejected("aprovação humana sem registro")

    def test_recorded_human_approval(self):
        self.write(self.chapter, self.chapter_text("aprovado"))
        self.write(self.review, self.review_text(human="registrada", extra="\n- **Data da aprovação:** 2026-12-29\n- **Referência da aprovação:** referência fictícia de teste"))
        self.assertEqual(validate_editorial(self.root), [])

    def test_approval_in_review_rejected(self):
        self.write(self.review, self.review_text(human="registrada"))
        self.assert_rejected("aprovação humana deve permanecer pendente")

    def test_reference_mismatch(self):
        self.write("book/appendices/references.md", "# Referências\n")
        self.assert_rejected("referências do capítulo divergem")

    def test_missing_playbook(self):
        (self.root / REQUIRED_WORKFLOW_FILES[0]).unlink()
        self.assert_rejected("Artefato do playbook ausente")


if __name__ == "__main__":
    unittest.main()
