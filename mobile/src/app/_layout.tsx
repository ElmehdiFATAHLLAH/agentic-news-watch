import {
  SchibstedGrotesk_400Regular,
  SchibstedGrotesk_500Medium,
  SchibstedGrotesk_600SemiBold,
  SchibstedGrotesk_700Bold,
  useFonts,
} from "@expo-google-fonts/schibsted-grotesk";
import { Stack } from "expo-router";
import * as SplashScreen from "expo-splash-screen";
import { StatusBar } from "expo-status-bar";
import * as SystemUI from "expo-system-ui";
import { useEffect, useState } from "react";
import { KeyboardProvider } from "react-native-keyboard-controller";

import { useCouleurs } from "@/theme";
import { chargerAcces } from "@/utils/acces";
import { chargerNotes, useActualisation } from "@/utils/notes";

SplashScreen.preventAutoHideAsync();

export default function Racine() {
  const couleurs = useCouleurs();
  const [policesPretes, erreurPolices] = useFonts({
    SchibstedGrotesk_400Regular,
    SchibstedGrotesk_500Medium,
    SchibstedGrotesk_600SemiBold,
    SchibstedGrotesk_700Bold,
  });
  const [donneesPretes, setDonneesPretes] = useState(false);
  const pret = donneesPretes && (policesPretes || erreurPolices !== null);

  useEffect(() => {
    Promise.all([chargerAcces(), chargerNotes()])
      .catch(console.warn)
      .finally(() => setDonneesPretes(true));
  }, []);

  useEffect(() => {
    if (pret) SplashScreen.hideAsync();
  }, [pret]);

  useEffect(() => {
    SystemUI.setBackgroundColorAsync(couleurs.fond);
  }, [couleurs.fond]);

  useActualisation();

  if (!pret) return null;

  return (
    <KeyboardProvider>
      <StatusBar style="auto" />
      <Stack
        screenOptions={{
          headerShown: false,
          contentStyle: { backgroundColor: couleurs.fond },
        }}
      >
        <Stack.Screen name="nouvelle" options={{ presentation: "modal" }} />
        <Stack.Screen
          name="source"
          options={{
            presentation: "formSheet",
            sheetAllowedDetents: "fitToContents",
            sheetCornerRadius: 18,
          }}
        />
      </Stack>
    </KeyboardProvider>
  );
}
