import httpx
import pytest

from agentic_news_watch.tools.article_reader import (
    ArticleReadError,
    extraire_texte_article,
    lire_article,
)


def test_extrait_le_texte_de_l_article() -> None:
    html = """
    <nav>Menu de navigation</nav>
    <article>
        <h1>Une banque teste un assistant IA</h1>
        <p>Le projet est en phase pilote.</p>
        <script>console.log("Texte à ignorer")</script>
    </article>
    <footer>Pied de page</footer>
    """

    assert extraire_texte_article(html) == (
        "Une banque teste un assistant IA Le projet est en phase pilote."
    )


def test_utilise_main_en_l_absence_d_article() -> None:
    html = "<header>Menu</header><main>Texte principal.</main>"

    assert extraire_texte_article(html) == "Texte principal."


def test_limite_la_longueur_du_texte() -> None:
    html = "<article>Bonjour tout le monde.</article>"

    assert extraire_texte_article(html, max_caracteres=7) == "Bonjour"


def test_rejette_une_limite_nulle() -> None:
    with pytest.raises(ValueError, match="La limite de caractères"):
        extraire_texte_article("<article>Bonjour</article>", max_caracteres=0)



def test_lit_un_article_html() -> None:
    def repondre(request: httpx.Request) -> httpx.Response:
        assert request.url == httpx.URL("https://example.com/article")
        return httpx.Response(
            200,
            headers={"Content-Type": "text/html; charset=utf-8"},
            text="<article><p>La banque teste une IA.</p></article>",
        )

    with httpx.Client(transport=httpx.MockTransport(repondre)) as client:
        texte = lire_article(
            "https://example.com/article",
            client=client,
            domaines_autorises={"example.com"},
        )

    assert texte == "La banque teste une IA."


def test_signale_un_article_introuvable() -> None:
    def repondre(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404)

    with httpx.Client(transport=httpx.MockTransport(repondre)) as client:
        with pytest.raises(ArticleReadError, match="Impossible de télécharger"):
            lire_article(
                "https://example.com/article",
                client=client,
                domaines_autorises={"example.com"},
            )


def test_rejette_un_domaine_non_autorise_avant_la_requete() -> None:
    def repondre(request: httpx.Request) -> httpx.Response:
        pytest.fail("Aucune requête ne doit partir vers ce domaine.")

    with httpx.Client(transport=httpx.MockTransport(repondre)) as client:
        with pytest.raises(ArticleReadError, match="n’est pas autorisée"):
            lire_article(
                "https://example.org/article",
                client=client,
                domaines_autorises={"example.com"},
            )


def test_rejette_une_page_trop_volumineuse() -> None:
    def repondre(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"Content-Type": "text/html"},
            content=b"x" * (2 * 1024 * 1024 + 1),
        )

    with httpx.Client(transport=httpx.MockTransport(repondre)) as client:
        with pytest.raises(ArticleReadError, match="dépasse la taille autorisée"):
            lire_article(
                "https://example.com/article",
                client=client,
                domaines_autorises={"example.com"},
            )
