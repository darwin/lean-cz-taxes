import CzLaw.SocialniPojistne.Zamestnanec.Model

namespace CzLaw.SocialniPojistne.Zamestnanec

private def annualRates (year : Nat) : List Quote := [
  ⟨.ruleFor year, [``employeeRate, ``month], "sb-1992-589_2026-11-01", "norma/par_7/odst_1/pism_d",
    "u zaměstnance 7,1 %"⟩
]

def quotes : List Quote := [
  ⟨.ruleFor 2020, [``employeeRate, ``month], "sb-1992-589_2020-06-01", "norma/par_7/odst_1/pism_b",
    "b) u zaměstnance 6,5 % z vyměřovacího základu,"⟩,
  ⟨.ruleFor 2021, [``employeeRate, ``month], "sb-1992-589_2021-01-01", "norma/par_7/odst_1/pism_b",
    "b) u zaměstnance 6,5 % z vyměřovacího základu,"⟩,
  ⟨.ruleFor 2022, [``employeeRate, ``month], "sb-1992-589_2022-01-01", "norma/par_7/odst_1/pism_b",
    "b) u zaměstnance 6,5 % z vyměřovacího základu,"⟩,
  ⟨.effectiveUntil "2022-12-31" .rule, [``employerMonth], "sb-1992-589_2022-01-01", "norma/par_5a/frag_2462551",
    "částka odpovídající úhrnu vyměřovacích základů jeho zaměstnanců uvedených v § 3 odst. 3"⟩,
  ⟨.effectiveUntil "2022-12-31" .rule, [``employerRate, ``month, ``employerMonth], "sb-1992-589_2022-01-01", "norma/par_7/odst_1/pism_a",
    "u zaměstnavatele 24,8 %"⟩,
  ⟨.ruleFor 2023, [``employeeRate, ``month], "sb-1992-589_2023-02-01", "norma/par_7/odst_1/pism_c",
    "u zaměstnance 6,5 %"⟩,
  ⟨.effectiveUntil "2023-12-31" .rule, [``month], "sb-1992-589_2023-02-01", "norma/par_5/odst_1",
    "které mu zaměstnavatel zúčtoval v souvislosti se zaměstnáním, které zakládá účast na nemocenském pojištění"⟩,
  ⟨.effectiveBetween "2023-01-01" "2024-12-31" .rule, [``employerMonth], "sb-1992-589_2024-01-01", "norma/par_5a/odst_1/pism_a",
    "částka odpovídající úhrnu vyměřovacích základů jeho zaměstnanců uvedených v § 3 odst. 3"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``employerMonth], "sb-1992-589_2026-11-01", "norma/par_5a/odst_1/pism_a",
    "částka odpovídající úhrnu vyměřovacích základů jeho zaměstnanců uvedených v § 3 odst. 3"⟩,
  ⟨.effectiveBetween "2023-01-01" "2024-12-31" .rule, [``employerRate, ``month, ``employerMonth], "sb-1992-589_2024-01-01", "norma/par_7/odst_1/pism_a",
    "u zaměstnavatele 24,8 %"⟩,
  ⟨.effectiveFrom "2025-01-01" .rule, [``employerRate, ``month, ``employerMonth], "sb-1992-589_2026-11-01", "norma/par_7/odst_1/pism_a",
    "u zaměstnavatele 24,8 %"⟩,
  ⟨.ruleFor 2024, [``employeeRate, ``month], "sb-1992-589_2024-01-01", "norma/par_7/odst_1/pism_c",
    "u zaměstnance 7,1 %"⟩
] ++ [2025, 2026, 2027].flatMap annualRates ++ [
  ⟨.rule, [``month, ``employerMonth], "sb-1992-589_2026-11-01", "norma/par_7/odst_3",
    "Pojistné se zaokrouhluje na celé koruny směrem nahoru."⟩,
  ⟨.rule, [``month], "sb-1992-589_2026-11-01", "norma/par_15a/odst_1",
    "částka ve výši čtyřicetiosminásobku průměrné mzdy"⟩,
  ⟨.effectiveFrom "2024-01-01" .rule, [``month], "sb-1992-589_2026-11-01", "norma/par_5/odst_1",
    "které mu zaměstnavatel zúčtoval v souvislosti se zaměstnáním, které zakládá účast na nemocenském pojištění"⟩,
  ⟨.rule, [``year], "sb-1992-589_2026-11-01", "norma/par_15a/odst_1",
    "Maximální vyměřovací základ zaměstnance je tvořen součtem vyměřovacích základů zaměstnance zjištěných v kalendářním roce, za který se maximální vyměřovací základ zjišťuje."⟩,
  ⟨.rule, [``year], "sb-1992-589_2026-11-01", "norma/par_15a/odst_2/pism_a",
    "neplatí zaměstnanec v tomto kalendářním roce pojistné z částky, která přesahuje tento maximální vyměřovací základ"⟩]

end CzLaw.SocialniPojistne.Zamestnanec
