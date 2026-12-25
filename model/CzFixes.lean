import CzFixes.Formulare

run_cmd do
  for lib in [`CzViews, `CzForms, `CzTax] do
    if (← Lean.getEnv).header.moduleNames.any lib.isPrefixOf then
      throwError "CzFixes nesmi zaviset na {lib}"
