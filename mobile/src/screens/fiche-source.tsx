import { router } from "expo-router";
import * as WebBrowser from "expo-web-browser";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Bouton, BoutonIcone } from "@/components/bouton";
import { LogoSite } from "@/components/site";
import { Texte } from "@/components/texte";
import { marge, useCouleurs } from "@/theme";
import { domaine, nettoyerExtrait } from "@/utils/format";
import type { Source } from "@/utils/types";

export function FicheSource({ source }: { source: Source }) {
  const couleurs = useCouleurs();
  const { bottom } = useSafeAreaInsets();
  const site = domaine(source.url);
  const extrait = nettoyerExtrait(source.extrait);
  return (
    <View
      style={[
        styles.fiche,
        { backgroundColor: couleurs.fond, paddingBottom: Math.max(bottom, 20) },
      ]}
    >
      <View style={styles.entete}>
        <View style={styles.site}>
          <LogoSite site={site} taille={26} />
          <Texte variante="etiquette" numberOfLines={1} style={styles.nom}>
            {site}
          </Texte>
        </View>
        <BoutonIcone nom="fermer" label="Fermer" onPress={() => router.back()} />
      </View>
      <Texte variante="sousTitre" numberOfLines={4} style={styles.titre}>
        {source.titre}
      </Texte>
      {extrait !== "" && (
        <Texte variante="detail" couleur="discret" numberOfLines={7}>
          {`« ${extrait} »`}
        </Texte>
      )}
      <View style={styles.action}>
        <Bouton
          titre="Ouvrir l’article"
          icone="ouvrir"
          onPress={() => WebBrowser.openBrowserAsync(source.url)}
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  fiche: { paddingHorizontal: marge, paddingTop: 10, gap: 12 },
  entete: { flexDirection: "row", alignItems: "center", marginRight: -12 },
  site: { flex: 1, flexDirection: "row", alignItems: "center", gap: 10 },
  nom: { flexShrink: 1 },
  titre: { fontSize: 22, lineHeight: 28 },
  action: { paddingTop: 10 },
});
