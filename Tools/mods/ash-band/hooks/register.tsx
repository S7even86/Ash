import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Abo, Herzschlag, LeisteAntwort, Reiter, Zustand } from '../types'
import { bandTeile, wechsel } from './band'
import { absturzMelden, chatZeilen, nachRunde, nacht, titelAus } from './chats'
import { bildEintraege, reiterZeilen } from './leiste'

const PY = 'G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe'
const WACHE = 'G:/Game/Tools/hooks/ash_wache.py'
const LEISTE = 'G:/Game/Tools/hooks/ash_leiste.py'
const CHATS = 'H:/ASH/Saved/ash_chats'
const ALLE = 15_000
const LEISTE_ALLE = 20_000
const SCHLAG_ABSTAND = 30_000
const PANE = 'ash'
const REITER: { id: Reiter; name: string }[] = [
  { id: 'chats', name: 'Chats' }, { id: 'log', name: 'Log' }, { id: 'wache', name: 'Wache' },
  { id: 'offen', name: 'Offen' }, { id: 'bilder', name: 'Bilder' },
]

const zustandAtom = atom({ plugin: 'ash-band', key: 'zustand' } as const, null as Zustand | null)
const aboAtom = atom({ plugin: 'ash-band', key: 'abo' } as const, null as Abo)
const leisteAtom = atom({ plugin: 'ash-band', key: 'leiste' } as const, null as LeisteAntwort | null)
const reiterAtom = atom({ plugin: 'ash-band', key: 'reiter' } as const, 'chats' as Reiter)
const nurFehlerAtom = atom({ plugin: 'ash-band', key: 'nurFehler' } as const, true)
const chatsAtom = atom({ plugin: 'ash-band', key: 'chats' } as const, null as Herzschlag[] | null)

let ich = ''
let laeuft = false
let timer: { cancel(): void } | undefined
let leisteLaeuft = false
let leisteTimer: { cancel(): void } | undefined
let herz: Herzschlag | null = null
let letzterSchlag = 0

async function jetztIso($: EngineInterface) {
  return new Date(await $.clock.now()).toISOString()
}

async function schlagen($: EngineInterface, teil: Partial<Herzschlag>) {
  if (!herz) return
  const jetzt = await jetztIso($)
  const neuerZustand = teil.zustand !== undefined && teil.zustand !== herz.zustand
  herz = { ...herz, ...teil, ...(neuerZustand ? { seit: jetzt } : {}), aktualisiert: jetzt }
  letzterSchlag = Date.parse(jetzt)
  const pfad = `${CHATS}/${herz.chat}.json`
  const text = JSON.stringify(herz)
  try {
    await $.fs.write(pfad, text)
  } catch {
    try {
      await $.process.run(['powershell', '-NoProfile', '-Command', `New-Item -ItemType Directory -Force '${CHATS}' | Out-Null`])
      await $.fs.write(pfad, text)
    } catch {
      // Herzschlag ist Zusatz: ein Fehler hier darf den Chat nicht stören
    }
  }
}

async function melden($: EngineInterface, text: string, key: string) {
  if (nacht(await $.clock.now())) return
  try {
    await $.ui.notify(text, { title: 'Ash', key })
  } catch {
    // keine Meldung möglich: Band und Leiste zeigen es trotzdem
  }
}

