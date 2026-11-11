// Reine Aufbereitung der Ash-Leiste (ohne Engine): Zeilen je Reiter und Bildeinträge.
import { uhr } from './band.ts'
import type { BildEintrag, LeisteAntwort, Vorschau, Zeile } from '../types/index.d.ts'

const SVG_GRENZE = 131_072
const zeit = (iso: string | null) => (iso ? uhr(iso) : '--:--')
const unbekannt = (grund: string): Zeile[] => [{ text: `unbekannt: ${grund}`, farbe: 'error' }]

export function svgVorschau(v: Vorschau | null): string | null {
  if (!v) return null
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${v.breite}" height="${v.hoehe}" viewBox="0 0 ${v.breite} ${v.hoehe}">`
    + `<image href="data:image/jpeg;base64,${v.jpeg}" width="${v.breite}" height="${v.hoehe}"/></svg>`
  return svg.length <= SVG_GRENZE ? svg : null
}

export function reiterZeilen(l: LeisteAntwort | null, reiter: 'log' | 'wache' | 'offen', nurFehler: boolean): Zeile[] {
  if (l === null) return [{ text: 'wird geladen …', leise: true }]
  if ('fehler' in l) return unbekannt(l.fehler)
  if (reiter === 'log') {
    const t = l.log
    if ('fehler' in t) return unbekannt(t.fehler)
    const liste = nurFehler ? t.nur_fehler : t.alle
    const kopf: Zeile = { text: `Fehler ${t.summe_fehler} · Warnungen ${t.summe_warnungen}`, titel: true }
    if (liste.length === 0) {
      return [kopf, { text: nurFehler ? 'Keine Fehler seit Editorstart' : 'Keine Meldungen seit Editorstart', leise: true }]
    }
    return [kopf, ...liste.map(g => ({
      text: `${zeit(g.zuletzt)} ×${g.anzahl} ${g.kategorie}: ${g.text}`,
      farbe: g.art === 'Fehler' ? 'error' as const : 'warning' as const,
    }))]
  }
  if (reiter === 'wache') {
    const t = l.wache
    if ('fehler' in t) return unbekannt(t.fehler)
    if (t.eintraege.length === 0) return [{ text: 'Noch keine Einträge', leise: true }]
    return t.eintraege.map(e => {
      const text = `${uhr(e.zeit)} ${e.chat} ${e.was}${e.grund ? `: ${e.grund}` : ''}`
      if (e.was === 'SPERREN') return { text, farbe: 'error' as const }
      if (e.was.endsWith('SPERREN') || e.was.endsWith('FRAGEN')) return { text, farbe: 'warning' as const }
      return { text, leise: true }
    })
  }
  const t = l.offen
  if ('fehler' in t) return unbekannt(t.fehler)
  return t.abschnitte.flatMap(a => [
    { text: a.name, titel: true },
    ...(a.punkte.length ? a.punkte.map(p => ({ text: `• ${p}` })) : [{ text: 'nichts offen', leise: true }]),
  ])
}

export function bildEintraege(l: LeisteAntwort | null): BildEintrag[] | Zeile[] {
  if (l === null) return [{ text: 'wird geladen …', leise: true }]
  if ('fehler' in l) return unbekannt(l.fehler)
  if ('fehler' in l.bilder) return unbekannt(l.bilder.fehler)
  if (l.bilder.liste.length === 0) return [{ text: 'Keine Bilder gefunden', leise: true }]
  return l.bilder.liste.map(b => ({
    kopf: `${uhr(b.zeit)} ${b.name}`,
    svg: svgVorschau(b.vorschau),
    breite: b.vorschau?.breite ?? 320,
    hoehe: b.vorschau?.hoehe ?? 180,
  }))
}
