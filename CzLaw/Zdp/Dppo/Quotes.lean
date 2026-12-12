import CzLaw.Zdp.Dppo.Model

namespace CzLaw.Zdp.Dppo

def quotes : List Quote := [
  ⟨.rule, [``corporateRate, ``corporateTax], "sb-1992-586_2026-08-01", "norma/cast_2/par_21/odst_1",
    "Sazba daně činí 21 %"⟩,
  ⟨.rule, [``corporateRounding, ``corporateBase, ``corporateTax], "sb-1992-586_2026-08-01", "norma/cast_2/par_21/odst_1",
    "zaokrouhleného na celé tisíce Kč dolů"⟩,
  ⟨.rule, [``corporateBase, ``corporateTax], "sb-1992-586_2026-08-01", "norma/cast_3/par_23/odst_2/pism_a",
    "z výsledku hospodaření (zisk nebo ztráta)"⟩,
  ⟨.rule, [``dividendRate, ``dividendWithholding], "sb-1992-586_2026-08-01", "norma/cast_3/par_36/odst_2",
    "činí 15 %"⟩,
  ⟨.rule, [``dividendBase, ``dividendWithholding], "sb-1992-586_2026-08-01", "norma/cast_3/par_36/odst_2/pism_b",
    "z podílu na zisku z účasti na společnosti s ručením omezeným"⟩,
  ⟨.rule, [``dividendBase], "sb-1992-586_2026-08-01", "norma/cast_3/par_36/odst_3",
    "Základ daně se nesnižuje o nezdanitelnou část základu daně (§ 15) a zaokrouhluje se na celé koruny dolů"⟩,
  ⟨.excluded, [``dividendBase], "sb-1992-586_2026-08-01", "norma/cast_3/par_36/odst_3",
    "je-li podíl v nich představován cenným papírem, u něhož se základ daně zaokrouhluje na celé haléře dolů"⟩,
  ⟨.rule, [``dividendWithholding], "sb-1992-586_2026-08-01", "norma/cast_3/par_36/odst_3",
    "Daň z příjmů vybíraná zvláštní sazbou se zaokrouhluje na celé koruny dolů."⟩,
  ⟨.rule, [``payroll], "sb-1992-586_2026-08-01", "norma/cast_3/par_24/odst_1",
    "Výdaje (náklady) vynaložené na dosažení, zajištění a udržení zdanitelných příjmů"⟩,
  ⟨.rule, [``payroll], "sb-1992-586_2026-08-01", "norma/cast_3/par_24/odst_2/pism_f",
    "pojistné na sociální zabezpečení a příspěvek na státní politiku zaměstnanosti a pojistné na veřejné zdravotní pojištění hrazené zaměstnavatelem"⟩]

end CzLaw.Zdp.Dppo
