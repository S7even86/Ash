export type Meldung = { zeit: string; chat: string; was: string; grund: string }

export type ZustandOk = {
  editor: boolean
  play: { laeuft: boolean; seit: string | null; von: 'chat' | 'S7even' | null; chat: string | null }
  sperre: { chat: string; geholt: string; zuletzt: string } | null
  wache: { modus: string; nacht: boolean; letzte: Meldung | null }
}

export type Zustand = ZustandOk | { fehler: string }

export type Abo = { kind: string; percentUsed: number; resetsAt?: string }[] | null

export type Teil = { text: string; farbe: 'success' | 'warning' | 'error' }

declare module 'claude-code' {
  interface PluginState {
    'ash-band': { zustand: Zustand | null; abo: Abo }
  }
}
