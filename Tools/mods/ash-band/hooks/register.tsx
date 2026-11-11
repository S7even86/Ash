import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Abo, LeisteAntwort, Reiter, Zustand } from '../types'
import { bandTeile, wechsel } from './band'
import { bildEintraege, reiterZeilen } from './leiste'

const PY = 'G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe'
const WACHE = 'G:/Game/Tools/hooks/ash_wache.py'
const ALLE = 15_000

const zustandAtom = atom({ plugin: 'ash-band', key: 'zustand' } as const, null as Zustand | null)
const aboAtom = atom({ plugin: 'ash-band', key: 'abo' } as const, null as Abo)

const LEISTE = 'G:/Game/Tools/hooks/ash_leiste.py'
const LEISTE_ALLE = 20_000
const PANE = 'ash'
const REITER: { id: Reiter; name: string }[] = [
  { id: 'log', name: 'Log' }, { id: 'wache', name: 'Wache' }, { id: 'offen', name: 'Offen' }, { id: 'bilder', name: 'Bilder' },
]

const leisteAtom = atom({ plugin: 'ash-band', key: 'leiste' } as const, null as LeisteAntwort | null)
const reiterAtom = atom({ plugin: 'ash-band', key: 'reiter' } as const, 'log' as Reiter)
const nurFehlerAtom = atom({ plugin: 'ash-band', key: 'nurFehler' } as const, true)

let leisteLaeuft = false
let leisteTimer: { cancel(): void } | undefined

async function leisteAbfragen($: EngineInterface) {
  if (leisteLaeuft) return
  leisteLaeuft = true
  try {
    let neu: LeisteAntwort
    try {
      const r = await $.process.run([PY, '-I', LEISTE], { timeoutMs: 60_000 })
      neu = JSON.parse(r.stdout) as LeisteAntwort
    } catch (fehler) {
      neu = { fehler: String(fehler) }
    }
    await update($, leisteAtom, () => neu)
  } finally {
    leisteLaeuft = false
  }
}

let ich = ''
let laeuft = false
let timer: { cancel(): void } | undefined

async function abfragen($: EngineInterface) {
  if (laeuft) return // vorige Abfrage läuft noch
  laeuft = true
  try {
    let neu: Zustand
    try {
      const r = await $.process.run([PY, '-I', WACHE, '--zustand'], { timeoutMs: 20_000 })
      neu = JSON.parse(r.stdout) as Zustand
    } catch (fehler) {
      neu = { fehler: String(fehler) }
    }
    let abo: Abo = null
    try {
      abo = (await $.session.usage()).rateLimits
    } catch {
      abo = null
    }
    const alt = await read($, zustandAtom)
    await update($, zustandAtom, () => neu)
    await update($, aboAtom, () => abo)
    for (const text of wechsel(alt, neu, ich)) $.ui.toast(text)
  } finally {
    laeuft = false
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const ergebnis = await next(e)
    ich = await $.session.id()
    timer?.cancel()
    await abfragen($)
    timer = $.clock.every(ALLE, () => {
      void abfragen($)
    })
    await $.command.register({ name: 'ash', description: 'Ash-Seitenleiste öffnen (Log, Wache, Offen, Bilder)' })
    if (e.surface === 'desktop') void $.ui.open({ id: PANE, title: 'Ash' })
    leisteTimer?.cancel()
    void leisteAbfragen($)
    leisteTimer = $.clock.every(LEISTE_ALLE, () => {
      void leisteAbfragen($)
    })
    return ergebnis
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) return next(e)
    const z = await read($, zustandAtom)
    const abo = await read($, aboAtom)
    const teile = bandTeile(z, abo, ich, await $.clock.now())
    const { Box, Text } = $.ui.resolve(e)
    return (
      <Box>
        {teile.map((t, i) => (
          <Text color={t.farbe}>
            {i > 0 ? ' · ' : ''}
            {t.text}
          </Text>
        ))}
      </Box>
    )
  })

  on('command.run', { command: 'ash' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Ash' })
    return { text: 'Ash-Seitenleiste geöffnet.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const ui = $.ui.resolve(e)
    const { Box, Text, Button } = ui
    const Svg = 'Svg' in ui ? ui.Svg : undefined
    const l = await read($, leisteAtom)
    const reiter = await read($, reiterAtom)
    const nurFehler = await read($, nurFehlerAtom)
    const kopf = (
      <Box>
        {REITER.map(r => (
          <Button
            key={`reiter-${r.id}`}
            label={r.id === reiter ? `[${r.name}]` : r.name}
            onPress={() => update($, reiterAtom, () => r.id)}
          />
        ))}
        {reiter === 'log' && (
          <Button
            key="filter"
            label={nurFehler ? 'Alle zeigen' : 'Nur Fehler'}
            onPress={() => update($, nurFehlerAtom, v => !v)}
          />
        )}
      </Box>
    )
    if (reiter === 'bilder') {
      const eintraege = bildEintraege(l)
      return (
        <Box flexDirection="column">
          {kopf}
          {eintraege.map(b =>
            'kopf' in b ? (
              <Box flexDirection="column">
                <Text>{b.kopf}</Text>
                {Svg && b.svg ? <Svg source={b.svg} alt={b.kopf} width={b.breite} height={b.hoehe} /> : null}
              </Box>
            ) : (
              <Text color={b.farbe} dimColor={b.leise}>{b.text}</Text>
            ),
          )}
        </Box>
      )
    }
    return (
      <Box flexDirection="column">
        {kopf}
        {reiterZeilen(l, reiter, nurFehler).map(z => (
          <Text color={z.farbe} dimColor={z.leise} weight={z.titel ? 'semibold' : undefined}>
            {z.text}
          </Text>
        ))}
      </Box>
    )
  })
}
