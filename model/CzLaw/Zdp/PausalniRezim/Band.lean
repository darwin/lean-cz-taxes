/-!
# CzLaw.Zdp.PausalniRezim.Band — pasmo pausalniho rezimu

Zakon o danich z prijmu deli pausalni rezim do tri pasem (§ 2a odst. 5). Pasmo urcuje rozhodne
prijmy, zalohu na dan i vymerovaci zaklady obou pojistnych. Sdili ho proto model pausalniho rezimu
s modely pojistneho OSVC.
-/

namespace CzLaw.Zdp.PausalniRezim

/-- § 2a odst. 1 pism. d) a odst. 5: prvni, druhe a treti pasmo pausalniho rezimu. -/
inductive Band where
  | first
  | second
  | third
  deriving Repr, DecidableEq

namespace Band

/-- Cislo pasma, jak ho uvadi zakon. -/
def number : Band → Nat
  | first => 1
  | second => 2
  | third => 3

/-- Vsechna pasma od nejnizsiho. -/
def all : List Band := [first, second, third]

/-- Dane pasmo a vsechna vyssi pasma od nejnizsiho. -/
def andAbove (b : Band) : List Band := all.filter (b.number ≤ ·.number)

end Band

end CzLaw.Zdp.PausalniRezim
