import pytest

from agentic_news_watch.models.resume import ResumeArticle
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.report_writer import rediger_note
from tests.fake_llm import FakeModele

RESUMES = [
    ResumeArticle(titre=f"Article {n}", url=f"https://example.com/{n}", points=["Info"])
    for n in (1, 2, 3)
]


def test_note_contains_only_cited_sources() -> None:
    modele = FakeModele(
        {
            "points": [
                {"texte": "Premier point.", "sources": [3, 1]},
                {"texte": "Second point.", "sources": [1]},
            ]
        }
    )

    note = rediger_note("IA en banque", RESUMES, modele, "Sources insuffisantes.")

    assert "Sources insuffisantes." in note
    assert "- Premier point. [1] [2]" in note
    assert "- Second point. [2]" in note
    assert "1. Article 3 : <https://example.com/3>" in note
    assert "2. Article 1 : <https://example.com/1>" in note
    assert "https://example.com/2" not in note


@pytest.mark.parametrize(
    "point",
    [
        {"texte": "Point.", "sources": [4]},
        {"texte": "Point.", "sources": [0]},
        {"texte": "Point.", "sources": []},
        {"texte": "Voir www.faux.example", "sources": [1]},
    ],
)
def test_invalid_source_is_rejected(point: dict[str, object]) -> None:
    with pytest.raises(LLMError):
        rediger_note("IA en banque", RESUMES, FakeModele({"points": [point]}))


def test_no_summary_does_not_call_model() -> None:
    modele = FakeModele(None)

    note = rediger_note("IA en banque", [], modele)

    assert "Aucun article pertinent" in note
    assert modele.appels == []
