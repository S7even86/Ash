// Reine Logik der Chat-Übersicht und der Meldungen (ohne Engine).
import { ortsStunde, uhr } from './band.ts'
import type { Herzschlag, Zeile, Zustand, ZustandOk } from '../types/index.d.ts'

const MINUTE = 60_000
const STILL_NACH = 30 * MINUTE
const BEENDET_WEG = 120 * MINUTE
const RANG = { wartet: 0, arbeitet: 1, still: 2, fertig: 3, beendet: 4 } as const
type Lage = keyof typeof RANG
const NAME: Record<Lage, string> = {
  wartet: 'wartet auf dich', arbeitet: 'arbeitet', still: 'still?', fertig: 'fertig', beendet: 'beendet',
}
const STIL: Record<Lage, Partial<Zeile>> = {
  wartet: { farbe: 'error' }, arbeitet: { farbe: 'success' }, still: { farbe: 'warning' }, fertig: {}, beendet: { leise: true },
}
const kurz = (s: string, n: number) => (s.length > n ? `${s.slice(0, n - 1)}…` : s)

export function titelAus(text: string): string {
  // Systemhinweise und Befehlsblöcke (<system-reminder>…</system-reminder> u. ä.) sind kein Auftrag
  const ohneBloecke = text.replace(/<([a-z-]+)[^>]*>[\s\S]*?<\/\1>/g, '').replace(/<\/?[a-z-]+[^>]*>/g, '')
  const zeile = ohneBloecke.trim().split(/\r?\n/)[0].trim()
  return zeile ? kurz(zeile, 60) : 'neuer Chat'
}

export function nachRunde(text: string): 'wartet' | 'fertig' {
  return text.trim().endsWith('?') ? 'wartet' : 'fertig'
}

/** Nachtruhe 23–8 Uhr Ortszeit: keine Meldungen. */
export function nacht(jetzt: number): boolean {
  const stunde = ortsStunde(jetzt)
  return stunde >= 23 || stunde < 8
}

export function chatZeilen(liste: Herzschlag[] | null, sperreChat: string | null, ich: string, jetzt: number): Zeile[] {
  if (liste === null) return [{ text: 'wird geladen …', leise: true }]
  const sichtbar = liste
    .map(h => {
      const alter = jetzt - Date.parse(h.aktualisiert)
      const lage: Lage = h.zustand === 'arbeitet' && alter > STILL_NACH ? 'still' : h.zustand
      return { h, lage, alter }
    })
    .filter(x => !(x.lage === 'beendet' && x.alter > BEENDET_WEG))
    .sort((a, b) => RANG[a.lage] - RANG[b.lage] || Date.parse(b.h.aktualisiert) - Date.parse(a.h.aktualisiert))
  if (sichtbar.length === 0) return [{ text: 'Keine Chats bekannt', leise: true }]
  return sichtbar.flatMap(({ h, lage }) => {
    const zusatz = `${h.chat === sperreChat ? ' · Editor' : ''}${h.chat === ich ? ' (dieser Chat)' : ''}`
    const kopf: Zeile = { text: `${NAME[lage]} · ${h.titel} · seit ${uhr(h.seit)}${zusatz}`, ...STIL[lage] }
    return h.letzte ? [kopf, { text: `   ${kurz(h.letzte, 100)}`, leise: true }] : [kopf]
  })
}

/** Nur der Chat, der die Sperre hielt, meldet den Absturz (keine Doppelmeldungen). */
export function absturzMelden(alt: Zustand | null, neu: Zustand | null, ich: string): boolean {
  const ok = (z: Zustand | null): z is ZustandOk => z !== null && !('fehler' in z)
  return ok(alt) && ok(neu) && alt.editor && !neu.editor && alt.sperre?.chat === ich
}
