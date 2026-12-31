import { router } from "expo-router";
import { Alert, Pressable, StyleSheet } from "react-native";

import { Texte } from "@/components/texte";
import { supprimerNote } from "@/utils/notes";
import type { Note } from "@/utils/types";

export function Supprimer({ note }: { note: Note }) {
  function confirmer() {
    Alert.alert("Supprimer cette note ?", note.sujet, [
      { text: "Annuler", style: "cancel" },
      {
        text: "Supprimer",
        style: "destructive",
        onPress: () => {
          router.dismissTo("/");
          supprimerNote(note.id);
        },
      },
    ]);
  }
  return (
    <Pressable
      accessibilityRole="button"
      onPress={confirmer}
      style={({ pressed }) => [styles.bouton, pressed && { opacity: 0.5 }]}
    >
      <Texte variante="etiquette" couleur="erreur">
        Supprimer la note
      </Texte>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  bouton: { minHeight: 44, justifyContent: "center", alignSelf: "flex-start" },
});
