// Logiktest der Ash-Leiste. Aufruf: node Tools/mods/ash-band/hooks/leiste.test.ts
import assert from 'node:assert/strict'
import { bildEintraege, reiterZeilen, svgVorschau } from './leiste.ts'
import type { Leiste, LogGruppe } from '../types/index.d.ts'

const g = (art: 'Fehler' | 'Warnung', kategorie: string, zuletzt: string | null, anzahl = 1): LogGruppe =>
  ({ art, kategorie, text: `${kategorie} Text`, anzahl, erst: zuletzt, zuletzt })
const leiste: Leiste = {
  log: {
    summe_fehler: 5, summe_warnungen: 9,
    nur_fehler: [g('Fehler', 'LogX', '2026-11-11T13:05:00+00:00', 5)],
    alle: [g('Fehler', 'LogX', '2026-11-11T13:05:00+00:00', 5), g('Warnung', 'LogA', null, 9)],
  },
  wache: { eintraege: [
    { zeit: '2026-11-11T13:01:00+00:00', chat: '329d8680', was: 'SPERREN', grund: 'kein git stash', befehl: "'git stash'" },
    { zeit: '2026-11-11T13:00:00+00:00', chat: '329d8680', was: 'SPERRE GEHOLT', grund: '', befehl: "'G:/Game'" },
  ] },
  offen: { abschnitte: [{ name: 'Wartet auf S7even', punkte: ['Live-Test'] }, { name: 'Fragen für morgens', punkte: [] }] },
  bilder: { liste: [
    { name: 'a.png', zeit: '2026-11-11T13:02:00+00:00', pfad: 'H:/a.png', vorschau: { jpeg: '/9j/AAA', breite: 320, hoehe: 180 } },
    { name: 'b.png', zeit: '2026-11-11T13:01:00+00:00', pfad: 'H:/b.png', vorschau: null },
  ] },
}
const kurz = (z: { text: string; farbe?: string; titel?: boolean; leise?: boolean }[]) =>
  z.map(x => `${x.titel ? '#' : ''}${x.leise ? '~' : ''}${x.farbe ?? ''}:${x.text}`)

// Log
assert.deepEqual(kurz(reiterZeilen(leiste, 'log', true)), [
  '#:Fehler 5 · Warnungen 9', 'error:14:05 ×5 LogX: LogX Text',
])
assert.deepEqual(kurz(reiterZeilen(leiste, 'log', false)), [
  '#:Fehler 5 · Warnungen 9', 'error:14:05 ×5 LogX: LogX Text', 'warning:--:-- ×9 LogA: LogA Text',
])
const leer: Leiste = { ...leiste, log: { summe_fehler: 0, summe_warnungen: 0, nur_fehler: [], alle: [] } }
assert.deepEqual(kurz(reiterZeilen(leer, 'log', true)), ['#:Fehler 0 · Warnungen 0', '~:Keine Fehler seit Editorstart'])
// Wache
assert.deepEqual(kurz(reiterZeilen(leiste, 'wache', true)), [
  'error:14:01 329d8680 SPERREN: kein git stash', '~:14:00 329d8680 SPERRE GEHOLT',
])
assert.deepEqual(kurz(reiterZeilen({ ...leiste, wache: { eintraege: [] } }, 'wache', true)), ['~:Noch keine Einträge'])
// Offen
assert.deepEqual(kurz(reiterZeilen(leiste, 'offen', true)), [
  '#:Wartet auf S7even', ':• Live-Test', '#:Fragen für morgens', '~:nichts offen',
])
// Fehler einzelner Teile und der ganzen Quelle
assert.deepEqual(kurz(reiterZeilen({ ...leiste, log: { fehler: 'kein Ash.log gefunden' } }, 'log', true)),
  ['error:unbekannt: kein Ash.log gefunden'])
assert.deepEqual(kurz(reiterZeilen({ fehler: 'Zeitlimit' }, 'offen', true)), ['error:unbekannt: Zeitlimit'])
assert.deepEqual(kurz(reiterZeilen(null, 'wache', true)), ['~:wird geladen …'])
// Bilder
const bilder = bildEintraege(leiste)
assert.equal(bilder.length, 2)
assert.deepEqual(bilder[1], { kopf: '14:01 b.png', svg: null, breite: 320, hoehe: 180 })
assert.equal((bilder[0] as { kopf: string }).kopf, '14:02 a.png')
assert.equal((bilder[0] as { svg: string }).svg,
  '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180" viewBox="0 0 320 180">'
  + '<image href="data:image/jpeg;base64,/9j/AAA" width="320" height="180"/></svg>')
assert.deepEqual(kurz(bildEintraege({ ...leiste, bilder: { fehler: 'kein Bilderordner' } }) as never), ['error:unbekannt: kein Bilderordner'])
assert.deepEqual(kurz(bildEintraege({ ...leiste, bilder: { liste: [] } }) as never), ['~:Keine Bilder gefunden'])
// zu großes SVG -> keine Vorschau
assert.equal(svgVorschau({ jpeg: 'A'.repeat(140_000), breite: 320, hoehe: 180 }), null)
assert.equal(svgVorschau(null), null)

console.log('OK, Leiste-Logik')
