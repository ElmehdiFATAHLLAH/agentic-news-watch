import AsyncStorage from "@react-native-async-storage/async-storage";
import { randomUUID } from "expo-crypto";
import * as Haptics from "expo-haptics";
import { useEffect } from "react";
import { AppState } from "react-native";

import { lireAcces } from "@/utils/acces";
import { arreterVeille, ErreurApi, lancerVeille, lireVeille } from "@/utils/api";
import { creerMagasin } from "@/utils/magasin";
import type { Avancement, Note } from "@/utils/types";

const NOM = "notes";
const INTERVALLE = 1500;
const INTERROMPUE = "La rédaction a été interrompue.";

const magasin = creerMagasin<Note[]>([]);

export const useNotes = magasin.useValeur;

export function useNote(id: string): Note | undefined {
  return useNotes().find((note) => note.id === id);
}

function enregistrer(notes: Note[]) {
  magasin.ecrire(notes);
  AsyncStorage.setItem(NOM, JSON.stringify(notes)).catch(console.warn);
}

function trouver(id: string) {
  return magasin.lire().find((note) => note.id === id);
}

function modifier(id: string, valeurs: Partial<Note>) {
  enregistrer(
    magasin.lire().map((note) => (note.id === id ? { ...note, ...valeurs } : note)),
  );
}

export async function chargerNotes(): Promise<void> {
  const enregistrees = await AsyncStorage.getItem(NOM);
  if (!enregistrees) return;
  const notes: Note[] = JSON.parse(enregistrees);
  magasin.ecrire(
    notes.map((note) =>
      note.statut === "en_cours" && !note.avancement
        ? { ...note, statut: "echec", erreur: INTERROMPUE }
        : note,
    ),
  );
}

export function creerNote(sujet: string): string {
  const id = randomUUID();
  const note: Note = {
    id,
    sujet,
    date: new Date().toISOString(),
    statut: "en_cours",
    avancement: null,
    resultat: null,
    erreur: null,
    injoignable: false,
  };
  enregistrer([note, ...magasin.lire()]);
  envoyer(id, sujet);
  return id;
}

export function relancerNote({ id, sujet }: Note) {
  modifier(id, {
    statut: "en_cours",
    date: new Date().toISOString(),
    avancement: null,
    erreur: null,
    injoignable: false,
  });
  envoyer(id, sujet);
}

/** Retire la note et arrête sa rédaction si elle est en cours. */
export function supprimerNote(id: string) {
  const note = trouver(id);
  enregistrer(magasin.lire().filter((autre) => autre.id !== id));
  if (note?.statut === "en_cours" && note.avancement) {
    arreterSurServeur(note.avancement.id);
  }
}

function arreterSurServeur(id: string) {
  const acces = lireAcces();
  if (acces) arreterVeille(acces, id).catch(() => {});
}

async function envoyer(id: string, sujet: string) {
  const acces = lireAcces();
  if (!acces) return;
  try {
    const avancement = await lancerVeille(acces, sujet);
    if (trouver(id)) appliquer(id, avancement);
    else arreterSurServeur(avancement.id);
  } catch (erreur) {
    modifier(id, { statut: "echec", erreur: (erreur as Error).message });
  }
}

function appliquer(id: string, avancement: Avancement) {
  const commun = { avancement, injoignable: false };
  switch (avancement.statut) {
    case "en_cours":
      modifier(id, commun);
      break;
    case "terminee":
      modifier(id, { ...commun, statut: "terminee", resultat: avancement.resultat });
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
      break;
    default:
      modifier(id, {
        ...commun,
        statut: "echec",
        erreur: avancement.erreur ?? INTERROMPUE,
      });
  }
}

async function actualiser(id: string, idServeur: string) {
  const acces = lireAcces();
  if (!acces) return;
  try {
    const avancement = await lireVeille(acces, idServeur);
    if (trouver(id)?.avancement?.id === idServeur) appliquer(id, avancement);
  } catch (erreur) {
    if (trouver(id)?.avancement?.id !== idServeur) return;
    const statut = erreur instanceof ErreurApi ? erreur.statut : 0;
    if (statut === 404) modifier(id, { statut: "echec", erreur: INTERROMPUE });
    else if (statut === 401) {
      modifier(id, { statut: "echec", erreur: (erreur as Error).message });
    } else modifier(id, { injoignable: true });
  }
}

/** Suit les notes en cours tant que l'application est ouverte. */
export function useActualisation() {
  const enCours = useNotes().some((note) => note.statut === "en_cours");
  useEffect(() => {
    if (!enCours) return;
    let occupe = false;
    const passer = async () => {
      if (occupe || AppState.currentState !== "active") return;
      occupe = true;
      await Promise.all(
        magasin
          .lire()
          .filter((note) => note.statut === "en_cours")
          .map((note) => note.avancement && actualiser(note.id, note.avancement.id)),
      );
      occupe = false;
    };
    const minuterie = setInterval(passer, INTERVALLE);
    return () => clearInterval(minuterie);
  }, [enCours]);
}
