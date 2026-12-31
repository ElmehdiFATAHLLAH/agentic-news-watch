export type Etape = "recherche" | "tri" | "resume" | "redaction";

export type Point = { texte: string; sources: string[] };

export type Source = { titre: string; url: string; extrait: string };

export type Resultat = {
  points: Point[];
  sources: Source[];
  message_insuffisance: string | null;
};

/** Réponse du serveur pour une veille lancée. */
export type Avancement = {
  id: string;
  statut: "en_cours" | "terminee" | "arretee" | "echec";
  etape: Etape;
  articles_trouves: number;
  articles_retenus: number;
  articles_resumes: string[];
  resultat: Resultat | null;
  erreur: string | null;
};

/** Note gardée sur le téléphone. */
export type Note = {
  id: string;
  sujet: string;
  date: string;
  statut: "en_cours" | "terminee" | "echec";
  avancement: Avancement | null;
  resultat: Resultat | null;
  erreur: string | null;
  injoignable: boolean;
};
