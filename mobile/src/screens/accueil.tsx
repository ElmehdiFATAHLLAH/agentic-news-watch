import { router } from "expo-router";
import { FlatList, Pressable, StyleSheet, View } from "react-native";
import Animated from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Bouton, BoutonIcone } from "@/components/bouton";
import { Texte } from "@/components/texte";
import { marge, useCouleurs } from "@/theme";
import { dateCourte, etapeEnCours, progression } from "@/utils/format";
import { useNotes } from "@/utils/notes";
import type { Note } from "@/utils/types";

export function Accueil() {
  const notes = useNotes();
  const { top, bottom } = useSafeAreaInsets();
  return (
    <View style={styles.ecran}>
      <View style={[styles.entete, { paddingTop: top + 8 }]}>
        <Texte variante="titre" accessibilityRole="header">
          Notes
        </Texte>
        <BoutonIcone
          nom="reglages"
          label="Connexion"
          onPress={() => router.push("/connexion")}
        />
      </View>
      <FlatList
        data={notes}
        keyExtractor={(note) => note.id}
        renderItem={({ item }) => <Ligne note={item} />}
        contentContainerStyle={styles.liste}
        ListEmptyComponent={
          <Texte couleur="discret" style={styles.vide}>
            Les notes rédigées apparaissent ici.
          </Texte>
        }
      />
      <View style={[styles.pied, { paddingBottom: Math.max(bottom, 16) }]}>
        <Bouton
          titre="Nouvelle note"
          icone="plus"
          onPress={() => router.push("/nouvelle")}
        />
      </View>
    </View>
  );
}

function Ligne({ note }: { note: Note }) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={() => router.push({ pathname: "/note/[id]", params: { id: note.id } })}
      style={({ pressed }) => [styles.ligne, pressed && { opacity: 0.6 }]}
    >
      <View style={styles.sujet}>
        <Texte variante="sousTitre" numberOfLines={2} style={styles.nom}>
          {note.sujet}
        </Texte>
        {note.statut !== "en_cours" && (
          <Texte variante="detail" couleur="discret">
            {dateCourte(note.date)}
          </Texte>
        )}
      </View>
      <Etat note={note} />
    </Pressable>
  );
}

function Etat({ note }: { note: Note }) {
  const couleurs = useCouleurs();
  if (note.statut === "en_cours") {
    return (
      <View style={styles.avancement}>
        <View style={[styles.piste, { backgroundColor: couleurs.surface }]}>
          <Animated.View
            style={{
              height: 4,
              borderRadius: 2,
              backgroundColor: couleurs.accent,
              width: `${progression(note.avancement) * 100}%`,
              transitionProperty: "width",
              transitionDuration: 400,
            }}
          />
        </View>
        <Texte variante="detail" couleur="accent">
          {etapeEnCours(note.avancement)}
        </Texte>
      </View>
    );
  }
  if (!note.resultat) {
    return (
      <Texte variante="detail" couleur="erreur" numberOfLines={2}>
        {note.erreur}
      </Texte>
    );
  }
  return (
    <Texte variante="detail" couleur="discret" numberOfLines={2}>
      {note.resultat.points[0]?.texte ?? "Aucun article pertinent trouvé."}
    </Texte>
  );
}

const styles = StyleSheet.create({
  ecran: { flex: 1 },
  entete: {
    paddingLeft: marge,
    paddingRight: 8,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  liste: { paddingTop: 10, paddingBottom: 16 },
  vide: { paddingHorizontal: marge, paddingTop: 8 },
  ligne: { paddingHorizontal: marge, paddingVertical: 12, gap: 4 },
  sujet: { flexDirection: "row", alignItems: "baseline", gap: 12 },
  nom: { flex: 1 },
  avancement: { gap: 6, paddingTop: 5 },
  piste: { height: 4, borderRadius: 2, overflow: "hidden" },
  pied: { paddingHorizontal: marge, paddingTop: 12 },
});
