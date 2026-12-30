import pytest

from agentic_news_watch.agents.news_agent import NewsAgent
from agentic_news_watch.models.article import Article
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.tools.article_reader import ArticleReadError
from agentic_news_watch.tools.tavily_search import NewsSearchError
from tests.fake_llm import FakeModeleAgent, appel_outil

URL = "https://example.com/"
ARTICLES = [Article(titre=n, url=URL + n, resume="Extrait") for n in "abcd"]
RECHERCHE = appel_outil("rechercher_actualites")


def lire(nom: str):
    return appel_outil("lire_article", url=URL + nom)


def collecter(modele, recherche=None, lecture=None):
    requetes = []
    lues = []

    def chercher(requete):
        requetes.append(requete)
        return ARTICLES

    def telecharger(url):
        lues.append(url)
        return f"Texte de {url}"

    agent = NewsAgent(recherche or chercher, lecture or telecharger, modele)
    return agent.collecter("sujet", "requête"), requetes, lues


def test_agent_can_search_without_reading() -> None:
    collecte, requetes, lues = collecter(FakeModeleAgent(RECHERCHE))

    assert requetes == ["requête"]
    assert collecte.articles == ARTICLES
    assert collecte.textes == {}
    assert lues == []


def test_agent_reads_the_article_it_chooses() -> None:
    modele = FakeModeleAgent(RECHERCHE, lire("b"))

    collecte, _, lues = collecter(modele)

    assert lues == [URL + "b"]
    assert collecte.textes == {URL + "b": f"Texte de {URL}b"}
    assert URL + "b" in modele.retours[0]


def test_agent_cannot_read_unknown_url() -> None:
    inconnue = appel_outil("lire_article", url="https://autre.com/x")
    modele = FakeModeleAgent(inconnue, RECHERCHE, inconnue)

    collecte, _, lues = collecter(modele)

    assert lues == []
    assert collecte.textes == {}
    assert "ne vient pas" in modele.retours[-1]


def test_agent_is_limited_to_one_search_and_three_reads() -> None:
    modele = FakeModeleAgent(
        RECHERCHE, RECHERCHE, lire("a"), lire("b"), lire("c"), lire("d")
    )

    _, requetes, lues = collecter(modele)

    assert len(requetes) == 1
    assert lues == [URL + "a", URL + "b", URL + "c"]


def test_endless_agent_is_stopped() -> None:
    collecte, _, lues = collecter(FakeModeleAgent(RECHERCHE, *[lire("a")] * 50))

    assert collecte.articles == ARTICLES
    assert lues == [URL + "a"]


def test_search_runs_even_if_agent_skips_it() -> None:
    collecte, requetes, _ = collecter(FakeModeleAgent())

    assert requetes == ["requête"]
    assert collecte.articles == ARTICLES


def test_empty_search_is_not_repeated() -> None:
    requetes = []

    def vide(requete):
        requetes.append(requete)
        return []

    collecte, _, _ = collecter(FakeModeleAgent(RECHERCHE), recherche=vide)

    assert collecte.articles == []
    assert len(requetes) == 1


def test_unreadable_article_does_not_stop_agent() -> None:
    def echouer(url):
        raise ArticleReadError("indisponible")

    collecte, _, _ = collecter(FakeModeleAgent(RECHERCHE, lire("a")), lecture=echouer)

    assert collecte.articles == ARTICLES
    assert collecte.textes == {}


def test_errors_keep_their_origin() -> None:
    def echouer(requete):
        raise NewsSearchError("panne")

    with pytest.raises(NewsSearchError):
        collecter(FakeModeleAgent(RECHERCHE), recherche=echouer)
    with pytest.raises(LLMError):
        collecter(FakeModeleAgent(RuntimeError("quota")))
