import CzViews.Zdp.Dpfo.Theorems

namespace CzViews
open Zdp.Dpfo.Derivatives

def registry := choices.map Grouping.spec

run_cmd do
  let env ← Lean.getEnv
  for lib in [`CzFixes, `CzTax] do
    if env.header.moduleNames.any lib.isPrefixOf then
      throwError "CzViews nesmi zaviset na {lib}"
  if let .error e := validate registry (CzLaw.lawRule.hasTag env) then throwError e

end CzViews
