import CzTax.Commands
import CzTax.Views
import CzLaw
import CzFixes
import CzViews

/-! Vazby z typu verejnych vet v nactenem prostredi. Telo dukazu ani seznam jmen v Pythonu
nerozhoduji o tom, zda veta obsahuje danou deklaraci. -/

namespace CzTax.Proofs
open Lean

def libraries := [`CzLaw, `CzFixes, `CzViews, `CzTax]

def selection? (env : Environment) (name : Name) : Option (Name × Name) := do
  let idx ← env.getModuleIdxFor? name
  let mod := env.header.moduleNames[idx.toNat]!
  let lib ← libraries.find? (·.isPrefixOf mod)
  if name.isInternal || env.isProjectionFn name || Meta.isInstanceCore env name then none
  else some (lib, mod)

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
