(fn CharakterIdNeu ()
  (bind g (Guid|NewGuid))
  (return (Utilities|Text|ToText (Guid|ToString(Guid) g))))
