import CzTax.Certificate
import CzTax.Commands
import CzTax.HealthReport
import CzTax.Property
import CzTax.Views
import CzLaw
import CzFixes
import CzViews
import CzForms

/-! Vazby z typu verejnych vet v nactenem prostredi. Telo dukazu ani seznam jmen v Pythonu
nerozhoduji o tom, zda veta obsahuje danou deklaraci. -/

namespace CzTax.Proofs
open Lean

def libraries := [`CzLaw, `CzFixes, `CzViews, `CzForms, `CzTax]

def selection? (env : Environment) (name : Name) : Option (Name × Name) := do
  let idx ← env.getModuleIdxFor? name
  let mod := env.header.moduleNames[idx.toNat]!
  let lib ← libraries.find? (·.isPrefixOf mod)
  if name.isInternal || env.isProjectionFn name || Meta.isInstanceCore env name then none
  else some (lib, mod)

/-- Zakladni axiomy, na kterych stoji standardni knihovna Leanu. Vlastni axiom, `sorry` ani
`native_decide`, ktere veri prekladaci misto jadru, mezi ne nepatri. -/
def standardAxioms : List Name := [``propext, ``Quot.sound, ``Classical.choice]

/-- Ostatni axiomy, na kterych deklarace stoji primo i pres pomocne vety a definice. -/
def extraAxioms (name : Name) : CoreM (List Name) := do
  return (← collectAxioms name).toList.filter (!standardAxioms.contains ·)

/-- Prochazi i soukrome vety a definice, aby se nepovoleny axiom neskryl v pomocnem kroku. -/
def checkAxioms : CoreM Unit := do
  let env ← getEnv
  let mut errors := []
  for (name, _) in env.constants.toList do
    let some idx := env.getModuleIdxFor? name | continue
    let mod := env.header.moduleNames[idx.toNat]!
    unless libraries.any (·.isPrefixOf mod) do continue
    let extra ← extraAxioms name
    unless extra.isEmpty do errors := s!"{name} ({mod}): {extra}" :: errors
  unless errors.isEmpty do
    throwError "Nepovolene axiomy:\n{"\n".intercalate (errors.mergeSort)}"

run_cmd Lean.Elab.Command.liftCoreM checkAxioms

private def hasParameter : Expr → Bool
  | .mdata _ e | .letE _ _ _ e _ => hasParameter e
  | .forallE .. => true
  | _ => false

/-- Pouze deklarace uvedene primo ve vyroku. Neprochazime vypocet definice ani pomocne vety dukazu. -/
def collect : CoreM Json := do
  let env ← getEnv
  let cited := (CzLaw.allQuotes.flatMap (·.ids)).foldl (·.insert ·) ({} : NameSet)
  let mut entries := []
  for (name, ci) in env.constants.toList do
    let .thmInfo info := ci | continue
    let some (lib, mod) := selection? env name | continue
    -- Lean vytvari take automaticke vety bez zdrojove deklarace, napr. mk.injEq.
    let some location ← findDeclarationRanges? name | continue
    let pos := location.selectionRange.pos
    let refs := info.type.getUsedConstants.toList.filter cited.contains
    let kind := if hasParameter info.type then "obecna" else "priklad"
    let record := Json.mkObj [
      ("knihovna", toJson lib.toString), ("modul", toJson mod.toString),
      ("soubor", toJson (mod.toString.replace "." "/" ++ ".lean")), ("radek", toJson pos.line),
      ("sloupec", toJson (pos.column + 1)), ("druh", toJson kind),
      ("jenVyhlaseneRoky", toJson (info.type.getUsedConstants.contains ``CzLaw.Zdp.Dpfo.Params.Enacted)),
      ("deklarace", toJson ((refs.map toString).mergeSort)) ]
    entries := (toString name, record) :: entries
  return Json.mkObj entries

/-- Vysledek je soucasti stejne binarky jako vypocet, bez cteni zdroju za behu. -/
def catalogue : String := by
  run_tac
    let result ← collect
    (← Lean.Elab.Tactic.getMainGoal).assign (mkStrLit result.compress)

/-- Vsechny vetve dokladu dostanou jednou podklady ze stejneho sestaveni. -/
def bundle (data : Json) : Except String Json := do
  return (data.setObjVal! "quotes" (toJson CzLaw.allQuotes)).setObjVal! "vety" (← Json.parse catalogue)

end CzTax.Proofs
