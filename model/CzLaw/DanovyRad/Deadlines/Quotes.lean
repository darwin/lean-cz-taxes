import CzLaw.DanovyRad.Deadlines.Model

namespace CzLaw.DanovyRad.Deadlines

def quotes : List Quote := [
  ⟨.inYear 2020 .excluded, [``filingDeadline], "sb-2009-280_2019-04-24", "norma/cast_3/hlava_4/dil_1/par_136/odst_2",
    "(2) Jde-li o daňový subjekt, který má zákonem uloženou povinnost mít účetní závěrku ověřenou auditorem, nebo jehož daňové přiznání zpracovává a podává poradce, podává se daňové přiznání podle odstavce 1 nejpozději do 6 měsíců po uplynutí zdaňovacího období. To platí jen, je-li příslušná plná moc udělená tomuto poradci uplatněna u správce daně před uplynutím tříměsíční lhůty podle odstavce 1. Pokud v šestiměsíční lhůtě podle věty první tento poradce zemře nebo zanikne, zůstává tato lhůta zachována."⟩,
  ⟨.rule, [``holidays], "sb-2000-245_2026-05-13", "norma/par_1/frag_4503141",
    "Dny 1. leden – Den obnovy samostatného českého státu, 8. květen – Den vítězství, 5. červenec – Den slovanských věrozvěstů Cyrila a Metoděje, 6. červenec – Den upálení mistra Jana Husa, 28. září – Den české státnosti, 28. říjen – Den vzniku samostatného československého státu a 17. listopad – Den boje za svobodu a demokracii a Mezinárodní den studentstva se prohlašují za státní svátky České republiky"⟩,
  ⟨.rule, [``holidays], "sb-2000-245_2026-05-13", "norma/par_2/frag_4503137",
    "Ostatními svátky jsou 1. leden - Nový rok, Velký pátek, Velikonoční pondělí, 1. květen - Svátek práce, 24. prosinec - Štědrý den, 25. prosinec - 1. svátek vánoční a 26. prosinec - 2. svátek vánoční"⟩,
  ⟨.rule, [``isWorkingDay, ``lastDay, ``Deadline.of], "sb-2009-280_2026-01-01", "norma/cast_2/hlava_2/par_33/odst_4",
    "Připadne-li poslední den lhůty na sobotu, neděli nebo svátek, je posledním dnem lhůty nejblíže následující pracovní den"⟩,
  ⟨.rule, [``isWorkingDay, ``lastDay, ``Deadline.of], "sb-1992-589_2026-11-01", "norma/par_23/odst_3",
    "Připadne-li poslední den lhůty na sobotu, neděli nebo svátek, je posledním dnem lhůty nejblíže následující pracovní den."⟩,
  ⟨.rule, [``isWorkingDay, ``lastDay, ``Deadline.of], "sb-2012-89_2026-01-01", "norma/cast_1/hlava_5/dil_2/par_607/frag_7980771",
    "Připadne-li poslední den lhůty na sobotu, neděli nebo svátek, je posledním dnem lhůty pracovní den nejblíže následující."⟩,
  ⟨.rule, [``monthsAfter], "sb-2009-280_2026-01-01", "norma/cast_2/hlava_2/par_33/odst_1",
    "Lhůta stanovená podle týdnů, měsíců nebo let počíná běžet dnem, který následuje po dni, kdy došlo ke skutečnosti určující počátek běhu lhůty, a končí uplynutím toho dne, který se svým pojmenováním nebo číselným označením shoduje se dnem, kdy započal běh lhůty."⟩,
  ⟨.rule, [``filingDeadline], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_1/par_136/odst_1",
    "se podává nejpozději do 3 měsíců po uplynutí zdaňovacího období"⟩,
  ⟨.effectiveFrom "2021-01-01" .rule, [``filingDeadline], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_1/par_136/odst_2/pism_a",
    "4 měsíce po uplynutí zdaňovacího období, pokud daňové přiznání nebylo podáno nejpozději do 3 měsíců po uplynutí zdaňovacího období a následně bylo daňové přiznání podáno elektronicky"⟩,
  ⟨.effectiveFrom "2021-01-01" .rule, [``filingDeadline], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_1/par_136/odst_2/pism_b",
    "6 měsíců po uplynutí zdaňovacího období, pokud"⟩,
  ⟨.effectiveFrom "2021-01-01" .rule, [``filingDeadline], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_1/par_136/odst_2/pism_b/bod_2",
    "daňové přiznání nebylo podáno nejpozději do 3 měsíců po uplynutí zdaňovacího období a následně daňové přiznání podal poradce"⟩,
  ⟨.excluded, [``filingDeadline], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_1/par_136/odst_4",
    "Je-li zdaňovací období kratší než 1 rok, podává se daňové přiznání do 25 dnů po uplynutí zdaňovacího období."⟩,
  ⟨.rule, [``taxDueDay], "sb-2009-280_2026-01-01", "norma/cast_3/hlava_4/dil_1/par_135/odst_3",
    "Daň je splatná v poslední den lhůty stanovené pro podání řádného daňového tvrzení."⟩
]

end CzLaw.DanovyRad.Deadlines
