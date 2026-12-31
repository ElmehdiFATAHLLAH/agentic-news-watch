import { ActivityIndicator, Pressable, StyleSheet, Text } from "react-native";

import { Icone, type NomIcone } from "@/components/icone";
import { police, rayon, useCouleurs } from "@/theme";

type Props = {
  titre: string;
  onPress: () => void;
  icone?: NomIcone;
  secondaire?: boolean;
  desactive?: boolean;
  occupe?: boolean;
};

export function Bouton({ titre, onPress, icone, secondaire, desactive, occupe }: Props) {
  const couleurs = useCouleurs();
  const couleur = secondaire ? couleurs.texte : couleurs.surAccent;
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={titre}
      accessibilityState={{ disabled: desactive, busy: occupe }}
      disabled={desactive || occupe}
      onPress={onPress}
      style={({ pressed }) => [
        styles.bouton,
        {
          backgroundColor: secondaire ? couleurs.surface : couleurs.accent,
          opacity: desactive ? 0.4 : pressed ? 0.8 : 1,
        },
      ]}
    >
      {occupe ? (
        <ActivityIndicator color={couleur} />
      ) : (
        <>
          {icone && <Icone nom={icone} couleur={couleur} taille={22} trait={2.1} />}
          <Text maxFontSizeMultiplier={1.4} style={[styles.titre, { color: couleur }]}>
            {titre}
          </Text>
        </>
      )}
    </Pressable>
  );
}

type PropsIcone = { nom: NomIcone; label: string; onPress: () => void };

export function BoutonIcone({ nom, label, onPress }: PropsIcone) {
  const couleurs = useCouleurs();
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      onPress={onPress}
      style={({ pressed }) => [styles.icone, pressed && { opacity: 0.5 }]}
    >
      <Icone nom={nom} couleur={couleurs.texte} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  bouton: {
    minHeight: 54,
    paddingHorizontal: 16,
    borderRadius: rayon.moyen,
    borderCurve: "continuous",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 9,
  },
  titre: { fontFamily: police.gras, fontSize: 17, lineHeight: 22 },
  icone: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
});
