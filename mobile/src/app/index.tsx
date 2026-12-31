import { Redirect } from "expo-router";

import { Accueil } from "@/screens/accueil";
import { useAcces } from "@/utils/acces";

export default function Page() {
  return useAcces() ? <Accueil /> : <Redirect href="/connexion" />;
}
