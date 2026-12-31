import type { ReactNode } from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

type Props = { children: ReactNode; feuille?: boolean };

/** Boutons du haut de l'écran. */
export function Barre({ children, feuille = false }: Props) {
  const { top } = useSafeAreaInsets();
  return (
    <View style={[styles.barre, { paddingTop: feuille ? 8 : top + 4 }]}>{children}</View>
  );
}

const styles = StyleSheet.create({
  barre: { paddingHorizontal: 8, flexDirection: "row", justifyContent: "space-between" },
});
