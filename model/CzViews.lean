import CzViews.Zdp.Dpfo.Theorems
import CzViews.Zdp.Dpfo.Contracts
import CzViews.Zdp.Dpfo.ForeignCredit
import CzViews.Zdp.Mzdy.BonusRemittance
import CzViews.SporeniNaStari.PovinnyPrispevek

namespace CzViews
open Zdp.Dpfo.Derivatives

def registry := choices.map Grouping.spec ++ Zdp.Dpfo.Contracts.policies.map (·.spec) ++
  Zdp.Dpfo.ForeignCredit.policies.map (·.spec)

run_cmd do
  let env ← Lean.getEnv
  for lib in [`CzFixes, `CzForms, `CzTax] do
    if env.header.moduleNames.any lib.isPrefixOf then
      throwError "CzViews nesmi zaviset na {lib}"
  if let .error e := validate registry (CzLaw.lawRule.hasTag env) then throwError e

end CzViews
