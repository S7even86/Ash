// Logiktest der Chat-Übersicht. Aufruf: node Tools/mods/ash-band/hooks/chats.test.ts
import assert from 'node:assert/strict'
import { absturzMelden, chatZeilen, nachRunde, nacht, titelAus } from './chats.ts'
import { uhr } from './band.ts'
import type { Herzschlag, ZustandOk } from '../types/index.d.ts'

const ICH = 'aaaa1111-x'
const JETZT = Date.parse('2026-11-11T13:00:00Z')
const vor = (min: number) => new Date(JETZT - min * 60_000).toISOString()
const h = (chat: string, zustand: Herzschlag['zustand'], aktualisiertVor: number, letzte = ''): Herzschlag =>
  ({ chat, ordner: 'G:\\Game', titel: `Titel ${chat}`, zustand, seit: vor(aktualisiertVor + 5), letzte, aktualisiert: vor(aktualisiertVor) })

assert.equal(titelAus('  Baue eine neue Axt\nmit Details'), 'Baue eine neue Axt')
assert.equal(titelAus('x'.repeat(80)), `${'x'.repeat(59)}…`)
assert.equal(titelAus('   '), 'neuer Chat')
assert.equal(titelAus('<system-reminder>\nHinweis\n</system-reminder>\n\nBaue eine Axt'), 'Baue eine Axt')
assert.equal(titelAus('<system-reminder>nur Hinweis</system-reminder>'), 'neuer Chat')
assert.equal(titelAus('<command-name>/ash</command-name>'), 'neuer Chat')
assert.equal(nachRunde('Fertig. Soll ich weitermachen?  '), 'wartet')
assert.equal(nachRunde('Fertig.'), 'fertig')
assert.equal(nacht(Date.parse('2026-11-11T22:30:00Z')), true)   // 23:30 Ortszeit
assert.equal(nacht(Date.parse('2026-11-11T06:59:00Z')), true)   // 07:59
assert.equal(nacht(Date.parse('2026-11-11T07:00:00Z')), false)  // 08:00
assert.equal(nacht(Date.parse('2026-07-01T21:00:00Z')), true)   // 23:00 Sommerzeit
assert.equal(nacht(Date.parse('2026-07-01T20:59:00Z')), false)  // 22:59 Sommerzeit

const liste = [
  h('fertig01', 'fertig', 3, 'Erledigt.'),
  h('arbeit01', 'arbeitet', 1),
  h('still001', 'arbeitet', 31),
  h('wartet01', 'wartet', 10, 'Welche Farbe?'),
  h(ICH, 'arbeitet', 0),
  h('weg00001', 'beendet', 121),
  h('ende0001', 'beendet', 10),
]
const zeilen = chatZeilen(liste, 'arbeit01', ICH, JETZT).map(z => `${z.leise ? '~' : ''}${z.farbe ?? ''}:${z.text}`)
assert.deepEqual(zeilen, [
  `error:wartet auf dich · Titel wartet01 · seit ${uhr(vor(15))}`,
  '~:   Welche Farbe?',
  `success:arbeitet · Titel ${ICH} · seit ${uhr(vor(5))} (dieser Chat)`,
  `success:arbeitet · Titel arbeit01 · seit ${uhr(vor(6))} · Editor`,
  `warning:still? · Titel still001 · seit ${uhr(vor(36))}`,
  `:fertig · Titel fertig01 · seit ${uhr(vor(8))}`,
  '~:   Erledigt.',
  `~:beendet · Titel ende0001 · seit ${uhr(vor(15))}`,
])
assert.deepEqual(chatZeilen([], null, ICH, JETZT).map(z => z.text), ['Keine Chats bekannt'])
assert.deepEqual(chatZeilen(null, null, ICH, JETZT).map(z => z.text), ['wird geladen …'])
assert.equal(chatZeilen([h('lang0001', 'fertig', 1, 'y'.repeat(150))], null, ICH, JETZT)[1].text, `   ${'y'.repeat(99)}…`)

const z = (editor: boolean, sperre: string | null): ZustandOk => ({
  editor,
  play: { laeuft: false, seit: null, von: null, chat: null },
  sperre: sperre ? { chat: sperre, geholt: '', zuletzt: '' } : null,
  wache: { modus: 'probe', nacht: false, letzte: null },
})
assert.equal(absturzMelden(z(true, ICH), z(false, null), ICH), true)
assert.equal(absturzMelden(z(true, 'anderer'), z(false, null), ICH), false)
assert.equal(absturzMelden(z(true, null), z(false, null), ICH), false)
assert.equal(absturzMelden(z(false, ICH), z(false, ICH), ICH), false)
assert.equal(absturzMelden(null, z(false, null), ICH), false)
assert.equal(absturzMelden(z(true, ICH), { fehler: 'x' }, ICH), false)

console.log('OK, Chats-Logik')
