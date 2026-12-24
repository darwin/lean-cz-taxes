import CzLaw.SporeniNaStari.PovinnyPrispevek.Model
import CzLaw.Quote

namespace CzLaw.SporeniNaStari.PovinnyPrispevek

private def act := "sb-2025-324_2026-01-01"

def quotes : List Quote := [
  ⟨.effectiveFrom "2026-01-01" .rule, [``effective, ``Claim.covers], act, "novela/cast_4/par_12/frag_1230979517",
    "Tento zákon nabývá účinnosti dnem 1. ledna 2026."⟩,
  ⟨.effectiveFrom "2026-01-01" .input, [``Shift, ``Claim], act, "norma/cast_1/par_1/frag_1230979353",
    "povinnost zaměstnavatele platit povinný příspěvek na produkt spoření na stáří zaměstnance, který vykonává rizikovou práci"⟩,
  ⟨.effectiveFrom "2026-01-01" .input, [``Claim], act, "norma/cast_1/par_2/pism_c",
    "produktem spoření na stáří penzijní připojištění se státním příspěvkem podle zákona upravujícího penzijní připojištění se státním příspěvkem a doplňkové penzijní spoření podle zákona upravujícího doplňkové penzijní spoření"⟩,
  ⟨.effectiveFrom "2026-01-01" .input, [``Shift], act, "norma/cast_1/par_2/pism_e",
    "zařazena do třetí kategorie pro faktory pracovních podmínek vibrace, zátěž chladem, zátěž teplem nebo celková fyzická zátěž, jde-li o zátěž při dynamické fyzické práci vykonávané velkými svalovými skupinami"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``Shift.qualifies], act, "norma/cast_1/par_2/pism_f",
    "směnou rizikové práce směna, v níž zaměstnanec vykonával rizikovou práci alespoň po její převážnou část"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``contribution, ``due], act, "norma/cast_1/par_2/pism_g",
    "vyměřovacím základem vyměřovací základ zaměstnance podle zákona upravujícího pojistné na sociální zabezpečení"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``Claim.covers, ``due], act, "norma/cast_1/par_2/pism_h",
    "rozhodným obdobím kalendářní měsíc, v němž zaměstnanec vykonával rizikovou práci"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``contributionPct, ``contribution, ``due, ``obstacles], act, "norma/cast_1/par_3/odst_1",
    "Zaměstnavatel zaplatí povinný příspěvek na zaměstnancův produkt spoření na stáří ve výši 4 % z vyměřovacího základu za rozhodné období"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``requiredShifts, ``enoughShifts, ``obstacles], act, "norma/cast_1/par_3/odst_1",
    "jestliže zaměstnanec v rozhodném období odpracoval alespoň 3 směny rizikové práce"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``fullShift, ``Shift.eighths, ``credited], act, "norma/cast_1/par_3/odst_2",
    "Je-li směna rizikové práce kratší nebo delší než 8 hodin, započítá se do počtu směn rizikové práce podle odstavce 1 každá započatá hodina délky směny jako jedna osmina směny rizikové práce."⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``dueDay], act, "norma/cast_1/par_3/odst_3",
    "do konce prvního kalendářního měsíce následujícího po skončení rozhodného období"⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``contribution], act, "norma/cast_1/par_3/odst_4",
    "Výše povinného příspěvku za rozhodné období se zaokrouhlí na celé koruny směrem nahoru."⟩,
  ⟨.effectiveFrom "2026-01-01" .rule, [``Claim.covers, ``obstacles], act, "norma/cast_1/par_4/odst_1",
    "je první rozhodné období následující po dni, kdy zaměstnanec oznámí zaměstnavateli, že uplatňuje právo na povinný příspěvek"⟩,
  ⟨.effectiveFrom "2026-01-01" .input, [``Claim], act, "norma/cast_1/par_4/odst_2/pism_b",
    "číslo účtu penzijní společnosti, na který má zaměstnavatel zaplatit povinný příspěvek"⟩]

end CzLaw.SporeniNaStari.PovinnyPrispevek
