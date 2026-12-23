import httpx
from bs4 import BeautifulSoup

MAX_OCTETS_HTML = 2 * 1024 * 1024


def extraire_texte_article(html: str, max_caracteres: int = 12_000) -> str:
    """Extrait le texte principal d'une page HTML et limite sa longueur."""
    if max_caracteres < 1:
        raise ValueError("La limite de caractères doit être positive.")

    page = BeautifulSoup(html, "html.parser")

    for element in page.select("script, style, nav, footer"):
        element.decompose()

    zone_principale = page.find("article")
    if zone_principale is None:
        zone_principale = page.find("main")
    if zone_principale is None:
        zone_principale = page

    texte = zone_principale.get_text(separator=" ", strip=True)
    return texte[:max_caracteres].rstrip()


class ArticleReadError(RuntimeError):
    """Un article n'a pas pu être lu."""


def lire_article(
    url: str,
    *,
    client: httpx.Client,
    domaines_autorises: set[str],
    max_caracteres: int = 12_000,
) -> str:
    """Récupère et extrait le texte d'un article d'une source autorisée."""
    if max_caracteres < 1:
        raise ValueError("La limite de caractères doit être positive.")

    destination = httpx.URL(url)
    if (
        destination.scheme != "https"
        or destination.host not in domaines_autorises
        or destination.port not in (None, 443)
        or destination.userinfo
    ):
        raise ArticleReadError("L’URL de l’article n’est pas autorisée.")

    try:
        with client.stream(
            "GET", destination, timeout=10.0, follow_redirects=False
        ) as reponse:
            reponse.raise_for_status()
            type_contenu = reponse.headers.get("content-type", "").split(";", 1)[0]
            if type_contenu.strip().lower() != "text/html":
                raise ArticleReadError("La réponse reçue n’est pas une page HTML.")

            contenu = bytearray()
            for morceau in reponse.iter_bytes(chunk_size=8192):
                if len(contenu) + len(morceau) > MAX_OCTETS_HTML:
                    raise ArticleReadError("La page dépasse la taille autorisée.")
                contenu.extend(morceau)

            encodage = reponse.encoding or "utf-8"
    except httpx.HTTPError as erreur:
        raise ArticleReadError("Impossible de télécharger l’article.") from erreur

    html = contenu.decode(encodage, errors="replace")
    texte = extraire_texte_article(html, max_caracteres)
    if not texte:
        raise ArticleReadError("Aucun texte n’a été extrait de la page.")

    return texte
