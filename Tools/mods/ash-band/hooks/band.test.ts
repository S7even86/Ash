// Logiktest des Ash-Bands. Aufruf: node Tools/mods/ash-band/hooks/band.test.ts
import assert from 'node:assert/strict'
import { bandTeile, uhr, wechsel } from './band.ts'
import type { ZustandOk } from '../types/index.d.ts'

const ICH = '329d8680-aaaa-bbbb-cccc-000000000000'
const JETZT = Date.parse('2026-11-11T13:10:00Z')
const basis: ZustandOk = {
  editor: true,
  play: { laeuft: false, seit: null, von: null, chat: null },
  sperre: null,
  wache: { modus: 'probe', nacht: false, letzte: null },
}
const mit = (teil: Partial<ZustandOk>): ZustandOk => ({ ...basis, ...teil })
const texte = (z: Parameters<typeof bandTeile>[0], abo: Parameters<typeof bandTeile>[1] = null) =>
  bandTeile(z, abo, ICH, JETZT).map(t => `${t.farbe}:${t.text}`)

// Ortszeit mit Sommerzeit
assert.equal(uhr('2026-11-11T13:05:00+00:00'), '14:05')
assert.equal(uhr('2026-07-01T12:00:00Z'), '14:00')
assert.equal(uhr('2026-03-29T00:59:00Z'), '01:59')
assert.equal(uhr('2026-03-29T01:00:00Z'), '03:00')
assert.equal(uhr('2026-10-25T00:59:00Z'), '02:59')
assert.equal(uhr('2026-10-25T01:00:00Z'), '02:00')

// Grundzustand, Kontingent unbekannt
assert.deepEqual(texte(basis), [
  'success:Editor an', 'success:Sperre frei', 'success:Wache Probe, Tag', 'warning:Abo 5 h unbekannt · Woche unbekannt',
])
// unbekannter Zustand
assert.deepEqual(texte(null), ['error:Ash-Zustand unbekannt', 'warning:Abo 5 h unbekannt · Woche unbekannt'])
assert.equal(texte({ fehler: 'kaputt' })[0], 'error:Ash-Zustand unbekannt')
// Kontingent
assert.equal(texte(basis, [{ kind: 'five_hour', percentUsed: 42 }, { kind: 'seven_day', percentUsed: 18 }])[3],
  'success:Abo 5 h 42 % · Woche 18 %')
assert.equal(texte(basis, [{ kind: 'five_hour', percentUsed: 75 }])[3], 'warning:Abo 5 h 75 % · Woche unbekannt')
assert.equal(texte(basis, [{ kind: 'five_hour', percentUsed: 12 }, { kind: 'seven_day', percentUsed: 93 }])[3],
  'error:Abo 5 h 12 % · Woche 93 %')
assert.equal(texte(basis, [])[3], 'warning:Abo 5 h unbekannt · Woche unbekannt')
// Editor aus
assert.equal(texte(mit({ editor: false }))[0], 'warning:Editor aus')
// Play: S7even, dieser Chat, anderer Chat
assert.equal(texte(mit({ play: { laeuft: true, seit: '2026-11-11T13:05:00+00:00', von: 'S7even', chat: null } }))[1],
  'warning:Play seit 14:05 (S7even)')
assert.equal(texte(mit({ play: { laeuft: true, seit: '2026-11-11T13:05:00+00:00', von: 'chat', chat: ICH } }))[1],
  'success:Play seit 14:05 (dieser Chat)')
assert.equal(texte(mit({ play: { laeuft: true, seit: null, von: 'chat', chat: 'ffff0000-x' } }))[1],
  'warning:Play seit ? (anderer Chat)')
// Sperre
assert.equal(texte(mit({ sperre: { chat: ICH, geholt: '2026-11-11T13:00:00+00:00', zuletzt: '' } }))[1],
  'success:Sperre: dieser Chat')
assert.equal(texte(mit({ sperre: { chat: 'ffff0000-x', geholt: '2026-11-11T13:00:00+00:00', zuletzt: '' } }))[1],
  'warning:Sperre: anderer Chat seit 14:00')
// Wache: Nacht, scharf, eigene frische Meldung, fremde oder alte Meldung
const meldung = (was: string, chat = ICH.slice(0, 8), zeit = '2026-11-11T13:05:00+00:00') =>
  mit({ wache: { modus: 'scharf', nacht: true, letzte: { zeit, chat, was, grund: 'kein git stash (CLAUDE.md, Git)' } } })
assert.equal(texte(meldung('SPERREN'))[2], 'error:Wache scharf, Nacht: kein git stash (CLAUDE.md, Git)')
assert.equal(texte(meldung('WÜRDE SPERREN'))[2], 'warning:Wache scharf, Nacht: kein git stash (CLAUDE.md, Git)')
assert.equal(texte(meldung('SPERREN', 'ffff0000'))[2], 'success:Wache scharf, Nacht')
assert.equal(texte(meldung('SPERREN', ICH.slice(0, 8), '2026-11-11T12:59:00+00:00'))[2], 'success:Wache scharf, Nacht')
// langer Grund wird gekürzt
const lang = mit({ wache: { modus: 'probe', nacht: false, letzte: { zeit: '2026-11-11T13:05:00+00:00', chat: ICH.slice(0, 8), was: 'FRAGEN', grund: 'x'.repeat(100) } } })
assert.equal(texte(lang)[2], `warning:Wache Probe, Tag: ${'x'.repeat(59)}…`)

// Einblendungen nur bei Wechsel
assert.deepEqual(wechsel(null, basis, ICH), [])
assert.deepEqual(wechsel(basis, basis, ICH), [])
assert.deepEqual(wechsel(basis, { fehler: 'x' }, ICH), [])
const play = mit({ play: { laeuft: true, seit: '2026-11-11T13:05:00+00:00', von: 'S7even', chat: null } })
assert.deepEqual(wechsel(basis, play, ICH), ['Play gestartet (S7even)'])
assert.deepEqual(wechsel(play, basis, ICH), ['Play beendet'])
const fremd = mit({ sperre: { chat: 'ffff0000-x', geholt: '2026-11-11T13:00:00+00:00', zuletzt: '' } })
assert.deepEqual(wechsel(basis, fremd, ICH), ['Anderer Chat hat jetzt den Editor'])
assert.deepEqual(wechsel(fremd, fremd, ICH), [])
assert.deepEqual(wechsel(basis, meldung('SPERREN'), ICH), ['Ash-Wache sperrt: kein git stash (CLAUDE.md, Git)'])
assert.deepEqual(wechsel(basis, meldung('FRAGEN'), ICH), ['Ash-Wache fragt: kein git stash (CLAUDE.md, Git)'])
assert.deepEqual(wechsel(basis, meldung('WÜRDE SPERREN'), ICH), [])
assert.deepEqual(wechsel(meldung('SPERREN'), meldung('SPERREN'), ICH), [])

console.log('OK, Band-Logik')
