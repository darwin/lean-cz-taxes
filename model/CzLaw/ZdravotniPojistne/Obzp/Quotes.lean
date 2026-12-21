import CzLaw.ZdravotniPojistne.Obzp.Model

namespace CzLaw.ZdravotniPojistne.Obzp

def quotes : List Quote := [
  ⟨.ruleFor 2021, [``liable], "sb-1997-48_2021-01-01", "norma/cast_2/par_5/pism_c",
    "není za něj plátcem pojistného stát, pokud uvedené skutečnosti trvají po celý kalendářní měsíc"⟩,
  ⟨.rule, [``monthlyPremium], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_2",
    "Pojistné se zaokrouhluje na celé koruny směrem nahoru"⟩,
  ⟨.rule, [``monthlyPremium], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_1",
    "13,5 % z vyměřovacího základu"⟩,
  ⟨.rule, [``monthlyPremium], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3b/frag_2468445",
    "je minimální mzda"⟩,
  ⟨.rule, [``liable], "sb-1997-48_2026-11-01", "norma/cast_2/par_5/pism_c",
    "není za něj plátcem pojistného stát, pokud uvedené skutečnosti trvají po celý kalendářní měsíc"⟩,
]

end CzLaw.ZdravotniPojistne.Obzp
