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

export type LogGruppe = {
  art: 'Fehler' | 'Warnung'
  kategorie: string
  text: string
  anzahl: number
  erst: string | null
  zuletzt: string | null
}
export type Fehlbar<T> = T | { fehler: string }
export type Vorschau = { jpeg: string; breite: number; hoehe: number }
export type Leiste = {
  log: Fehlbar<{ summe_fehler: number; summe_warnungen: number; nur_fehler: LogGruppe[]; alle: LogGruppe[] }>
  wache: Fehlbar<{ eintraege: { zeit: string; chat: string; was: string; grund: string; befehl: string }[] }>
  offen: Fehlbar<{ abschnitte: { name: string; punkte: string[] }[] }>
  bilder: Fehlbar<{ liste: { name: string; zeit: string; pfad: string; vorschau: Vorschau | null }[] }>
}
export type LeisteAntwort = Leiste | { fehler: string }
export type Reiter = 'chats' | 'log' | 'wache' | 'offen' | 'bilder'
export type Zeile = { text: string; farbe?: 'success' | 'warning' | 'error'; titel?: boolean; leise?: boolean }
export type BildEintrag = { kopf: string; svg: string | null; breite: number; hoehe: number }

export type Herzschlag = {
  chat: string
  ordner: string
  titel: string
  zustand: 'arbeitet' | 'wartet' | 'fertig' | 'beendet'
  seit: string
  letzte: string
  aktualisiert: string
}

declare module 'claude-code' {
  interface PluginState {
    'ash-band': {
      zustand: Zustand | null
      abo: Abo
      leiste: LeisteAntwort | null
      reiter: Reiter
      nurFehler: boolean
      chats: Herzschlag[] | null
    }
  }
}
