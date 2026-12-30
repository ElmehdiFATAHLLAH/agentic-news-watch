# Résultats des expériences

Expériences réalisées le 30 décembre 2026.

## Protocole

Quatre configurations ont été comparées : deux modèles (`gemini-3.5-flash-lite` et `gemini-3.1-flash-lite`) et deux prompts de résumé (V1 libre, V2 limité à trois puces).

- **Veille :** 15 sujets, avec 8 articles par sujet sauvegardés depuis Tavily. Les quatre configurations reçoivent les mêmes articles.
- **Résumés :** 20 articles de CNN/DailyMail, tirés avec une graine fixe et résumés en anglais, la langue des références.
- **Latence :** l'attente imposée par le quota gratuit n'est pas comptée. Les relances après une erreur du serveur sont comptées.
- **Coût :** calculé à partir des tokens et des prix de l'offre payante. Les expériences ont utilisé l'offre gratuite.

## Veille

| Modèle | Prompt | Notes produites | Sources valides | Au moins 3 sources | Latence moyenne (s) | Latence médiane (s) | Tokens | Coût ($) |
|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | V1 | 100 % | 100 % | 100 % | 34,3 | 31,0 | 11 225 | 0,00694 |
| gemini-3.5-flash-lite | V2 | 100 % | 100 % | 100 % | 32,1 | 28,2 | 10 907 | 0,00642 |
| gemini-3.1-flash-lite | V1 | 100 % | 100 % | 100 % | 25,6 | 11,1 | 11 192 | 0,00476 |
| gemini-3.1-flash-lite | V2 | 100 % | 100 % | 100 % | 15,4 | 10,4 | 11 005 | 0,00454 |

Une source est valide si son URL figure dans les résultats de recherche. Le taux de 100 % s'explique par la conception du système : le modèle cite des numéros et le code ajoute les URL.

Les notes contiennent en moyenne 213 à 242 mots selon la configuration, et citent environ 7 sources.

Les 112 liens distincts cités ont aussi été ouverts automatiquement :

| Réponse du site | Liens |
|---|---|
| Page accessible | 91 |
| Accès automatique refusé (403) | 16 |
| Connexion impossible ou erreur du serveur | 5 |

## Résumés CNN/DailyMail

| Modèle | Prompt | ROUGE-1 | ROUGE-2 | ROUGE-L | Mots | Latence moyenne (s) | Tokens | Coût ($) |
|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | V1 | 0,280 | 0,100 | 0,186 | 83 | 3,9 | 1 129 | 0,00059 |
| gemini-3.5-flash-lite | V2 | 0,322 | 0,128 | 0,235 | 55 | 2,8 | 1 127 | 0,00053 |
| gemini-3.1-flash-lite | V1 | 0,250 | 0,084 | 0,161 | 90 | 0,9 | 1 139 | 0,00044 |
| gemini-3.1-flash-lite | V2 | 0,285 | 0,078 | 0,185 | 60 | 0,8 | 1 133 | 0,00040 |

Les 80 résumés demandés ont été produits.

## Analyse

- **Prompt.** V2 améliore ROUGE-1 et ROUGE-L avec les deux modèles. ROUGE-L est meilleur pour 14 articles sur 20 avec le premier modèle et 15 sur 20 avec le second. Les résumés V2 sont plus courts, donc plus proches des références, qui font 33 mots en moyenne.
- **Modèle.** `gemini-3.5-flash-lite` obtient les meilleurs scores ROUGE. `gemini-3.1-flash-lite` est plus rapide et coûte environ 29 % de moins par note avec V2.
- **Choix.** Les quatre configurations sont équivalentes sur les sources. `gemini-3.1-flash-lite` avec V2 convient à la veille courante. `gemini-3.5-flash-lite` avec V2 est préférable si la qualité des résumés est prioritaire.

## Limites

- L'échantillon est petit et chaque configuration a été exécutée une seule fois. Les faibles écarts ne sont pas concluants.
- La latence dépend de la charge des serveurs de Gemini. La médiane est plus représentative que la moyenne.
- ROUGE compare les mots en commun. Il ne vérifie pas l'exactitude des faits.
- Une source valide n'est pas toujours une source fiable. La recherche renvoie aussi des blogs et des réseaux sociaux.
- Les articles complets ne sont pas sauvegardés. Pendant les expériences, l'agent travaille avec les extraits.
