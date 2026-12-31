import logging
from dataclasses import dataclass

from langchain_core.language_models import BaseChatModel
from langgraph.config import get_stream_writer

from agentic_news_watch.agents.news_agent import NewsAgent
from agentic_news_watch.config import Settings
from agentic_news_watch.models.graph_state import GraphState
from agentic_news_watch.services.deduplication import supprimer_doublons
from agentic_news_watch.services.reformulation import (
    RequeteRepeteeError,
    reformuler_requete,
)
from agentic_news_watch.services.relevance import evaluer_pertinence
from agentic_news_watch.services.report_writer import rediger_note
from agentic_news_watch.services.summarization import resumer_article

logger = logging.getLogger(__name__)


@dataclass
class Noeuds:
    settings: Settings
    agent: NewsAgent
    modele: BaseChatModel

    def rechercher(self, state: GraphState) -> GraphState:
        annoncer = get_stream_writer()
        annoncer({"etape": "recherche"})
        collecte = self.agent.collecter(
            state["sujet_initial"], state["requete_courante"]
        )
        logger.info(
            "Recherche %d : %d résultats, %d articles lus",
            state["nombre_reformulations"] + 1,
            len(collecte.articles),
            len(collecte.textes),
        )
        precedents = state["articles_recuperes"]
        uniques = supprimer_doublons([*precedents, *collecte.articles])
        annoncer({"etape": "tri", "articles_trouves": len(uniques)})
        return {
            "articles_recuperes": uniques,
            "nouveaux_articles": uniques[len(precedents) :],
            "textes_complets": {**state["textes_complets"], **collecte.textes},
        }

    def filtrer(self, state: GraphState) -> GraphState:
        anciens = state["articles_pertinents"]
        nouveaux = evaluer_pertinence(
            state["sujet_initial"], state["nouveaux_articles"], self.modele
        )
        retenus = [*anciens, *(a for a in nouveaux if a.pertinent)]
        get_stream_writer()({"articles_retenus": len(retenus)})
        return {"articles_pertinents": retenus}

    def reformuler(self, state: GraphState) -> GraphState:
        """Une requête répétée compte comme un essai et laisse l'historique intact."""
        essais = state["nombre_reformulations"] + 1
        historique = state["historique_requetes"]
        try:
            requete = reformuler_requete(
                state["sujet_initial"], historique, self.modele
            )
        except RequeteRepeteeError:
            logger.warning("Reformulation abandonnée : requête déjà utilisée")
            return {"nombre_reformulations": essais}
        return {
            "requete_courante": requete,
            "historique_requetes": [*historique, requete],
            "nombre_reformulations": essais,
        }

    def resumer(self, state: GraphState) -> GraphState:
        annoncer = get_stream_writer()
        annoncer({"etape": "resume"})
        resumes = []
        for article in state["articles_pertinents"]:
            lu = state["textes_complets"].get(article.url, "")
            texte = max(lu, article.resume.strip(), key=len)
            if texte:
                resumes.append(
                    resumer_article(
                        article,
                        self.modele,
                        self.settings.summary_prompt_version,
                        texte,
                    )
                )
                annoncer({"articles_resumes": [r.url for r in resumes]})
        minimum = self.settings.min_relevant_articles
        message = None
        if len(resumes) < minimum:
            message = f"Sources insuffisantes : {len(resumes)} sur {minimum} attendues."
        return {"resumes_generes": resumes, "message_insuffisance": message}

    def rediger(self, state: GraphState) -> GraphState:
        get_stream_writer()({"etape": "redaction"})
        note = rediger_note(
            state["sujet_initial"],
            state["resumes_generes"],
            self.modele,
            state["message_insuffisance"],
        )
        return {"note_finale": note}
