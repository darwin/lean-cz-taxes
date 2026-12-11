import CzLaw.SocialniPojistne.Zamestnanec.Model

namespace CzLaw.SocialniPojistne.Zamestnanec

def quotes : List Quote := [
  ⟨.rule, [``employerRate, ``month], "sb-1992-589_2026-11-01", "norma/par_7/odst_1/pism_a",
    "u zaměstnavatele 24,8 %"⟩,
  ⟨.rule, [``employeeRate, ``month], "sb-1992-589_2026-11-01", "norma/par_7/odst_1/pism_d",
    "u zaměstnance 7,1 %"⟩,
  ⟨.rule, [``month], "sb-1992-589_2026-11-01", "norma/par_7/odst_3",
    "Pojistné se zaokrouhluje na celé koruny směrem nahoru."⟩,
  ⟨.rule, [``month], "sb-1992-589_2026-11-01", "norma/par_15a/odst_1",
    "částka ve výši čtyřicetiosminásobku průměrné mzdy"⟩,
  ⟨.rule, [``month], "sb-1992-589_2026-11-01", "norma/par_5/odst_1",
    "které mu zaměstnavatel zúčtoval v souvislosti se zaměstnáním, které zakládá účast na nemocenském pojištění"⟩]

end CzLaw.SocialniPojistne.Zamestnanec