async function chatsLesen($: EngineInterface) {
  const liste: Herzschlag[] = []
  try {
    for (const eintrag of await $.fs.list(CHATS)) {
      if (eintrag.kind !== 'file' || !eintrag.name.endsWith('.json')) continue
      try {
        liste.push(JSON.parse((await $.fs.read(`${CHATS}/${eintrag.name}`)) as string) as Herzschlag)
      } catch {
        // halb geschriebene oder kaputte Datei überspringen
      }
    }
  } catch {
    // Ordner fehlt noch: leere Liste
  }
  await update($, chatsAtom, () => liste)
}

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
    for (const text of wechsel(alt, neu, ich)) {
      $.ui.toast(text)
      if (text.startsWith('Ash-Wache sperrt')) void melden($, text, `wache-${ich}`)
    }
    if (absturzMelden(alt, neu, ich)) void melden($, 'Editor abgestürzt (dieser Chat hielt die Sperre)', 'editor-absturz')
  } finally {
    laeuft = false
  }
}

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
    await chatsLesen($)
  } finally {
    leisteLaeuft = false
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const ergebnis = await next(e)
    ich = await $.session.id()
    let frueher: Herzschlag | null = null
    try {
      frueher = JSON.parse((await $.fs.read(`${CHATS}/${ich}.json`)) as string) as Herzschlag
    } catch {
      frueher = null
    }
    const jetzt = await jetztIso($)
    herz = frueher ?? {
      chat: ich, ordner: await $.session.cwd(), titel: 'neuer Chat', zustand: 'fertig', seit: jetzt, letzte: '', aktualisiert: jetzt,
    }
    await schlagen($, {})
    timer?.cancel()
    await abfragen($)
    timer = $.clock.every(ALLE, () => {
      void abfragen($)
    })
    await $.command.register({ name: 'ash', description: 'Ash-Seitenleiste öffnen (Chats, Log, Wache, Offen, Bilder)' })
    await $.command.register({ name: 'ash-probe', description: 'Probemeldung des Ash-Bands senden (PC und Handy prüfen)' })
    if (e.surface === 'desktop') void $.ui.open({ id: PANE, title: 'Ash' })
    leisteTimer?.cancel()
    void leisteAbfragen($)
    leisteTimer = $.clock.every(LEISTE_ALLE, () => {
      void leisteAbfragen($)
    })
    return ergebnis
  })

  on('prompt.submit', async ($, e, next) => {
    if (herz && !e.isMeta && !e.text.trim().startsWith('/')) {
      await schlagen($, { zustand: 'arbeitet', ...(herz.titel === 'neuer Chat' ? { titel: titelAus(e.text) } : {}) })
    }
    return next(e)
  })

  on('tool.call', async ($, e, next) => {
    const name: string = e.tool
    if (name === 'AskUserQuestion') {
      await schlagen($, { zustand: 'wartet' })
      void melden($, `Chat wartet: ${herz?.titel ?? ''}`, `wartet-${ich}`)
      const r = await next(e)
      await schlagen($, { zustand: 'arbeitet' })
      return r
    }
    if (name === 'Artifact') {
      const r = await next(e)
      if (/handtest/i.test(JSON.stringify(e))) void melden($, `Handtest bereit: ${herz?.titel ?? ''}`, `handtest-${ich}`)
      return r
    }
    if ((await $.clock.now()) - letzterSchlag > SCHLAG_ABSTAND) await schlagen($, {})
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const r = await next(e)
    const text = r?.text || e.text || '' // Antworttext steht im Ergebnis, die Eingabe kann leer sein
    const zustand = nachRunde(text)
    await schlagen($, { zustand, letzte: text.trim().slice(0, 120) })
    if (zustand === 'wartet') void melden($, `Chat wartet: ${herz?.titel ?? ''}`, `wartet-${ich}`)
    return r
  })

  on('session.end', async ($, e, next) => {
    await schlagen($, { zustand: 'beendet' })
    return next(e)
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

  on('command.run', { command: 'ash-probe' }, async $ => {
    const r = await $.ui.notify('Probemeldung vom Ash-Band: Kommt das am Handy an?', { title: 'Ash', key: 'probe' })
    return { text: `Probemeldung: ${JSON.stringify(r)}` }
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
    if (reiter === 'chats') {
      const z = await read($, zustandAtom)
      const sperre = z && !('fehler' in z) ? z.sperre?.chat ?? null : null
      const zeilen = chatZeilen(await read($, chatsAtom), sperre, ich, await $.clock.now())
      return (
        <Box flexDirection="column">
          {kopf}
          {zeilen.map(zeile => (
            <Text color={zeile.farbe} dimColor={zeile.leise}>{zeile.text}</Text>
          ))}
        </Box>
      )
    }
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
