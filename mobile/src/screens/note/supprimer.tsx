import { router } from "expo-router";
import { Alert, Platform, Pressable, StyleSheet } from "react-native";

import { Texte } from "@/components/texte";
import { supprimerNote } from "@/utils/notes";
import type { Note } from "@/utils/types";

export function Supprimer({ note }: { note: Note }) {
  function supprimer() {
    router.dismissTo("/");
    supprimerNote(note.id);
  }

  function confirmer() {
    if (Platform.OS === "web") {
      if (window.confirm("Supprimer cette note ?")) supprimer();
      return;
    }
    Alert.alert("Supprimer cette note ?", note.sujet, [
      { text: "Annuler", style: "cancel" },
      {
        text: "Supprimer",
        style: "destructive",
        onPress: supprimer,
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
