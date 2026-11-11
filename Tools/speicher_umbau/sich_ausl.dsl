(fn SicherungAusloesen (Suffix)
  (Variables|Default|SetSicherungMarke :SicherungMarke Suffix)
  (Variables|Default|SetSicherungZ :SicherungZ (+ (Variables|Default|GetSicherungZ) 1)))
