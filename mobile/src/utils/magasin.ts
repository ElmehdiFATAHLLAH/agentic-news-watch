import { useSyncExternalStore } from "react";

/** Valeur partagée entre les écrans. */
export function creerMagasin<T>(initiale: T) {
  let valeur = initiale;
  const ecouteurs = new Set<() => void>();
  const lire = () => valeur;
  const abonner = (ecouteur: () => void) => {
    ecouteurs.add(ecouteur);
    return () => {
      ecouteurs.delete(ecouteur);
    };
  };
  return {
    lire,
    ecrire(suivante: T) {
      valeur = suivante;
      ecouteurs.forEach((ecouteur) => ecouteur());
    },
    useValeur: () => useSyncExternalStore(abonner, lire),
  };
}
