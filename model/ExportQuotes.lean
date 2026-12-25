import CzLaw
import CzFixes
import CzViews
import CzForms

open Lean in
/-- Kontrola podle modulu zachyti i deklaraci mimo ocekavany jmenny prostor. -/
def checkLibraries : CoreM Unit := do
  let env ← getEnv
  for (name, info) in env.constants.toList do
    let some idx := env.getModuleIdxFor? name | continue
    let mod := env.header.moduleNames[idx.toNat]!
    unless [`CzFixes, `CzViews, `CzForms].any (·.isPrefixOf mod) do continue
    let refs := info.type.getUsedConstants ++ (info.value?.map (·.getUsedConstants)).getD #[]
    if CzLaw.lawRule.hasTag env name || refs.any (``CzLaw.Quote).isPrefixOf ||
        CzLaw.allQuotes.any (fun q => q.ids.contains name) then
      throwError "Deklarace {name} z {mod} nesmi nest law_rule ani citaci zakona"

run_cmd Lean.Elab.Command.liftCoreM checkLibraries

open Lean Elab Term in
/-- Vety law_rule, ktere jsou kvantifikovane pres rocni obdobi a potrebuji oporu v kazdem roce. -/
elab "annual_theorems%" : term => do
  let env ← getEnv
  let mut names := []
  for (name, info) in env.constants.toList do
    if !CzLaw.lawRule.hasTag env name then continue
    let Lean.ConstantInfo.thmInfo thm := info | continue
    let .forallE _ (.const ``CzLaw.Zdp.Dpfo.Params _) _ _ := thm.type | continue
    names := name.toString :: names
  return toExpr names.mergeSort

open Lean in
def main : IO Unit :=
  IO.println (Json.mkObj [
    ("annualTheorems", toJson (annual_theorems% : List String)),
    ("periods", toJson (CzLaw.Zdp.Dpfo.Params.all.map (·.year))),
    ("quotes", toJson CzLaw.allQuotes),
    ("values", Json.mkObj (CzLaw.lawValues.map fun (name, values) => (name, toJson values)))]).compress
