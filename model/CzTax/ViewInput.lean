import CzTax.Input
import CzViews

/-! Skupiny se ctou az z rozbalene varianty. Ulozena volba je pri porovnani jen znacka. -/

namespace CzTax.ViewInput
open Lean CzLaw.Zdp.Dpfo CzViews.Zdp.Dpfo.Derivatives

inductive Mode where
  | disabled
  | single
  | compare (g : Grouping)
  | contract (c : CzViews.Zdp.Dpfo.Contracts.Policy)
  | credit (branch : CzViews.Zdp.Dpfo.ForeignCredit.Branch)

def Mode.credit? : Mode → Option CzViews.Zdp.Dpfo.ForeignCredit.Branch
  | .credit b => some b
  | _ => none

def Mode.policy : Mode → Option CzViews.Zdp.Dpfo.Contracts.Policy
  | .contract c => some c
  | _ => none

def Mode.comparing : Mode → Bool
  | .compare _ | .contract _ | .credit _ => true
  | _ => false

structure Selection where
  facts : Facts
  grouping : Grouping
  saved : Option Grouping

private def group (path id : String) (data : Json) : Except String Group := do
  unless identifier id do
    throw s!"{path}: neplatné ID skupiny"
  let a ← inputObj (path ++ "." ++ id) data ["vymezeni", "prijmy", "vydaje"]
  return ⟨id, ← label a "vymezeni", ← derivativeAmount a⟩

def inputs (year : Nat) (j : InputObj) (mode : Mode) : Except String (Option (Facts × Option Grouping)) := do
  let other := j.field "ostatni" (Json.mkObj [])
  let path := j.path ++ ".ostatni.skupinyDerivatu"
  -- Po odeber volbaVykladu.seskupeni zustane podle RFC 7396 prazdny objekt.
  let v ← j.object "volbaVykladu" ["seskupeni", "kontrakty"]
  if v.fields.contains "kontrakty" then throw s!"{v.path}.kontrakty: chybí investicniVypis.kontrakty"
  let selected := v.fields.contains "seskupeni"
  let .ok value := other.getObjVal? "skupinyDerivatu" | do
    if selected then throw s!"{j.path}.volbaVykladu: chybí ostatni.skupinyDerivatu"
    if let .compare _ := mode then throw s!"{path}: k porovnání potřebujete dvě skupiny"
    return none
  if let .disabled := mode then throw s!"{path}: výklady vyžadují roční výpočet jedné osoby samostatně nebo v propojeném plánu"
  if j.fields.contains "spoluprace" then throw s!"{path}: výklady zatím nelze spojit se spoluprací manželů"
  if (other.getObjVal? "derivaty").isOk then throw s!"{path}: nelze spojit s ostatni.derivaty"
  let .obj entries := value | throw s!"{path}: očekávám objekt podle ID"
  let [(ka, va), (kb, vb)] := entries.toList | throw s!"{path}: zadejte právě dvě skupiny s různými ID"
  let a ← group path ka va
  let b ← group path kb vb
  let .isTrue h := (inferInstance : Decidable (a.id ≠ b.id)) | throw s!"{path}: opakované ID"
  let crypto := (other.getObj?.toOption.map (·.toList)).getD [] |>.any (·.1.startsWith "krypto")
  let facts : Facts := ⟨year, a, b, h, crypto⟩
  let saved ← if selected then do
      let id ← label v "seskupeni"
      let some g := find? id | throw s!"{v.path}.seskupeni: neznámý výklad {id}"
      pure (some g)
    else pure none
  return some (facts, saved)

def read (year : Nat) (j : InputObj) (mode : Mode) : Except String (Option Selection) := do
  let some (facts, saved) ← inputs year j mode | return none
  let choice := match mode with | .compare g => some g | _ => saved
  match check year choice with
  | .missing field => throw s!"{j.path}.{field}: zvolte výklad nebo použijte příkaz vyklady"
  | .outside reason => throw s!"{j.path}.ostatni.skupinyDerivatu: {reason}"
  | .available => return choice.map fun g => ⟨facts, g, saved⟩

def Selection.apply (v : Selection) (t : Taxpayer) := applyTo t v.facts v.grouping

def describe (s : CzViews.ViewSpec) (saved : Option String) (limits : List String) : List (String × Json) :=
  [("id", toJson s.id), ("otazka", toJson s.question), ("nazev", toJson s.title),
    ("revize", toJson s.revision), ("roky", toJson s.years), ("opora", toJson s.support),
    ("predpoklad", toJson s.premise), ("omezeni", toJson limits),
    ("ulozenaVolba", toJson saved), ("pravidla", toJson (s.rules.map toString)),
    ("zdroje", toJson (s.sources.map fun r => Json.mkObj [("cesta", toJson r.path),
      ("overeno", toJson r.checked), ("rozsah", toJson r.scope)]))]

structure Record where
  spec : CzViews.ViewSpec
  limits : List String
  saved : Option String
  detail : List (String × Json)

def Record.json (r : Record) := Json.mkObj (describe r.spec r.saved r.limits ++ r.detail)

def Selection.record (v : Selection) : Record :=
  let s := v.grouping.spec
  let src (g : Group) := Json.mkObj [("id", toJson g.id), ("vymezeni", toJson g.description),
    ("prijmy", amountJson g.amount.proceeds), ("vydaje", amountJson g.amount.cost)]
  let target (a : Allocation) := Json.mkObj [("vstupy", toJson a.ids), ("prijmy", amountJson a.amount.proceeds),
    ("vydaje", amountJson a.amount.cost), ("zaklad", amountJson a.amount.gain),
    ("neuplatneneVydaje", amountJson (max (a.amount.cost - a.amount.proceeds) 0))]
  ⟨s, limitations v.facts, v.saved.map (·.spec.id), [
    ("vstupy", toJson [src v.facts.a, src v.facts.b]), ("skupiny", toJson ((resolve v.facts v.grouping).map target))]⟩

end CzTax.ViewInput
