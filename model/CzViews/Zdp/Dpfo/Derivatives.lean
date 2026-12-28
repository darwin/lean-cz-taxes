import CzViews.Basic
import CzLaw.Zdp.Dpfo.TaxBase

namespace CzViews.Zdp.Dpfo.Derivatives
open CzLaw.Zdp.Dpfo

inductive Grouping where
  | joint | separate
  deriving DecidableEq

def choices : List Grouping := [.joint, .separate]

def Grouping.spec (g : Grouping) : ViewSpec := {
  id := "derivatives.grouping." ++ (if g == .joint then "joint" else "separate")
  question := "derivatives.grouping"
  title := if g == .joint then "Společně" else "Odděleně"
  revision := 1
  years := CzLaw.Zdp.Dpfo.Params.all.map (·.year)
  premise := "Stejný rok, zdanitelné příjmy a přiřazené výdaje. Skupiny se nepřekrývají a nesdílejí druh s jinými příjmy."
  support := "hypoteza"
  sources := [⟨"doc/otazky.md#17-deriváty-v--10", "2026-12-20",
    "Otevřená otázka 17. Seskupení konkrétních obchodů zůstává k posouzení."⟩]
  rules := [``DerivativeIncome.gain, ``partial10, ``otherTaxableIncome] }

def find? (id : String) : Option Grouping := choices.find? (fun g => g.spec.id == id)

structure Group where
  id : String
  description : String
  amount : DerivativeIncome

structure Facts where
  year : Nat
  a : Group
  b : Group
  distinct : a.id ≠ b.id
  crypto : Bool

def check (year : Nat) (choice : Option Grouping) : Status :=
  match choice with
  | none => .missing "volbaVykladu.seskupeni"
  | some g =>
    if g.spec.years.contains year then .available
    else .outside s!"Seskupení derivátů pro rok {year} zatím nepodporujeme."

def limitations (f : Facts) : List String := Id.run do
  let mut notes := ["Porovnáváme pouze seskupení. Osvobození a uznatelnost výdajů přebíráme ze zadání."]
  for group in [f.a, f.b] do
    if f.year ≥ 2024 && group.amount.proceeds ≤ otherIncomeExemptLimit .tax2024 then
      notes := notes ++ [s!"Skupina {group.id} může vyžadovat nové posouzení osvobození podle druhu příjmu (otázka 17)."]
  if f.crypto then
    notes := notes ++ ["Společný druh s kryptoaktivy není v porovnání zahrnutý (otázka 17)."]
  return notes

structure Allocation where
  ids : List String
  amount : DerivativeIncome

-- MODEL: [derivatives.grouping.joint] Obe vymezene skupiny tvori jeden druh, vydaje omezujeme az po souctu.
-- MODEL: [derivatives.grouping.separate] Kazda vymezena skupina tvori vlastni druh s vlastnim omezenim vydaju.
def resolve (f : Facts) : Grouping → List Allocation
  | .joint => [⟨[f.a.id, f.b.id], ⟨f.a.amount.proceeds + f.b.amount.proceeds, f.a.amount.cost + f.b.amount.cost⟩⟩]
  | .separate => [⟨[f.a.id], f.a.amount⟩, ⟨[f.b.id], f.b.amount⟩]

def amounts (f : Facts) (g : Grouping) := (resolve f g).map (·.amount)

def applyTo (t : Taxpayer) (f : Facts) (g : Grouping) : Taxpayer :=
  { t with other.derivatives := amounts f g }

end CzViews.Zdp.Dpfo.Derivatives
