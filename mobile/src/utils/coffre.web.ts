/** Le navigateur oublie la clé à la fermeture de l'onglet. */
export async function getItemAsync(nom: string): Promise<string | null> {
  return sessionStorage.getItem(nom);
}

export async function setItemAsync(nom: string, valeur: string): Promise<void> {
  sessionStorage.setItem(nom, valeur);
}
