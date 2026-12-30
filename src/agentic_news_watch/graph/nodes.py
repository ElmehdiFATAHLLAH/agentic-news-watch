import logging
from dataclasses import dataclass

from langchain_core.language_models import BaseChatModel

from agentic_news_watch.agents.news_agent import NewsAgent
from agentic_news_watch.config import Settings
from agentic_news_watch.models.graph_state import GraphState
from agentic_news_watch.services.deduplication import supprimer_doublons
from agentic_news_watch.services.reformulation import reformuler_requete
from agentic_news_watch.services.relevance import evaluer_pertinence
from agentic_news_watch.services.report_writer import rediger_note
from agentic_news_watch.services.summarization import resumer_article

logger = logging.getLogger(__name__)


@dataclass
class Noeuds:
    settings: Settings
    agent: NewsAgent
    modele: BaseChatModel

    def rechercher(self, etat: GraphState) -> GraphState:
        lot = self.agent.rechercher(etat["requete_courante"])
        logger.info(
            "Recherche %d : %d résultats", etat["nombre_reformulations"] + 1, len(lot)
        )
        precedents = etat["articles_recuperes"]
        uniques = supprimer_doublons([*precedents, *lot])
        return {
            "articles_recuperes": uniques,
            "nouveaux_articles": uniques[len(precedents) :],
        }

    def filtrer(self, etat: GraphState) -> GraphState:
        anciens = etat["articles_pertinents"]
        nouveaux = evaluer_pertinence(
            etat["sujet_initial"], etat["nouveaux_articles"], self.modele
        )
        retenus = [*anciens, *(a for a in nouveaux if a.pertinent)]
        return {"articles_pertinents": retenus}

    def reformuler(self, etat: GraphState) -> GraphState:
        historique = etat["historique_requetes"]
        requete = reformuler_requete(etat["sujet_initial"], historique, self.modele)
        return {
            "requete_courante": requete,
            "historique_requetes": [*historique, requete],
            "nombre_reformulations": etat["nombre_reformulations"] + 1,
        }

    def resumer(self, etat: GraphState) -> GraphState:
        resumes = []
        for article in etat["articles_pertinents"]:
            texte = self.agent.texte(article)
            if texte:
                resumes.append(
                    resumer_article(
                        article,
                        self.modele,
                        self.settings.summary_prompt_version,
                        texte,
                    )
                )
        minimum = self.settings.min_relevant_articles
        message = None
        if len(resumes) < minimum:
            message = f"Sources insuffisantes : {len(resumes)} sur {minimum} attendues."
        return {"resumes_generes": resumes, "message_insuffisance": message}

    def rediger(self, etat: GraphState) -> GraphState:
        note = rediger_note(
            etat["sujet_initial"],
            etat["resumes_generes"],
            self.modele,
            etat["message_insuffisance"],
        )
        return {"note_finale": note}
