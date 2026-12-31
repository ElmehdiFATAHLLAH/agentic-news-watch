import type { Avancement, Etape, Note, Resultat } from "./types";

export const ORDRE: Etape[] = ["recherche", "tri", "resume", "redaction"];

export function domaine(url: string): string {
  const hote = /^https?:\/\/([^/?#:]+)/i.exec(url)?.[1] ?? url;
  return hote.toLowerCase().replace(/^(www|m|amp)\./, "");
}

export function compter(nombre: number, nom: string, adjectif: string): string {
  const pluriel = nombre > 1 ? "s" : "";
  return `${nombre} ${nom}${pluriel} ${adjectif}${pluriel}`;
}

export function dateCourte(iso: string, maintenant = new Date()): string {
  const date = new Date(iso);
  return date.toLocaleDateString("fr-FR", {
    day: "numeric",
    month: "short",
    year: date.getFullYear() === maintenant.getFullYear() ? undefined : "numeric",
  });
}

export function dateLongue(iso: string): string {
  return new Date(iso).toLocaleDateString("fr-FR", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

/** Retire le balisage Markdown laissé par la recherche. */
export function nettoyerExtrait(extrait: string): string {
  return extrait
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/^[ \t]*(#{1,6}|[*>-])[ \t]+/gm, "")
    .replace(/\*\*|__|`/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** Part du travail terminée, entre 0 et 1. */
export function progression(avancement: Avancement | null): number {
  if (!avancement) return 0.03;
  switch (avancement.etape) {
    case "recherche":
      return 0.08;
    case "tri":
      return 0.25;
    case "resume": {
      const total = Math.max(avancement.articles_retenus, 1);
      return 0.35 + 0.45 * Math.min(avancement.articles_resumes.length / total, 1);
    }
    case "redaction":
      return 0.85;
  }
}

export function etapeEnCours(avancement: Avancement | null): string {
  switch (avancement?.etape) {
    case "tri":
      return "Tri des articles";
    case "resume":
      return `Résumé des articles, ${avancement.articles_resumes.length} sur ${avancement.articles_retenus}`;
    case "redaction":
      return "Rédaction de la note";
    default:
      return "Recherche d’articles";
  }
}

export function sujetsRecents(notes: Note[], maximum = 5): string[] {
  const vus = new Map<string, string>();
  for (const { sujet } of notes) {
    const cle = sujet.toLocaleLowerCase("fr");
    if (!vus.has(cle)) vus.set(cle, sujet);
  }
  return [...vus.values()].slice(0, maximum);
}

export function textePartage(sujet: string, resultat: Resultat): string {
  const points = resultat.points.map((point) => {
    const numeros = point.sources.map(
      (url) => resultat.sources.findIndex((source) => source.url === url) + 1,
    );
    return `${point.texte} [${numeros.join(", ")}]`;
  });
  const sources = resultat.sources.map(
    (source, i) => `${i + 1}. ${source.titre}\n${source.url}`,
  );
  return [sujet, ...points, "Sources", ...sources].join("\n\n");
}

/** Complète l'adresse saisie, ou retourne null si elle est inutilisable. */
export function normaliserAdresse(saisie: string): string | null {
  const texte = saisie.trim().replace(/\/+$/, "");
  if (!texte || /\s/.test(texte)) return null;
  const local = /^(localhost|\d+\.\d+\.\d+\.\d+)(:|$)/.test(texte);
  const adresse = /^https?:\/\//i.test(texte)
    ? texte
    : `${local ? "http" : "https"}://${texte}`;
  return /^https?:\/\/[^/:]+(:\d+)?$/i.test(adresse) ? adresse : null;
}
