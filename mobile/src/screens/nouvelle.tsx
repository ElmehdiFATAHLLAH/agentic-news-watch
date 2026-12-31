import { router } from "expo-router";
import { useState } from "react";
import { Platform, Pressable, ScrollView, StyleSheet, View } from "react-native";
import { KeyboardStickyView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Barre } from "@/components/barre";
import { Bouton, BoutonIcone } from "@/components/bouton";
import { Champ } from "@/components/champ";
import { Texte } from "@/components/texte";
import { marge } from "@/theme";
import { sujetsRecents } from "@/utils/format";
import { creerNote, useNotes } from "@/utils/notes";

export function Nouvelle() {
  const [saisie, setSaisie] = useState("");
  const recents = sujetsRecents(useNotes());
  const { bottom } = useSafeAreaInsets();
  const sujet = saisie.trim();
  const bas = Math.max(bottom, 16);

  function rediger() {
    if (!sujet) return;
    const id = creerNote(sujet);
    router.replace({ pathname: "/note/[id]", params: { id } });
  }

  return (
    <View style={styles.ecran}>
      <Barre feuille={Platform.OS === "ios"}>
        <BoutonIcone nom="fermer" label="Fermer" onPress={() => router.back()} />
      </Barre>
      <ScrollView
        keyboardShouldPersistTaps="handled"
        style={styles.ecran}
        contentContainerStyle={styles.contenu}
      >
        <Champ
          label="Sujet"
          value={saisie}
          onChangeText={setSaisie}
          onSubmitEditing={rediger}
          autoFocus
          maxLength={200}
          returnKeyType="go"
          submitBehavior="submit"
        />
        {recents.length > 0 && (
          <View>
            <Texte variante="etiquette" couleur="discret" style={styles.recents}>
              Sujets récents
            </Texte>
            {recents.map((recent) => (
              <Pressable
                key={recent}
                accessibilityRole="button"
                onPress={() => setSaisie(recent)}
                style={({ pressed }) => [styles.recent, pressed && { opacity: 0.5 }]}
              >
                <Texte numberOfLines={1}>{recent}</Texte>
              </Pressable>
            ))}
          </View>
        )}
      </ScrollView>
      <KeyboardStickyView offset={{ closed: 0, opened: bas - 12 }}>
        <View style={[styles.pied, { paddingBottom: bas }]}>
          <Bouton titre="Rédiger la note" desactive={!sujet} onPress={rediger} />
        </View>
      </KeyboardStickyView>
    </View>
  );
}

const styles = StyleSheet.create({
  ecran: { flex: 1 },
  contenu: { paddingHorizontal: marge, paddingTop: 10, paddingBottom: 24, gap: 24 },
  recents: { paddingBottom: 4 },
  recent: { minHeight: 48, justifyContent: "center" },
  pied: { paddingHorizontal: marge, paddingTop: 10 },
});
