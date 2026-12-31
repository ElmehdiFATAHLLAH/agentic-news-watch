import { useColorScheme } from "react-native";

const clair = {
  fond: "#FFFFFF",
  texte: "#15171A",
  discret: "#5C626B",
  surface: "#F1F2F4",
  contour: "#DADDE2",
  accent: "#2148C7",
  surAccent: "#FFFFFF",
  erreur: "#B3261E",
};

export type Couleurs = typeof clair;

const sombre: Couleurs = {
  fond: "#101215",
  texte: "#F0F1F3",
  discret: "#A4A9B2",
  surface: "#1F2227",
  contour: "#3A3F47",
  accent: "#9DB7FF",
  surAccent: "#101215",
  erreur: "#FFB4AB",
};

export function useCouleurs(): Couleurs {
  return useColorScheme() === "dark" ? sombre : clair;
}

export const marge = 20;

export const rayon = { petit: 9, moyen: 12 };

export const police = {
  normal: "SchibstedGrotesk_400Regular",
  moyen: "SchibstedGrotesk_500Medium",
  gras: "SchibstedGrotesk_600SemiBold",
  titre: "SchibstedGrotesk_700Bold",
};
