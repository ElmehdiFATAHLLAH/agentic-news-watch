import type { Acces } from "@/utils/acces";
import type { Avancement } from "@/utils/types";

/** Un hébergement gratuit met environ une minute à se réveiller. */
const DELAI = 90_000;

export class ErreurApi extends Error {
  readonly statut: number;

  constructor(message: string, statut: number) {
    super(message);
    this.statut = statut;
  }
}

async function appeler(
  acces: Acces,
  chemin: string,
  methode: "GET" | "POST" | "DELETE" = "GET",
  corps?: object,
): Promise<Response> {
  const controle = new AbortController();
  const minuterie = setTimeout(() => controle.abort(), DELAI);
  let reponse: Response;
  try {
    reponse = await fetch(acces.adresse + chemin, {
      method: methode,
      headers: { "X-API-Key": acces.cle, "Content-Type": "application/json" },
      body: corps && JSON.stringify(corps),
      signal: controle.signal,
    });
  } catch {
    throw new ErreurApi("Le serveur ne répond pas.", 0);
  } finally {
    clearTimeout(minuterie);
  }
  if (reponse.ok) return reponse;
  if (reponse.status === 401) {
    throw new ErreurApi("La clé d’accès est refusée.", 401);
  }
  const detail = await reponse
    .json()
    .then((contenu) => contenu?.detail)
    .catch(() => null);
  throw new ErreurApi(
    typeof detail === "string" ? detail : "Le serveur a renvoyé une erreur.",
    reponse.status,
  );
}

export async function verifierAcces(acces: Acces): Promise<void> {
  await appeler(acces, "/acces");
}

export async function lancerVeille(acces: Acces, sujet: string): Promise<Avancement> {
  return (await appeler(acces, "/veilles", "POST", { sujet })).json();
}

export async function lireVeille(acces: Acces, id: string): Promise<Avancement> {
  return (await appeler(acces, `/veilles/${id}`)).json();
}

export async function arreterVeille(acces: Acces, id: string): Promise<void> {
  await appeler(acces, `/veilles/${id}`, "DELETE");
}
