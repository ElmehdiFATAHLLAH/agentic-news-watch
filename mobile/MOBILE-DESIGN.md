# Style de l'application

Outil de lecture calme, identique sur iOS et Android. Style A des maquettes v1.

## Navigation

```
index          Notes
nouvelle       modal
note/[id]      rédaction en cours, note ou erreur selon l'état
source         feuille en bas de l'écran
connexion      premier lancement, puis réglages depuis Notes
```

Pas de barre d'onglets : l'application a une seule liste. Le retour Android suit la pile.

## Couleurs

| Rôle | Clair | Sombre |
|---|---|---|
| Fond | `#FFFFFF` | `#101215` |
| Texte | `#15171A` | `#F0F1F3` |
| Texte discret | `#5C626B` | `#A4A9B2` |
| Surface | `#F1F2F4` | `#1F2227` |
| Contour | `#DADDE2` | `#3A3F47` |
| Accent | `#2148C7` | `#9DB7FF` |
| Erreur | `#B3261E` | `#FFB4AB` |

L'accent sert aux actions et à l'avancement. Le rouge sert aux erreurs et à la suppression.

## Texte

Schibsted Grotesk. Titre 32, sous-titre 19, corps 17, détail 15.

## Règles

- Marge latérale de 20, rayon de 12 pour les boutons et champs, 9 pour les sources.
- Pas de cartes, de bordures ni d'ombres : les blocs sont séparés par l'espace.
- Icônes dessinées pour le projet dans `src/components/icone.tsx`, grille de 24, trait de 1,8.
- Une source est montrée par le logo et le domaine du site.
- Animations limitées à l'avancement. Vibration à la fin d'une note seulement.
