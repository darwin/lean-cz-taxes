import CzLaw.DanovyRad.Rounding.Model

namespace CzLaw.DanovyRad.Rounding

def quotes : List Quote := [
  ⟨.ruleFor 2020, [``roundUpFromHalere], "sb-2009-280_2019-04-24", "norma/cast_3/hlava_4/dil_3/par_146/odst_1",
    "(1) Daň se zaokrouhluje na celé koruny nahoru, a to jak v řádném daňovém tvrzení nebo dodatečném daňovém tvrzení, tak i při stanovení daně správcem daně."⟩,
  ⟨.effectiveFrom "2021-01-01" .rule, [``roundUpFromHalere], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_3/par_146/odst_1",
    "Daň se zaokrouhluje na celé koruny nahoru."⟩,
  ⟨.rule, [``roundUpFromHalere], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_3/par_146/odst_3",
    "Postupné zaokrouhlování ve dvou nebo více stupních je nepřípustné."⟩,
  ⟨.rule, [``roundAdvanceUp], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_3/par_146/odst_2",
    "Záloha na daň se zaokrouhluje na celé stokoruny nahoru."⟩,
  -- Do 30. 6. 2025 mel odstavec jen prvni vetu, zaokrouhleni zalohy na dan se nezmenilo.
  ⟨.rule, [``roundAdvanceUp], "sb-2009-280_2024-01-01", "norma/cast_3/hlava_4/dil_3/par_146/odst_2",
    "Záloha na daň se zaokrouhluje na celé stokoruny nahoru."⟩
]

end CzLaw.DanovyRad.Rounding
