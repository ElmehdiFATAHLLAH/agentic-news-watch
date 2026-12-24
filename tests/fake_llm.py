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
