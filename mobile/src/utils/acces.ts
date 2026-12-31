import * as SecureStore from "expo-secure-store";

import { creerMagasin } from "@/utils/magasin";

export type Acces = { adresse: string; cle: string };

const NOM = "acces";

/** Adresse fixée à la construction de l'application. */
export const ADRESSE_INTEGREE = process.env.EXPO_PUBLIC_API_URL?.replace(/\/+$/, "");

const magasin = creerMagasin<Acces | null>(null);

export const lireAcces = magasin.lire;
export const useAcces = magasin.useValeur;

export async function chargerAcces(): Promise<void> {
  const enregistre = await SecureStore.getItemAsync(NOM);
  if (!enregistre) return;
  const acces: Acces = JSON.parse(enregistre);
  magasin.ecrire({ ...acces, adresse: ADRESSE_INTEGREE ?? acces.adresse });
}

export async function enregistrerAcces(acces: Acces): Promise<void> {
  await SecureStore.setItemAsync(NOM, JSON.stringify(acces));
  magasin.ecrire(acces);
}
