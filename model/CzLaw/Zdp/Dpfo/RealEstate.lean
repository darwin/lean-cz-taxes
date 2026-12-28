import Std.Time.Date
import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Zdp.Dpfo.TaxBase

/-!
# CzLaw.Zdp.Dpfo.RealEstate — prodej nemovite veci (§ 4 odst. 1 pism. a) a b), § 10 odst. 5)

Datovany prodej nemovite veci v soukromem majetku. Modul posoudi osvobozeni bydlistem a dobou mezi nabytim
a prodejem a zdanitelne prodeje preda dilcimu zakladu § 10.
-/

namespace CzLaw.Zdp.Dpfo

open Std.Time DanovyRad.Deadlines

/-- § 4 odst. 1 pism. a) a b), § 10 odst. 5: prodej nemovite veci a prirazena nabyvaci cena a vydaje. -/
-- MODEL: [property.private] nemovita vec koupena do soukromeho majetku jednim poplatnikem. Obchodni majetek, dedictvi,
-- vymena pozemku, pravo stavby, vyporadani spoluvlastnictvi, smlouvu o budoucim prodeji a spolecne jmeni manzelu nepocitame.
-- MODEL: [property.day] dnem prodeje je den prevodu vlastnickeho prava a prijem plyne v tomtez roce.
structure PropertySale where
  acquired : PlainDate
  sold : PlainDate
  proceeds : Rat
  purchase : Rat
  expenses : Rat := 0
  /-- § 4 odst. 1 pism. a): den, od ktereho mel prodavajici v rodinnem dome nebo jednotce bydliste az do prodeje. -/
  residenceSince : Option PlainDate := none
  /-- § 4 odst. 1 pism. a) a b): potvrzene pouziti ziskanych prostredku na obstarani vlastni bytove potreby. -/
  housingNeed : Bool := false
  deriving Repr

/-- Cl. IV bod 2 zakona c. 386/2020 Sb.: nemovita vec nabyta pred 1. lednem 2021 se ridi dosavadnim znenim pism. b). -/
def PropertySale.legacy (s : PropertySale) : Bool := s.acquired.year.toInt < 2021

/-- § 4 odst. 1 pism. b) a § 605 odst. 2 obcanskeho zakoniku: posledni den pred splnenim doby mezi nabytim
a prodejem. Doba cini 10 let, u veci nabyte pred 1. lednem 2021 podle dosavadniho zneni 5 let. -/
def PropertySale.ownershipAnniversary (s : PropertySale) : PlainDate :=
  s.acquired.addYearsClip (if s.legacy then 5 else 10)

/-- § 4 odst. 1 pism. b): doba mezi nabytim a prodejem musi stanovenou dobu presahnout. -/
def PropertySale.longOwned (s : PropertySale) : Bool :=
  s.ownershipAnniversary.toEpochDay.val < s.sold.toEpochDay.val

/-- § 4 odst. 1 pism. a): bydliste nejmene 2 roky bezprostredne pred prodejem. -/
-- MODEL: [property.residence] bydliste trva bez preruseni od zadaneho dne do prodeje a jde o rodinny dum nebo jednotku
-- podle pism. a). Dobu pocitame podle § 605 odst. 2 obcanskeho zakoniku, den vyroci uz dobu nejmene 2 let splnuje.
def PropertySale.longResident (s : PropertySale) : Bool :=
  match s.residenceSince with
  | some since => (since.addYearsClip 2).toEpochDay.val ≤ s.sold.toEpochDay.val
  | none => false

/-- § 4 odst. 1 pism. a) a b): osvobozeni bydlistem, dobou mezi nabytim a prodejem nebo pouzitim prostredku
na vlastni bytovou potrebu. U veci nabyte pred 1. lednem 2021 pism. b) pouziti prostredku nezna. -/
-- MODEL: [property.housing] pouziti prostredku na vlastni bytovou potrebu vcetne lhut a oznameni spravci dane
-- (§ 4b odst. 2) potvrzuje vstup.
def PropertySale.exempt (s : PropertySale) : Bool :=
  s.longResident || (s.residenceSince.isSome && s.housingNeed) || s.longOwned || (!s.legacy && s.housingNeed)

