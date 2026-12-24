from langchain_core.prompts import ChatPromptTemplate

PROMPT_REFORMULATION = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """Tu écris des requêtes pour un moteur de recherche d'actualités.
Propose une seule requête courte, fidèle au sujet.
Utilise des synonymes ou des termes plus larges.
Ne répète aucune requête déjà utilisée.""",
        ),
        (
            "human",
            """Sujet : {sujet}

Requêtes déjà utilisées :
{historique}""",
        ),
    ]
)
