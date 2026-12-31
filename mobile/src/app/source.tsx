import { useLocalSearchParams } from "expo-router";

import { FicheSource } from "@/screens/fiche-source";
import { useNote } from "@/utils/notes";

export default function Page() {
  const { note: id, url } = useLocalSearchParams<{ note: string; url: string }>();
  const source = useNote(id)?.resultat?.sources.find((autre) => autre.url === url);
  return source ? <FicheSource source={source} /> : null;
}
