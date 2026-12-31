import { router } from "expo-router";
import { ScrollView, Share, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Barre } from "@/components/barre";
import { Bouton, BoutonIcone } from "@/components/bouton";
import { Site } from "@/components/site";
import { Texte } from "@/components/texte";
import { Supprimer } from "@/screens/note/supprimer";
import { marge } from "@/theme";
import { dateLongue, textePartage } from "@/utils/format";
import type { Note, Resultat } from "@/utils/types";

export function Contenu({ note, resultat }: { note: Note; resultat: Resultat }) {
  const { bottom } = useSafeAreaInsets();
  const vide = resultat.points.length === 0;
  return (
    <View style={styles.ecran}>
      <Barre>
        <BoutonIcone
          nom="retour"
          label="Retour aux notes"
          onPress={() => router.dismissTo("/")}
        />
        {!vide && (
          <BoutonIcone
            nom="partager"
            label="Partager la note"
            onPress={() => Share.share({ message: textePartage(note.sujet, resultat) })}
          />
        )}
      </Barre>
      <ScrollView contentContainerStyle={[styles.contenu, { paddingBottom: bottom + 24 }]}>
        <View style={styles.entete}>
          <Texte variante="titre" accessibilityRole="header">
            {note.sujet}
          </Texte>
          <Texte variante="detail" couleur="discret">
            {dateLongue(note.date)}
          </Texte>
        </View>
        {vide ? (
          <>
            <Texte>Aucun article pertinent trouvé cette semaine.</Texte>
            <Bouton
              titre="Choisir un autre sujet"
              onPress={() => router.push("/nouvelle")}
            />
          </>
        ) : (
          resultat.message_insuffisance && (
            <Texte variante="detail" couleur="discret">
              {resultat.message_insuffisance}
            </Texte>
          )
        )}
        {resultat.points.map((point) => (
          <View key={point.texte} style={styles.point}>
            <Texte selectable>{point.texte}</Texte>
            <View style={styles.sites}>
              {point.sources.map((url) => (
                <Site
                  key={url}
                  url={url}
                  onPress={() =>
                    router.push({ pathname: "/source", params: { note: note.id, url } })
                  }
                />
              ))}
            </View>
          </View>
        ))}
        <Supprimer note={note} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  ecran: { flex: 1 },
  contenu: { paddingHorizontal: marge, paddingTop: 10, gap: 30 },
  entete: { gap: 6 },
  point: { gap: 12 },
  sites: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
});
