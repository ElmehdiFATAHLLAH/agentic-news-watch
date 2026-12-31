import { useState } from "react";
import { StyleSheet, TextInput, View, type TextInputProps } from "react-native";

import { Texte } from "@/components/texte";
import { police, rayon, useCouleurs } from "@/theme";

type Props = TextInputProps & { label: string; erreur?: string | null };

export function Champ({ label, erreur, ...reste }: Props) {
  const couleurs = useCouleurs();
  const [actif, setActif] = useState(false);
  const bordure = erreur ? couleurs.erreur : actif ? couleurs.accent : couleurs.surface;
  return (
    <View style={styles.champ}>
      <Texte variante="etiquette">{label}</Texte>
      <TextInput
        accessibilityLabel={label}
        selectionColor={couleurs.accent}
        {...reste}
        onFocus={() => setActif(true)}
        onBlur={() => setActif(false)}
        style={[
          styles.saisie,
          {
            color: couleurs.texte,
            borderColor: bordure,
            backgroundColor: actif ? couleurs.fond : couleurs.surface,
          },
        ]}
      />
      {erreur && (
        <Texte variante="detail" couleur="erreur" accessibilityLiveRegion="polite">
          {erreur}
        </Texte>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  champ: { gap: 8 },
  saisie: {
    minHeight: 56,
    paddingHorizontal: 14,
    borderWidth: 2,
    borderRadius: rayon.moyen,
    borderCurve: "continuous",
    fontFamily: police.moyen,
    fontSize: 18,
  },
});
