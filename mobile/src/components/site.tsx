import { Image } from "expo-image";
import { useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { police, rayon, useCouleurs } from "@/theme";
import { domaine } from "@/utils/format";

export function LogoSite({ site, taille = 18 }: { site: string; taille?: number }) {
  const couleurs = useCouleurs();
  const [absent, setAbsent] = useState(false);
  const cadre = { width: taille, height: taille, borderRadius: taille / 4 };
  if (absent) {
    return (
      <View style={[styles.lettre, cadre, { backgroundColor: couleurs.contour }]}>
        <Text
          allowFontScaling={false}
          style={{ fontFamily: police.titre, fontSize: taille * 0.62, color: couleurs.texte }}
        >
          {site[0]?.toUpperCase()}
        </Text>
      </View>
    );
  }
  return (
    <Image
      source={`https://www.google.com/s2/favicons?domain=${encodeURIComponent(site)}&sz=64`}
      recyclingKey={site}
      onError={() => setAbsent(true)}
      style={cadre}
    />
  );
}

type Props = { url: string; onPress?: () => void };

export function Site({ url, onPress }: Props) {
  const couleurs = useCouleurs();
  const site = domaine(url);
  return (
    <Pressable
      accessibilityRole={onPress ? "button" : undefined}
      accessibilityLabel={onPress ? `Source ${site}` : site}
      disabled={!onPress}
      hitSlop={5}
      onPress={onPress}
      style={({ pressed }) => [
        styles.site,
        { backgroundColor: couleurs.surface },
        pressed && { opacity: 0.6 },
      ]}
    >
      <LogoSite key={site} site={site} />
      <Text numberOfLines={1} style={[styles.nom, { color: couleurs.texte }]}>
        {site}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  lettre: { alignItems: "center", justifyContent: "center" },
  site: {
    minHeight: 34,
    maxWidth: "100%",
    paddingLeft: 8,
    paddingRight: 11,
    borderRadius: rayon.petit,
    borderCurve: "continuous",
    flexDirection: "row",
    alignItems: "center",
    gap: 7,
  },
  nom: { fontFamily: police.moyen, fontSize: 14, lineHeight: 19, flexShrink: 1 },
});
