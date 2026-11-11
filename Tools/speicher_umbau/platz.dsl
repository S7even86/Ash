(fn CharakterPlatzName (CharacterId)
  (bind text (Utilities|String|ToString(Text) CharacterId))
  (return (Utilities|String|Append "CHAR_" text)))
