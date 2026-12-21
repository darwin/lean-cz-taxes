import CzLaw.SocialniPojistne.Zamestnanec.Model

namespace CzLaw.SocialniPojistne.Zamestnanec

def quotes : List Quote := [
  ⟨.ruleFor 2024, [``employerMonth], "sb-1992-589_2024-01-01", "norma/par_5a/odst_1/pism_a",
    "částka odpovídající úhrnu vyměřovacích základů jeho zaměstnanců uvedených v § 3 odst. 3"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``employerMonth], "sb-1992-589_2026-11-01", "norma/par_5a/odst_1/pism_a",
    "částka odpovídající úhrnu vyměřovacích základů jeho zaměstnanců uvedených v § 3 odst. 3"⟩,
  ⟨.ruleFor 2024, [``employerRate, ``month, ``employerMonth], "sb-1992-589_2024-01-01", "norma/par_7/odst_1/pism_a",
    "u zaměstnavatele 24,8 %"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``employerRate, ``month, ``employerMonth], "sb-1992-589_2026-11-01", "norma/par_7/odst_1/pism_a",
    "u zaměstnavatele 24,8 %"⟩,
  ⟨.ruleFor 2024, [``employeeRate, ``month], "sb-1992-589_2024-01-01", "norma/par_7/odst_1/pism_c",
    "u zaměstnance 7,1 %"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``employeeRate, ``month], "sb-1992-589_2026-11-01", "norma/par_7/odst_1/pism_d",
    "u zaměstnance 7,1 %"⟩,
  ⟨.rule, [``month, ``employerMonth], "sb-1992-589_2026-11-01", "norma/par_7/odst_3",
    "Pojistné se zaokrouhluje na celé koruny směrem nahoru."⟩,
  ⟨.rule, [``month], "sb-1992-589_2026-11-01", "norma/par_15a/odst_1",
    "částka ve výši čtyřicetiosminásobku průměrné mzdy"⟩,
  ⟨.rule, [``month], "sb-1992-589_2026-11-01", "norma/par_5/odst_1",
    "které mu zaměstnavatel zúčtoval v souvislosti se zaměstnáním, které zakládá účast na nemocenském pojištění"⟩,
  ⟨.rule, [``year], "sb-1992-589_2026-11-01", "norma/par_15a/odst_1",
    "Maximální vyměřovací základ zaměstnance je tvořen součtem vyměřovacích základů zaměstnance zjištěných v kalendářním roce, za který se maximální vyměřovací základ zjišťuje."⟩,
  ⟨.rule, [``year], "sb-1992-589_2026-11-01", "norma/par_15a/odst_2/pism_a",
    "neplatí zaměstnanec v tomto kalendářním roce pojistné z částky, která přesahuje tento maximální vyměřovací základ"⟩]

end CzLaw.SocialniPojistne.Zamestnanec
