import Lean

/-! Evidence vykladu je oddelena od citaci predpisu v CzLaw. -/

namespace CzViews

structure Source where
  path : String
  checked : String
  scope : String

structure ViewSpec where
  id : String
  question : String
  title : String
  revision : Nat
  years : List Nat
  premise : String
  support : String
  sources : List Source
  rules : List Lean.Name

/-- Kontroluje se pri sestaveni registru, nezavisle na zvolenych vstupech. -/
def validate (specs : List ViewSpec) (known : Lean.Name → Bool) : Except String Unit := do
  let mut seen := []
  for s in specs do
    if seen.contains s.id then throw s!"Opakované ID výkladu {s.id}"
    seen := s.id :: seen
    if s.revision == 0 || s.years.isEmpty ||
        [s.id, s.question, s.title, s.premise, s.support].any (·.trimAscii.isEmpty) then
      throw s!"Neúplný popis výkladu {s.id}"
    if s.sources.isEmpty || s.sources.any (fun src =>
        [src.path, src.checked, src.scope].any (·.trimAscii.isEmpty)) then
      throw s!"Chybí zdroj výkladu {s.id}"
    if s.rules.isEmpty || !s.rules.all known then throw s!"Neznámé pravidlo u výkladu {s.id}"

inductive Status where
  | available
  | missing (field : String)
  | outside (reason : String)
  deriving DecidableEq

end CzViews
