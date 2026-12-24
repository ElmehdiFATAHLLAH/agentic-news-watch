import unicodedata
from collections.abc import Iterable
from urllib.parse import parse_qsl, urlencode, urlsplit

from agentic_news_watch.models.article import Article

PARAMETRES_DE_SUIVI = {"fbclid", "gclid", "msclkid", "mc_cid", "mc_eid"}


def normaliser_url(url: str) -> str:
    """Réduit une URL à une forme comparable."""
    parties = urlsplit(url.strip())
    hote = parties.netloc.lower().removeprefix("www.")
    parametres = [
        (cle, valeur)
        for cle, valeur in parse_qsl(parties.query, keep_blank_values=True)
        if not cle.lower().startswith("utm_") and cle.lower() not in PARAMETRES_DE_SUIVI
    ]
    requete = f"?{urlencode(parametres)}" if parametres else ""
    return f"{hote}{parties.path.rstrip('/')}{requete}"


def normaliser_texte(texte: str) -> str:
    """Retire la casse, les accents, la ponctuation et les espaces en trop."""
    decompose = unicodedata.normalize("NFKD", texte.casefold())
    sans_accents = "".join(c for c in decompose if not unicodedata.combining(c))
    mots = "".join(c if c.isalnum() else " " for c in sans_accents).split()
    return " ".join(mots)


def supprimer_doublons(articles: Iterable[Article]) -> list[Article]:
    """Garde le premier article pour chaque URL ou titre."""
    urls_vues: set[str] = set()
    titres_vus: set[str] = set()
    uniques: list[Article] = []

    for article in articles:
        url = normaliser_url(article.url)
        titre = normaliser_texte(article.titre)
        if url in urls_vues or titre in titres_vus:
            continue

        urls_vues.add(url)
        if titre:
            titres_vus.add(titre)
        uniques.append(article)

    return uniques
