// Wetter von Open-Meteo, ohne Anmeldung. Gesendet werden nur die gerundeten Koordinaten des Ortes.
const ART = [
  [[0], "sonnig", "klar"], [[1], "meist sonnig", "meist klar"], [[2], "teils bewölkt"], [[3], "bedeckt"], [[45, 48], "Nebel"],
  [[51, 53, 55, 56, 57], "Nieselregen"], [[61, 63, 65, 66, 67], "Regen"], [[71, 73, 75, 77], "Schnee"],
  [[80, 81, 82], "Schauer"], [[85, 86], "Schneeschauer"], [[95, 96, 99], "Gewitter"],
];
const wort = (code, tags = true) => { const a = ART.find(([c]) => c.includes(code)); return a ? (tags ? a[1] : a[2] ?? a[1]) : ""; };

export async function wetter(ort) {
  if (!Number.isFinite(ort?.lat) || !Number.isFinite(ort?.lon)) return null;
  const u = `https://api.open-meteo.com/v1/forecast?latitude=${ort.lat}&longitude=${ort.lon}&current=temperature_2m,weather_code,is_day&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Europe%2FBerlin&forecast_days=1`;
  const r = await fetch(u, { signal: AbortSignal.timeout(8000), referrerPolicy: "no-referrer" });
  if (!r.ok) return null;
  const d = await r.json();
  return {
    grad: Math.round(d.current.temperature_2m), wort: wort(d.current.weather_code, d.current.is_day === 1),
    hoch: Math.round(d.daily.temperature_2m_max[0]), tief: Math.round(d.daily.temperature_2m_min[0]), regen: d.daily.precipitation_probability_max[0],
  };
}

export async function orteSuchen(name) {
  const r = await fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(name)}&count=6&language=de&format=json`, { signal: AbortSignal.timeout(8000), referrerPolicy: "no-referrer" });
  if (!r.ok) throw new Error("Ortssuche nicht erreichbar");
  return ((await r.json()).results ?? []).map((o) => ({ name: o.name, zusatz: [...new Set([o.admin3 ?? o.admin2, o.admin1, o.country])].filter((x) => x && x !== o.name).join(", "), lat: Math.round(o.latitude * 100) / 100, lon: Math.round(o.longitude * 100) / 100 }));
}
