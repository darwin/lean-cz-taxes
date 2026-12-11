import CzLaw.ZdravotniPojistne.Zamestnanec.Model

namespace CzLaw.ZdravotniPojistne.Zamestnanec

def quotes : List Quote := [
  ⟨.rule, [``shares, ``month], "sb-1997-48_2026-11-01", "norma/cast_2/par_9/odst_2",
    "z jedné třetiny zaměstnanec"⟩,
  ⟨.rule, [``month], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_1",
    "13,5 % z vyměřovacího základu"⟩,
  ⟨.rule, [``month], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_2",
    "na celé koruny směrem nahoru"⟩,
  ⟨.rule, [``month], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_1",
    "které mu zaměstnavatel zúčtoval v souvislosti se zaměstnáním"⟩]

end CzLaw.ZdravotniPojistne.Zamestnanec
