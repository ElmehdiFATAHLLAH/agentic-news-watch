import { Redirect, useLocalSearchParams } from "expo-router";

import { Contenu } from "@/screens/note/contenu";
import { Echec } from "@/screens/note/echec";
import { Redaction } from "@/screens/note/redaction";
import { useNote } from "@/utils/notes";

export default function Page() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const note = useNote(id);
  if (!note) return <Redirect href="/" />;
  if (note.statut === "en_cours") return <Redaction note={note} />;
  if (note.resultat) return <Contenu note={note} resultat={note.resultat} />;
  return <Echec note={note} />;
}
