import CzLaw.ZdravotniPojistne.Zamestnanec.Model

namespace CzLaw.ZdravotniPojistne.Zamestnanec

def quotes : List Quote := [
  ⟨.rule, [``shares, ``month], "sb-1997-48_2026-11-01", "norma/cast_2/par_9/odst_2",
    "z jedné třetiny zaměstnanec"⟩,
  ⟨.rule, [``month], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_1",
    "13,5 % z vyměřovacího základu"⟩,
  ⟨.rule, [``month, ``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_2",
    "na celé koruny směrem nahoru"⟩,
  ⟨.rule, [``month], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_1",
    "které mu zaměstnavatel zúčtoval v souvislosti se zaměstnáním"⟩,
  ⟨.rule, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_4",
    "nejméně však z minimálního vyměřovacího základu, není-li dále stanoveno jinak"⟩,
  ⟨.rule, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_6",
    "Minimálním vyměřovacím základem je minimální mzda."⟩,
  ⟨.input, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_8",
    "Minimální vyměřovací základ neplatí pro osobu"⟩,
  ⟨.excluded, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_9",
    "snižuje na poměrnou část odpovídající počtu kalendářních dnů"⟩,
  ⟨.rule, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_10",
    "je zaměstnanec povinen doplatit zdravotní pojišťovně prostřednictvím svého zaměstnavatele pojistné ve výši 13,5 % z rozdílu těchto základů"⟩,
  ⟨.excluded, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_10",
    "Má-li zaměstnanec více zaměstnavatelů"⟩,
  ⟨.rule, [``withMinimum], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_3/odst_10",
    "Pokud je vyměřovací základ nižší z důvodů překážek na straně organizace,16) je tento rozdíl povinen doplatit zaměstnavatel."⟩]

end CzLaw.ZdravotniPojistne.Zamestnanec
