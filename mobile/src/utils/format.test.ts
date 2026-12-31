import assert from "node:assert/strict";
import { test } from "node:test";

import {
  compter,
  dateCourte,
  domaine,
  nettoyerExtrait,
  normaliserAdresse,
  progression,
  sujetsRecents,
  textePartage,
} from "./format.ts";
import type { Avancement, Note } from "./types.ts";

const avancement: Avancement = {
  id: "1",
  statut: "en_cours",
  etape: "resume",
  articles_trouves: 8,
  articles_retenus: 4,
  articles_resumes: ["a", "b"],
  resultat: null,
  erreur: null,
};

test("domaine", () => {
  assert.equal(domaine("https://www.leseco.ma/a/b?c=1"), "leseco.ma");
  assert.equal(domaine("https://m.facebook.com:443/x"), "facebook.com");
  assert.equal(domaine("texte"), "texte");
});

test("pluriel", () => {
  assert.equal(compter(0, "article", "trouvé"), "0 article trouvé");
  assert.equal(compter(1, "article", "trouvé"), "1 article trouvé");
  assert.equal(compter(5, "article", "retenu"), "5 articles retenus");
});

test("la date courte montre l'année seulement si elle change", () => {
  const maintenant = new Date("2027-01-02T12:00:00");
  assert.equal(dateCourte("2027-01-01T12:00:00", maintenant), "1 janv.");
  assert.equal(dateCourte("2026-12-31T12:00:00", maintenant), "31 déc. 2026");
});

test("l'extrait perd son balisage", () => {
  assert.equal(
    nettoyerExtrait('# Titre\n\n* **Gras** et [lien](https://a.b)\n- fin'),
    "Titre Gras et lien fin",
  );
  assert.equal(nettoyerExtrait("Un prix de 3 * 4 - 2"), "Un prix de 3 * 4 - 2");
});

test("la progression avance à chaque étape et reste sous 1", () => {
  const valeurs = [
    progression(null),
    progression({ ...avancement, etape: "recherche" }),
    progression({ ...avancement, etape: "tri" }),
    progression({ ...avancement, articles_retenus: 0, articles_resumes: [] }),
    progression(avancement),
    progression({ ...avancement, etape: "redaction" }),
  ];
  assert.deepEqual(valeurs, [...valeurs].sort((a, b) => a - b));
  assert.ok(valeurs.every((v) => v > 0 && v < 1));
});

test("les sujets récents sont uniques", () => {
  const notes = ["Banque", "banque", "Énergie", "énergie"].map(
    (sujet) => ({ sujet }) as Note,
  );
  assert.deepEqual(sujetsRecents(notes), ["Banque", "Énergie"]);
});

test("le partage numérote les sources", () => {
  const texte = textePartage("Sujet", {
    points: [{ texte: "Fait.", sources: ["https://b.c", "https://a.b"] }],
    sources: [
      { titre: "A", url: "https://a.b", extrait: "" },
      { titre: "B", url: "https://b.c", extrait: "" },
    ],
    message_insuffisance: null,
  });
  assert.equal(
    texte,
    "Sujet\n\nFait. [2, 1]\n\nSources\n\n1. A\nhttps://a.b\n\n2. B\nhttps://b.c",
  );
});

test("adresse du serveur", () => {
  assert.equal(normaliserAdresse(" 192.168.1.20:8000/ "), "http://192.168.1.20:8000");
  assert.equal(normaliserAdresse("veille.onrender.com"), "https://veille.onrender.com");
  assert.equal(normaliserAdresse("http://localhost:8000"), "http://localhost:8000");
  assert.equal(normaliserAdresse(""), null);
  assert.equal(normaliserAdresse("https://"), null);
  assert.equal(normaliserAdresse("deux mots"), null);
});
