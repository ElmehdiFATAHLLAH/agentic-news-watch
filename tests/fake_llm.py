from collections.abc import Callable

from langchain_core.runnables import RunnableLambda


class FakeModele:
    """Renvoie une réponse fixe et garde les messages reçus."""

    def __init__(self, reponse: object) -> None:
        self.reponse = reponse
        self.appels: list[str] = []

    def with_structured_output(self, schema: type) -> RunnableLambda:
        def repondre(messages: list) -> object:
            self.appels.append("\n".join(m.content for m in messages))
            if isinstance(self.reponse, Exception):
                raise self.reponse
            if isinstance(self.reponse, dict):
                return schema(**self.reponse)
            return self.reponse

        return RunnableLambda(repondre)


class FakeModeleParSchema:
    """Calcule une réponse selon le schéma demandé et garde les appels."""

    def __init__(self, reponses: dict[str, Callable[[str], dict]]) -> None:
        self.reponses = reponses
        self.appels: list[tuple[str, str]] = []

    def with_structured_output(self, schema: type) -> RunnableLambda:
        def repondre(messages: list) -> object:
            texte = messages[-1].content
            self.appels.append((schema.__name__, texte))
            return schema(**self.reponses[schema.__name__](texte))

        return RunnableLambda(repondre)

    def compter(self, schema: str) -> int:
        return sum(nom == schema for nom, _ in self.appels)
