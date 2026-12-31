import { StyleSheet, Text, type TextProps } from "react-native";

import { police, useCouleurs, type Couleurs } from "@/theme";

type Props = TextProps & {
  style?: TextProps["style"];
  variante?: keyof typeof styles;
  couleur?: keyof Couleurs;
};

export function Texte({ variante = "corps", couleur = "texte", style, ...reste }: Props) {
  const couleurs = useCouleurs();
  return (
    <Text
      maxFontSizeMultiplier={variante === "titre" ? 1.4 : undefined}
      {...reste}
      style={[styles[variante], { color: couleurs[couleur] }, style]}
    />
  );
}

const styles = StyleSheet.create({
  titre: { fontFamily: police.titre, fontSize: 32, lineHeight: 37, letterSpacing: -0.7 },
  sousTitre: { fontFamily: police.gras, fontSize: 19, lineHeight: 25, letterSpacing: -0.2 },
  corps: { fontFamily: police.normal, fontSize: 17, lineHeight: 26 },
  detail: { fontFamily: police.normal, fontSize: 15, lineHeight: 22 },
  etiquette: { fontFamily: police.gras, fontSize: 15, lineHeight: 20 },
});