/-- § 10 odst. 1 pism. b) bod 1 a odst. 5: zdanitelne prijmy z prodeje nemovitych veci a vydaje k nim. -/
-- MODEL: [property.kind] vsechny prodeje nemovitych veci v roce tvori jeden druh prijmu. Vydaje jednoho prodeje tak
-- snizi prijem z jineho, pod nulu ale dilci zaklad neklesne (§ 10 odst. 4).
def propertySales (sales : List PropertySale) : PropertyIncome :=
  let taxable := sales.filter (!·.exempt)
  { proceeds := (taxable.map (·.proceeds)).sum, cost := (taxable.map fun s => s.purchase + s.expenses).sum }

/-- Prvni den, kdy je prodej osvobozen bez pouziti prostredku na bytovou potrebu: den po splneni doby mezi
nabytim a prodejem, nebo drivejsi den splneni dvou let bydliste. -/
def PropertySale.firstExemptDay (s : PropertySale) : PlainDate :=
  let owned := s.ownershipAnniversary.addDays 1
  match s.residenceSince with
  | some since =>
    let resident := since.addYearsClip 2
    if resident.toEpochDay.val < owned.toEpochDay.val then resident else owned
  | none => owned

/-- § 4 odst. 1 pism. b): byt nabyty 1. 6. 2021 bez bydliste prodavajiciho je osvobozen od 2. 6. 2031.
Pri prodeji v roce 2026 za 6 000 000 Kc s nabyvaci cenou 4 000 000 Kc vstoupi do § 10 zaklad 2 000 000 Kc. -/
theorem ten_years_example :
    let s : PropertySale := ⟨dayOf 2021 6 1, dayOf 2026 9 1, 6000000, 4000000, 0, none, false⟩
    (ymd s.firstExemptDay, s.exempt, (propertySales [s]).gain) = ((2031, 6, 2), false, 2000000) ∧
    ({ s with sold := dayOf 2031 6 1 }.exempt, { s with sold := dayOf 2031 6 2 }.exempt) = (false, true) := by
  decide +kernel

/-- § 4 odst. 1 pism. a): s bydlistem trvajicim dva roky pred prodejem je prijem osvobozen. Kratsi bydliste
staci jen s pouzitim prostredku na vlastni bytovou potrebu. -/
theorem residence_example :
    let s : PropertySale := ⟨dayOf 2021 6 1, dayOf 2026 9 1, 6000000, 4000000, 0, some (dayOf 2024 9 1), false⟩
    (s.exempt, { s with residenceSince := some (dayOf 2024 9 2) }.exempt,
     { s with residenceSince := some (dayOf 2024 9 2), housingNeed := true }.exempt) = (true, false, true) := by
  decide +kernel

/-- Cl. IV bod 2 zakona c. 386/2020 Sb.: byt nabyty v roce 2020 se ridi dobou 5 let a pouziti prostredku
na bytovou potrebu mu bez bydliste osvobozeni neprinese. -/
theorem legacy_example :
    let s : PropertySale := ⟨dayOf 2020 12 31, dayOf 2025 12 31, 6000000, 4000000, 0, none, true⟩
    (ymd s.firstExemptDay, s.exempt, { s with sold := dayOf 2026 1 1 }.exempt,
     { s with acquired := dayOf 2021 1 1 }.exempt) = ((2026, 1, 1), false, true, true) := by
  decide +kernel

/-- § 10 odst. 1 pism. b) bod 1, odst. 4 a 5: vydaje obou zdanitelnych prodeju se odectou spolecne, osvobozeny prodej do
prijmu nepatri. Ztrata ze samotneho druheho prodeje zaklad nesnizi. -/
theorem property_sales_example :
    let sale (acquired : Int) (proceeds purchase expenses : Rat) : PropertySale :=
      ⟨dayOf acquired 6 1, dayOf 2026 9 1, proceeds, purchase, expenses, none, false⟩
    let year := propertySales [sale 2022 3000000 2000000 100000, sale 2023 1000000 1400000 100000, sale 2010 5000000 1000000 0]
    (year.proceeds, year.cost, year.gain) = (4000000, 3600000, 400000) ∧
    (propertySales [sale 2023 1000000 1400000 100000]).gain = 0 := by decide +kernel

attribute [law_rule] PropertySale PropertySale.legacy PropertySale.ownershipAnniversary PropertySale.longOwned
  PropertySale.longResident PropertySale.exempt propertySales

end CzLaw.Zdp.Dpfo
