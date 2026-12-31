import { router } from "expo-router";
import { ScrollView, StyleSheet } from "react-native";

import { Barre } from "@/components/barre";
import { Bouton, BoutonIcone } from "@/components/bouton";
import { Texte } from "@/components/texte";
import { Supprimer } from "@/screens/note/supprimer";
import { marge } from "@/theme";
import { relancerNote } from "@/utils/notes";
import type { Note } from "@/utils/types";

export function Echec({ note }: { note: Note }) {
  return (
    <>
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
        <Texte>{note.erreur}</Texte>
        <Bouton titre="Relancer la rédaction" onPress={() => relancerNote(note)} />
        <Supprimer note={note} />
      </ScrollView>
    </>
  );
}

const styles = StyleSheet.create({
  contenu: { paddingHorizontal: marge, paddingTop: 10, paddingBottom: 24, gap: 24 },
});
