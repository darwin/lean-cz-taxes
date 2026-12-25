import CzForms.ZdravotniPojistne.PrehledOsvc.Theorems

/-- Radky se opisuji z tiskopisu. Kdyby definice sahla do `CzLaw`, veta o shode by jen porovnala model se sebou. -/
def CzForms.checkIndependent : Lean.CoreM Unit := do
  let env ← Lean.getEnv
  for lib in [`CzFixes, `CzViews, `CzTax] do
    if env.header.moduleNames.any lib.isPrefixOf then
      throwError "CzForms nesmi zaviset na {lib}"
  for (name, info) in env.constants.toList do
    let some idx := env.getModuleIdxFor? name | continue
    unless (`CzForms).isPrefixOf env.header.moduleNames[idx.toNat]! do continue
    if ← Lean.Meta.MetaM.run' (Lean.Meta.isProp info.type) then continue
    let refs := info.type.getUsedConstants ++ (info.value?.map (·.getUsedConstants)).getD #[]
    if let some law := refs.find? (`CzLaw).isPrefixOf then
      throwError "Radek formulare {name} prebira {law} z CzLaw. Opiste ho z tiskopisu."

run_cmd Lean.Elab.Command.liftCoreM CzForms.checkIndependent
