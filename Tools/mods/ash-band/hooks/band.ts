// Reine Logik des Ash-Bands (ohne Engine): Bandteile und Einblendungen aus dem Zustand der Ash-Wache.
import type { Abo, Teil, Zustand, ZustandOk } from '../types/index.d.ts'

const ZEHN_MINUTEN = 10 * 60 * 1000

function letzterSonntag(jahr: number, monat: number): number {
  // monat 0-basiert; Ergebnis: letzter Sonntag des Monats, 01:00 UTC
  const d = new Date(Date.UTC(jahr, monat + 1, 0, 1))
  d.setUTCDate(d.getUTCDate() - d.getUTCDay())
  return d.getTime()
}

function versatzMs(t: number): number {
  const jahr = new Date(t).getUTCFullYear()
  const sommer = t >= letzterSonntag(jahr, 2) && t < letzterSonntag(jahr, 9)
  return (sommer ? 2 : 1) * 3600_000
}

/** ISO-Zeit (UTC) als Ortszeit Europe/Berlin „HH:MM“, Sommerzeit nach EU-Regel. */
export function uhr(iso: string): string {
  const t = Date.parse(iso)
  const d = new Date(t + versatzMs(t))
  return `${String(d.getUTCHours()).padStart(2, '0')}:${String(d.getUTCMinutes()).padStart(2, '0')}`
}

/** Stunde in Ortszeit Europe/Berlin für einen Zeitpunkt in Millisekunden. */
export function ortsStunde(t: number): number {
  return new Date(t + versatzMs(t)).getUTCHours()
}

const ok = (z: Zustand | null): z is ZustandOk => z !== null && !('fehler' in z)

function aboTeil(abo: Abo): Teil {
  const wert = (kind: string) => abo?.find(r => r.kind === kind)?.percentUsed
  const fuenf = wert('five_hour')
  const woche = wert('seven_day')
  const zeig = (v: number | undefined) => (v === undefined ? 'unbekannt' : `${v} %`)
  const hoechst = Math.max(fuenf ?? 0, woche ?? 0)
  const farbe = fuenf === undefined || woche === undefined
    ? (hoechst >= 90 ? 'error' : 'warning')
    : hoechst >= 90 ? 'error' : hoechst >= 70 ? 'warning' : 'success'
  return { text: `Abo 5 h ${zeig(fuenf)} · Woche ${zeig(woche)}`, farbe }
}

function eigeneMeldung(z: ZustandOk, ich: string, jetzt: number) {
  const m = z.wache.letzte
  return m && m.chat === ich.slice(0, 8) && jetzt - Date.parse(m.zeit) < ZEHN_MINUTEN ? m : null
}

export function bandTeile(z: Zustand | null, abo: Abo, ich: string, jetzt: number): Teil[] {
  if (!ok(z)) return [{ text: 'Ash-Zustand unbekannt', farbe: 'error' }, aboTeil(abo)]
  const teile: Teil[] = [{ text: z.editor ? 'Editor an' : 'Editor aus', farbe: z.editor ? 'success' : 'warning' }]
  if (z.play.laeuft) {
    const wer = z.play.von === 'S7even' ? 'S7even' : z.play.chat === ich ? 'dieser Chat' : 'anderer Chat'
    teile.push({ text: `Play seit ${z.play.seit ? uhr(z.play.seit) : '?'} (${wer})`, farbe: wer === 'dieser Chat' ? 'success' : 'warning' })
  }
  if (!z.sperre) teile.push({ text: 'Sperre frei', farbe: 'success' })
  else if (z.sperre.chat === ich) teile.push({ text: 'Sperre: dieser Chat', farbe: 'success' })
  else teile.push({ text: `Sperre: anderer Chat seit ${uhr(z.sperre.geholt)}`, farbe: 'warning' })
  const wache = `Wache ${z.wache.modus === 'scharf' ? 'scharf' : 'Probe'}, ${z.wache.nacht ? 'Nacht' : 'Tag'}`
  const m = eigeneMeldung(z, ich, jetzt)
  if (!m) teile.push({ text: wache, farbe: 'success' })
  else {
    const grund = m.grund.length > 60 ? `${m.grund.slice(0, 59)}…` : m.grund
    teile.push({ text: `${wache}: ${grund}`, farbe: m.was === 'SPERREN' ? 'error' : 'warning' })
  }
  teile.push(aboTeil(abo))
  return teile
}

/** Einblendungstexte für Wechsel zwischen zwei gültigen Abfragen. */
export function wechsel(alt: Zustand | null, neu: Zustand | null, ich: string): string[] {
  if (!ok(alt) || !ok(neu)) return []
  const texte: string[] = []
  if (!alt.play.laeuft && neu.play.laeuft) {
    const wer = neu.play.von === 'S7even' ? 'S7even' : neu.play.chat === ich ? 'dieser Chat' : 'anderer Chat'
    texte.push(`Play gestartet (${wer})`)
  }
  if (alt.play.laeuft && !neu.play.laeuft) texte.push('Play beendet')
  if (neu.sperre && neu.sperre.chat !== ich && alt.sperre?.chat !== neu.sperre.chat) {
    texte.push('Anderer Chat hat jetzt den Editor')
  }
  const m = neu.wache.letzte
  const neuGemeldet = m && JSON.stringify(m) !== JSON.stringify(alt.wache.letzte)
  if (m && neuGemeldet && m.chat === ich.slice(0, 8) && (m.was === 'SPERREN' || m.was === 'FRAGEN')) {
    texte.push(`Ash-Wache ${m.was === 'SPERREN' ? 'sperrt' : 'fragt'}: ${m.grund}`)
  }
  return texte
}
