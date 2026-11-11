import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Abo, Zustand } from '../types'
import { bandTeile, wechsel } from './band'

const PY = 'G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe'
const WACHE = 'G:/Game/Tools/hooks/ash_wache.py'
const ALLE = 15_000

const zustandAtom = atom({ plugin: 'ash-band', key: 'zustand' } as const, null as Zustand | null)
const aboAtom = atom({ plugin: 'ash-band', key: 'abo' } as const, null as Abo)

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
}
