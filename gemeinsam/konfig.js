// Dasselbe Supabase-Projekt wie vinifeli, aber eigene Tabellen und Funktionen (werkzeug/datenbank.sql).
// Dieser Schlüssel ist öffentlich. Ohne den geheimen Zugangsschlüssel liefert die Datenbank nichts.
export const DATENBANK = "https://rykkwkogdilnaifignvu.supabase.co/rest/v1/rpc/";
export const OEFFENTLICH = "sb_publishable_MdwZc5n_DPuv5scI_CIOWA_VBXDoCBM";

// Welche Rubriken eine App zeigt, in dieser Reihenfolge. Eine neue Rubrik braucht hier einen Eintrag,
// in rubriken.js eine Darstellung, im Panel ein Formular und in datenbank.sql einen erlaubten Namen.
export const APPS = {
  mama: { name: "Mama", rubriken: ["gruss", "region"] },
  papa: { name: "Papa", rubriken: ["raetsel", "gruss"] },
};
export const RUBRIKEN = {
  gruss: "Foto und Gruß",
  region: "Tipps für die Region",
  raetsel: "Rätsel",
};
