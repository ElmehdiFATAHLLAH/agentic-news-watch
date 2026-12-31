import { router } from "expo-router";
import { useState } from "react";
import { StyleSheet, View } from "react-native";
import { KeyboardAwareScrollView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Barre } from "@/components/barre";
import { Bouton, BoutonIcone } from "@/components/bouton";
import { Champ } from "@/components/champ";
import { Texte } from "@/components/texte";
import { marge } from "@/theme";
import { ADRESSE_INTEGREE, enregistrerAcces, lireAcces } from "@/utils/acces";
import { ErreurApi, verifierAcces } from "@/utils/api";
import { normaliserAdresse } from "@/utils/format";

type Erreurs = { adresse?: string; cle?: string };

export function Connexion() {
  const { bottom } = useSafeAreaInsets();
  const [acces] = useState(lireAcces);
  const [adresse, setAdresse] = useState(acces?.adresse ?? "");
  const [cle, setCle] = useState(acces?.cle ?? "");
  const [erreurs, setErreurs] = useState<Erreurs>({});
  const [occupe, setOccupe] = useState(false);

  async function connecter() {
    const complete = ADRESSE_INTEGREE ?? normaliserAdresse(adresse);
    if (!complete) {
      setErreurs({ adresse: "Cette adresse n’est pas valide." });
      return;
    }
    setErreurs({});
    setOccupe(true);
    try {
      const nouvel = { adresse: complete, cle: cle.trim() };
      await verifierAcces(nouvel);
      await enregistrerAcces(nouvel);
      if (router.canGoBack()) router.back();
      else router.replace("/");
    } catch (erreur) {
      const message = (erreur as Error).message;
      const surCle =
        ADRESSE_INTEGREE || (erreur instanceof ErreurApi && erreur.statut === 401);
      setErreurs(surCle ? { cle: message } : { adresse: message });
    } finally {
      setOccupe(false);
    }
  }

  return (
    <View style={styles.ecran}>
      <Barre>
        {acces ? (
          <BoutonIcone nom="retour" label="Retour aux notes" onPress={() => router.back()} />
        ) : (
          <View style={styles.espace} />
        )}
      </Barre>
      <KeyboardAwareScrollView
        bottomOffset={90}
        keyboardShouldPersistTaps="handled"
        contentContainerStyle={[styles.contenu, { paddingBottom: bottom + 24 }]}
      >
        <Texte variante="titre" accessibilityRole="header">
          Connexion au serveur
        </Texte>
        {!ADRESSE_INTEGREE && (
          <Champ
            label="Adresse du serveur"
            value={adresse}
            onChangeText={setAdresse}
            erreur={erreurs.adresse}
            keyboardType="url"
            textContentType="URL"
            autoComplete="url"
            autoCapitalize="none"
            autoCorrect={false}
          />
        )}
        <Champ
          label="Clé d’accès"
          value={cle}
          onChangeText={setCle}
          erreur={erreurs.cle}
          onSubmitEditing={() => cle.trim() && connecter()}
          secureTextEntry
          textContentType="password"
          autoComplete="current-password"
          autoCapitalize="none"
          autoCorrect={false}
          returnKeyType="go"
        />
        <Bouton
          titre="Se connecter"
          desactive={!cle.trim()}
          occupe={occupe}
          onPress={connecter}
        />
      </KeyboardAwareScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  ecran: { flex: 1 },
  espace: { height: 44 },
  contenu: { paddingHorizontal: marge, paddingTop: 10, gap: 24 },
});
