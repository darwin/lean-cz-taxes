import CzLaw.ZdravotniPojistne.Zamestnanec.Remittance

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
    "Pokud je vyměřovací základ nižší z důvodů překážek na straně organizace,16) je tento rozdíl povinen doplatit zaměstnavatel."⟩,
  ⟨.effectiveUntil "2020-12-31" .rule, [``remittances], "sb-1992-592_2020-06-01", "norma/oddil_1/cast_1/par_5/odst_1",
    "Současně odvádí i část pojistného, které je povinen hradit zaměstnanec, srážkou z jeho mzdy nebo platu"⟩,
  ⟨.effectiveFrom "2021-01-01" .rule, [``remittances], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_5/odst_1",
    "Zaměstnavatel odvádí část pojistného, které je povinen hradit za své zaměstnance. Současně odvádí i část pojistného, které je povinen hradit zaměstnanec, srážkou z jeho mzdy nebo platu"⟩,
  ⟨.rule, [``remittances], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_5/odst_3",
    "u níž je pojištěnec pojištěn"⟩,
  ⟨.rule, [``remittances], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_2/odst_2",
    "Výši pojistného je jeho plátce povinen si sám vypočítat. Pojistné se zaokrouhluje na celé koruny směrem nahoru."⟩,
  ⟨.rule, [``premiumDueDay], "sb-1992-592_2026-11-01", "norma/oddil_1/cast_1/par_5/odst_2",
    "je splatné od 1. do 20. dne následujícího kalendářního měsíce"⟩,
  ⟨.rule, [``premiumDueDay], "sb-2012-89_2026-01-01", "norma/cast_1/hlava_5/dil_2/par_607/frag_7980771",
    "Připadne-li poslední den lhůty na sobotu, neděli nebo svátek, je posledním dnem lhůty pracovní den nejblíže následující."⟩]

end CzLaw.ZdravotniPojistne.Zamestnanec
