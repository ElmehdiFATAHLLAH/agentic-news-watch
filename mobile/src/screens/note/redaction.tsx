import { router } from "expo-router";
import { useEffect, useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import Animated, {
  cancelAnimation,
  Easing,
  useAnimatedStyle,
  useSharedValue,
  withRepeat,
  withTiming,
} from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Barre } from "@/components/barre";
import { Bouton, BoutonIcone } from "@/components/bouton";
import { Icone } from "@/components/icone";
import { Site } from "@/components/site";
import { Texte } from "@/components/texte";
import { marge, useCouleurs } from "@/theme";
import { compter, ORDRE } from "@/utils/format";
import { supprimerNote } from "@/utils/notes";
import type { Avancement, Note } from "@/utils/types";

const NOMS = {
  recherche: "Recherche",
  tri: "Tri",
  resume: "Résumé",
  redaction: "Rédaction",
};

type Etat = "faite" | "en_cours" | "attente";

export function Redaction({ note }: { note: Note }) {
  const { bottom } = useSafeAreaInsets();
  const { avancement } = note;
  const position = ORDRE.indexOf(avancement?.etape ?? "recherche");
  const reveil = useAttente(5000) && !avancement;

  function arreter() {
    supprimerNote(note.id);
    router.dismissTo("/");
  }

  return (
    <View style={styles.ecran}>
      <Barre>
        <BoutonIcone
          nom="retour"
          label="Retour aux notes"
          onPress={() => router.dismissTo("/")}
        />
      </Barre>
      <ScrollView contentContainerStyle={styles.contenu}>
        <Texte variante="titre" accessibilityRole="header">
          {note.sujet}
        </Texte>
        <View style={styles.etapes}>
          {ORDRE.map((etape, i) => {
            const etat = i < position ? "faite" : i === position ? "en_cours" : "attente";
            const detail =
              etape === "recherche" && reveil
                ? "Démarrage du serveur, environ une minute"
                : avancement && detailEtape(etape, etat, avancement);
            return <Ligne key={etape} nom={NOMS[etape]} etat={etat} detail={detail} />;
          })}
        </View>
        {note.injoignable && (
          <Texte variante="detail" couleur="erreur" accessibilityLiveRegion="polite">
            Le serveur ne répond pas, nouvel essai en cours.
          </Texte>
        )}
        <View style={styles.sites}>
          {avancement?.articles_resumes.map((url) => (
            <Site key={url} url={url} />
          ))}
        </View>
      </ScrollView>
      <View style={[styles.pied, { paddingBottom: Math.max(bottom, 16) }]}>
        <Bouton titre="Arrêter la rédaction" secondaire onPress={arreter} />
      </View>
    </View>
  );
}

function detailEtape(
  etape: (typeof ORDRE)[number],
  etat: Etat,
  avancement: Avancement,
): string | null {
  if (etat === "attente") return null;
  switch (etape) {
    case "recherche":
      return etat === "faite"
        ? compter(avancement.articles_trouves, "article", "trouvé")
        : null;
    case "tri":
      return etat === "faite"
        ? compter(avancement.articles_retenus, "article", "retenu")
        : null;
    case "resume":
      return `${compter(avancement.articles_resumes.length, "article", "résumé")} sur ${avancement.articles_retenus}`;
    case "redaction":
      return null;
  }
}

function useAttente(delai: number): boolean {
  const [ecoule, setEcoule] = useState(false);
  useEffect(() => {
    const minuterie = setTimeout(() => setEcoule(true), delai);
    return () => clearTimeout(minuterie);
  }, [delai]);
  return ecoule;
}

type PropsLigne = { nom: string; etat: Etat; detail: string | null };

function Ligne({ nom, etat, detail }: PropsLigne) {
  const couleurs = useCouleurs();
  return (
    <View style={styles.ligne} accessible accessibilityState={{ busy: etat === "en_cours" }}>
      {etat === "faite" && (
        <View style={[styles.rond, { backgroundColor: couleurs.accent }]}>
          <Icone nom="fait" couleur={couleurs.surAccent} taille={17} trait={2.4} />
        </View>
      )}
      {etat === "en_cours" && <Roue />}
      {etat === "attente" && (
        <View style={[styles.rond, { borderWidth: 2, borderColor: couleurs.contour }]} />
      )}
      <View style={styles.textes}>
        <Texte
          variante="sousTitre"
          couleur={etat === "attente" ? "discret" : "texte"}
          style={styles.nom}
        >
          {nom}
        </Texte>
        {detail && (
          <Texte variante="detail" couleur="discret">
            {detail}
          </Texte>
        )}
      </View>
    </View>
  );
}

function Roue() {
  const couleurs = useCouleurs();
  const angle = useSharedValue(0);
  useEffect(() => {
    angle.set(
      withRepeat(withTiming(360, { duration: 900, easing: Easing.linear }), -1),
    );
    return () => cancelAnimation(angle);
  }, [angle]);
  const rotation = useAnimatedStyle(() => ({
    transform: [{ rotate: `${angle.get()}deg` }],
  }));
  return (
    <Animated.View
      style={[
        styles.rond,
        { borderWidth: 3, borderColor: couleurs.accent, borderRightColor: couleurs.surface },
        rotation,
      ]}
    />
  );
}

const styles = StyleSheet.create({
  ecran: { flex: 1 },
  contenu: { paddingHorizontal: marge, paddingTop: 10, paddingBottom: 24, gap: 32 },
  etapes: { gap: 24 },
  ligne: { flexDirection: "row", gap: 14 },
  rond: {
    width: 26,
    height: 26,
    borderRadius: 13,
    alignItems: "center",
    justifyContent: "center",
  },
  textes: { flex: 1, gap: 2 },
  nom: { fontSize: 18 },
  sites: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  pied: { paddingHorizontal: marge, paddingTop: 12 },
});
