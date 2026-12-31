# Application mobile

Application React Native (Expo, SDK 58) qui demande une note au serveur, affiche les
étapes de la rédaction et garde les notes sur le téléphone.

## Lancer

Node.js 22 et l'application Expo Go sont nécessaires.

```bash
cd mobile
npm install
cp .env.example .env
npm start
```

Scanner le QR code avec Expo Go, puis saisir la clé `API_ACCESS_KEY` du serveur.

La version web s'ouvre sur `http://localhost:8081`, seule adresse web acceptée par le
serveur. Le navigateur oublie la clé à la fermeture de l'onglet.

`EXPO_PUBLIC_API_URL` fixe l'adresse du serveur. Sans cette variable, l'écran de
connexion demande aussi l'adresse. Pour un serveur local, lancer Uvicorn avec
`--host 0.0.0.0` et saisir l'adresse IP de l'ordinateur sur le même réseau Wi-Fi, par
exemple `192.168.1.20:8000`.

## Vérifier

```bash
npm run typecheck
npm test
```

## Organisation

| Dossier | Contenu |
|---|---|
| `src/app` | Routes Expo Router |
| `src/screens` | Écrans |
| `src/components` | Boutons, champs, icônes, sources |
| `src/utils` | Appels au serveur, notes enregistrées, mise en forme |
| `src/theme.ts` | Couleurs, polices, espacements |

Sur mobile, la clé d'accès est chiffrée par le téléphone avec `expo-secure-store`. Les notes sont
enregistrées avec AsyncStorage. Le suivi d'une note reprend à la réouverture de
l'application.
Les règles visuelles sont dans [MOBILE-DESIGN.md](MOBILE-DESIGN.md).
