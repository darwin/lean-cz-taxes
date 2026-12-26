import CzLaw.Dph.Kraceni.Model

/-!
# CzLaw.Dph.Majetek — odpocet z majetku a pri registraci

Odpocet z dlouhodobeho majetku se sleduje pet nebo deset let. Kdyz se v nekterem dalsim roce zmeni pouziti, platce za tento
rok upravi petinu nebo desetinu dane. Pri prodeji a nedolozene ztrate upravi vsechny zbyvajici roky najednou.

Kdo se stane platcem, odecte dan i z drivejsich nakupu, ktere ma k tomu dni v obchodnim majetku. U zasob a drobnych veci
celou, u dlouhodobeho majetku jen za roky, ktere zbyvaji do konce lhuty pro upravu odpoctu. Pri zruseni registrace se podle
stejne lhuty odpocet vraci.
-/

namespace CzLaw.Dph.Majetek

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- § 79 odst. 1 pism. a) a odst. 2 pism. b): kolik mesicu pred vznikem platcovstvi se nakup uskutecnil nebo majetek
zacal slouzit. -/
def recentMonths : Int := 12

/-- § 79 odst. 2 pism. a): kolik mesicu zpet se hledaji casti nedokonceneho dlouhodobeho majetku. -/
def constructionMonths : Int := 60

/-- § 78 odst. 3: lhuta pro upravu odpoctu v letech. -/
def movableYears : Int := 5

/-- § 78 odst. 3: lhuta u staveb, jednotek, jejich technickeho zhodnoceni a pozemku. -/
def immovableYears : Int := 10

def span (immovable : Bool) : Int := if immovable then immovableYears else movableYears

/-- § 78d odst. 2: roky do konce lhuty vcetne roku `year`. Pred porizenim zbyva cela lhuta. -/
def remaining (immovable : Bool) (acquired year : Int) : Int :=
  min (span immovable) (pos (acquired + span immovable - year))

/-- § 79 odst. 1 pism. a): den lezi v danem poctu mesicu prede dnem `start`. -/
def within (months : Int) (start d : PlainDate) : Bool :=
  day (start.addMonthsClip (.ofInt (-months))) ≤ day d && day d < day start

/-- § 79 odst. 1 a 2: nakup pred registraci, ze ktereho novy platce dan odecte. `used` je den, kdy byl dlouhodoby majetek
uveden do stavu zpusobileho k uzivani. Od roku 2025 muze nastat i po registraci.
-- MODEL: [vat.registration-stock] ze vstupu prebirame, ze nakup nebo jeho cast je ke dni registrace v obchodnim majetku.
-- Vyvoz podle odst. 3, narok na vraceni dane podle odst. 4 a 8 ani premenu podle odst. 5 neposuzujeme. -/
def eligible (start supply : PlainDate) (used : Option PlainDate) : Bool :=
  within recentMonths start supply || (within constructionMonths start supply && used.any fun u =>
    day supply ≤ day u && (within recentMonths start u || (2025 ≤ start.year.toInt && day start ≤ day u)))

/-- § 79 odst. 6, do konce roku 2024 odst. 5: dan k odpoctu pri registraci. U dlouhodobeho majetku je `asset` druh lhuty a rok
porizeni.
-- MODEL: [vat.acquired-year] rok porizeni majetku, ktery vznikal postupne, bereme podle uvedeni do uzivani. -/
def opening (tax : Rat) (asset : Option (Bool × Int)) (year : Int) : Rat :=
  match asset with
  | none => tax
  | some (immovable, acquired) => tax * remaining immovable acquired year / span immovable

/-- § 72 odst. 3 a 4: nejvyssi dan na vstupu u vybraneho osobniho automobilu vcetne jeho technickeho zhodnoceni. -/
def carLimit : Int := 420000

/-- Prechodna ustanoveni k § 72 odst. 3 a 4: limit plati pro nakup od roku 2024, kdyz auto nebo jeho technicke zhodnoceni
zacalo slouzit nejpozdeji v roce 2026. -/
def carLimited (supply ready : PlainDate) : Bool := 2024 ≤ supply.year.toInt && ready.year.toInt ≤ 2026

/-- § 72 odst. 3 a 4: dan na vstupu u vybraneho osobniho automobilu, ktery je dlouhodobym majetkem. `ready` je den, kdy
zacal slouzit, a `earlier` dan z jeho porizeni a z predchozich technickych zhodnoceni. Stejna dan plati pro pozdejsi zmeny odpoctu.
-- MODEL: [vat.car-kind] zda jde o vybrany osobni automobil s limitem, prebirame ze vstupu. Limit nema auto porizene nebo
-- zalohovane pred rokem 2024 ani sportovni vozidlo, ktere zacalo slouzit od roku 2025. -/
def carTax (supply ready : PlainDate) (tax earlier : Rat) : Rat :=
  if !carLimited supply ready then tax
  else if carLimit ≤ earlier then 0 else min tax (carLimit - earlier)

/-- Auto za 4 500 000 Kc ma odpocet 420 000 Kc. Z technickeho zhodnoceni se odecte jen to, co do limitu zbyva, tedy nic,
vsechno nebo cast. Auto koupene v prosinci 2026, ktere zacne slouzit v lednu 2027, limit nema. -/
theorem car_examples :
    [carTax (dayOf 2023 12 31) (dayOf 2023 12 31) 945000 0, carTax (dayOf 2024 1 1) (dayOf 2024 1 1) 945000 0,
        carTax (dayOf 2026 12 1) (dayOf 2026 12 31) 945000 0, carTax (dayOf 2026 12 1) (dayOf 2027 1 1) 945000 0] =
        [945000, 420000, 420000, 945000] ∧
      [(84000, 420000), (105000, 294000), (147000, 315000)].map (fun (tax, earlier) =>
        carTax (dayOf 2025 5 1) (dayOf 2025 5 1) tax earlier) = [0, 105000, 105000] := by
  decide +kernel

/-- § 78a odst. 3: rozdil ukazatelu v procentnich bodech, do ktereho vcetne se odpocet neupravuje. -/
def tolerance : Int := 10

/-- § 78a odst. 2: ukazatel naroku na odpocet v procentech. Bez naroku je nulovy, pri soubehu pomerneho a kraceneho
odpoctu je soucinem obou koeficientu. -/
def indicator (deductible : Bool) (share coefficient : Rat) : Rat :=
  if deductible then share * coefficient / 100 else 0

/-- § 78a odst. 1 a 3: uprava odpoctu za jeden kalendarni rok. Zaporna castka je povinnosti platce, kladna jeho pravem.
-- MODEL: [vat.asset-increase] kladnou upravu uplatnime vzdy, kdyz vstup zmenu pouziti uvadi. -/
def adjustment (tax : Rat) (immovable : Bool) (original current : Rat) : Rat :=
  if current - original ≤ tolerance && original - current ≤ tolerance then 0
  else tax * (current - original) / 100 / span immovable

/-- § 78a odst. 5: uprava za rok, ve kterem se pouziti menilo. `parts` jsou pocty mesicu a ukazatel, ktery v nich platil.
-- MODEL: [vat.asset-months] cast roku pocitame v celych mesicich a mesic zmeny pocita uz k novemu pouziti. -/
def annual (tax : Rat) (immovable : Bool) (original : Rat) (parts : List (Int × Rat)) : Rat :=
  (parts.map fun (months, current) => adjustment tax immovable original current * months / 12).sum

/-- § 78 odst. 1 az 3: rok, za ktery se uprava provadi. Rok porizeni ani rok puvodniho odpoctu mezi ne nepatri. -/
def adjustable (immovable : Bool) (acquired claimed year : Int) : Bool :=
  acquired < year && claimed < year && 0 < remaining immovable acquired year

/-- § 78d odst. 2 a § 78e odst. 2: jednorazova uprava pri prodeji nebo nedolozene ztrate za vsechny zbyvajici roky. -/
def single (tax : Rat) (immovable : Bool) (original current : Rat) (acquired year : Int) : Rat :=
  adjustment tax immovable original current * remaining immovable acquired year

/-- § 77 odst. 1 a 3: nespotrebovane zbozi se vyrovnava do konce lhuty pro uplatneni odpoctu, stavby a jednotky i po ni. -/
def levelled (limit used : PlainDate) (building : Bool) : Bool := building || day used ≤ day limit

/-- § 77 odst. 4: vyrovnani je rozdil naroku pri pouziti a puvodniho odpoctu z teze casti nakupu.
-- MODEL: [vat.levelling-share] cast nakupu urcuje jeji zaklad. Zda ji platce urci podle dokladu, metodou FIFO, nebo prumerem,
-- rozhoduje vstup. -/
def levelling (original current : Rat) : Rat := current - original

/-- § 79a odst. 3: nizsi odpocet se u drobneho majetku pri zruseni registrace nevraci. -/
def smallClaim : Int := 2100

/-- § 79a odst. 3: cele mesice z dvanacti, za ktere majetek jeste nebyl obchodnim majetkem. Obdobi konci mesicem zruseni
registrace. Mesic porizeni ani mesic zruseni se nepocitaji. -/
def idleMonths (acquired ended : PlainDate) : Int :=
  let apart := (ended.year.toInt * 12 + ended.month.val) - (acquired.year.toInt * 12 + acquired.month.val)
  if 0 ≤ apart && apart < recentMonths then recentMonths - 1 - apart else 0

/-- § 79a odst. 2 a 3: druhy majetku, ktere platci ke dni zruseni registrace zbyly. -/
inductive Holding where
  /-- Zasoby, nedokonceny majetek a uplaty za plneni, ktera se jeste neuskutecnila. -/
  | stock
  /-- Dlouhodoby majetek s druhem lhuty a rokem porizeni. -/
  | capital (immovable : Bool) (acquired : Int)
  /-- Ostatni majetek, ktery uz slouzi. -/
  | small (acquired : PlainDate)

/-- § 79a odst. 1 az 3: o kolik platce pri zruseni registrace snizi uplatneny odpocet.
-- MODEL: [vat.closing-tolerance] u dlouhodobeho majetku vracime zbyvajici roky i z odpoctu do deseti procent dane.
-- Povinnost snizit odpocet plyne z odstavce 1 a § 78d odst. 2 se pouzije jen primerene. -/
def closing (claimed : Rat) (ended : PlainDate) : Holding → Rat
  | .stock => claimed
  | .capital immovable acquired => claimed * remaining immovable acquired ended.year.toInt / span immovable
  | .small acquired => if claimed < smallClaim then 0 else claimed * idleMonths acquired ended / recentMonths

/-- § 79e odst. 1 pism. d): po teto dobe od konce obdobi, ve kterem se plneni uskutecnilo, dluznik odpocet uz nesnizuje. -/
def debtYears : Int := 3

/-- Den, od ktereho zakon snizeni odpoctu kvuli dluhu pri zruseni registrace zna. § 79e doplnil zakon c. 355/2021 Sb. -/
def debtsSince : PlainDate := dayOf 2021 10 1

/-- § 79e odst. 1 pism. d): dluh je dost cerstvy, aby kvuli nemu dluznik odpocet snizil.
-- MODEL: [vat.closing-debt-2021] povinnost vznika az zrusenim registrace. Cl. II bod 1 zakona c. 355/2021 Sb. ji proto nevylucuje
-- ani u nakupu z doby pred 1. cervencem 2021 (doc/otazky.md, otazka 46). -/
def owed (supplied : Period) (ended : PlainDate) : Bool :=
  decide (day debtsSince ≤ day ended) && day ended < day ((supplied.finish.addDays 1).addMonthsClip (.ofInt (12 * debtYears)))

/-- § 79e odst. 2: snizeni odpoctu kvuli splatnemu dluhu `debt` vcetne dane. `left` je odpocet, ktery zbyl po snizeni podle § 79a.
-- MODEL: [vat.closing-debt] splatnost, vysi dluhu a to, ze odpocet uz nesnizila oprava podle § 74b, prebirame ze vstupu. -/
def unpaid (debt : Rat) (rate : Int) (left : Rat) : Rat := min (debt * rate / (100 + rate)) left

/-- § 78da odst. 4: hodnota vyznamne opravy nemovite veci bez dane musi byt vyssi. -/
def majorRepair : Int := 200000

theorem remaining_range (immovable : Bool) (acquired year : Int) :
    0 ≤ remaining immovable acquired year ∧ remaining immovable acquired year ≤ span immovable := by
  cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] <;> simp <;> omega

/-- Majetek porizeny v roce registrace se odecte cely stejne jako zasoby. -/
theorem same_year (tax : Rat) (immovable : Bool) (year : Int) : opening tax (some (immovable, year)) year = tax := by
  have : remaining immovable year year = span immovable := by
    cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] <;> simp <;> omega
  simp only [opening, this]
  cases immovable <;> simp only [span, movableYears, immovableYears] <;> simp <;> grind

/-- Po uplynuti lhuty uz neni co odecist. -/
theorem expired (tax : Rat) (immovable : Bool) (acquired year : Int) (h : acquired + span immovable ≤ year) :
    opening tax (some (immovable, acquired)) year = 0 := by
  have : remaining immovable acquired year = 0 := by
    cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] at h ⊢ <;> simp at h ⊢ <;> omega
  simp only [opening, this]; grind

/-- Soustruh s dani 21 000 Kc z minuleho roku ma pri registraci odpocet 16 800 Kc, budova z tehoz roku 18 900 Kc. -/
theorem opening_examples :
    [opening 21000 none 2026, opening 21000 (some (false, 2025)) 2026, opening 21000 (some (true, 2025)) 2026] =
      [21000, 16800, 18900] := by decide +kernel

/-- Registrace 1. kvetna 2026: patri do ni nakupy od 1. kvetna 2025 do 30. dubna 2026. Stroj koupeny drive jen tehdy, kdyz
zacal slouzit behem poslednich dvanacti mesicu nebo az po registraci. -/
theorem eligible_examples :
    let start := dayOf 2026 5 1
    [dayOf 2025 4 30, dayOf 2025 5 1, dayOf 2026 4 30, start].map (eligible start · none) = [false, true, true, false] ∧
      [none, some (dayOf 2024 6 1), some (dayOf 2025 6 1), some (dayOf 2026 9 1)].map (eligible start (dayOf 2024 3 1)) =
        [false, false, true, true] ∧
      eligible (dayOf 2024 5 1) (dayOf 2022 3 1) (some (dayOf 2024 9 1)) = false ∧
      eligible start (dayOf 2021 4 30) (some (dayOf 2026 1 1)) = false := by decide +kernel

/-- Kdo majetek pouziva stejne jako na zacatku, nic neupravuje. Plati to i pro jeho zdaneny prodej pri plnem odpoctu. -/
theorem unchanged (tax : Rat) (immovable : Bool) (original : Rat) (acquired year : Int) (parts : List (Int × Rat))
    (h : ∀ p ∈ parts, p.2 = original) :
    annual tax immovable original parts = 0 ∧ single tax immovable original original acquired year = 0 := by
  have same : adjustment tax immovable original original = 0 := by
    have : original - original = 0 := by grind
    simp only [adjustment, this, tolerance]
    rw [ite_eq_left_iff.2]; intro h; exact absurd (by decide +kernel) h
  constructor
  · unfold annual
    have : parts.map (fun (months, current) => adjustment tax immovable original current * months / 12) =
        parts.map fun _ => 0 := by
      apply List.map_congr_left
      intro p hp
      show adjustment tax immovable original p.2 * p.1 / 12 = 0
      rw [h p hp, same]; grind
    rw [this]
    clear this h
    induction parts with
    | nil => rfl
    | cons _ _ ih => simp only [List.map_cons, List.sum_cons, ih]; grind
  · simp only [single, same]; grind

theorem idle_range (acquired ended : PlainDate) : 0 ≤ idleMonths acquired ended ∧ idleMonths acquired ended < recentMonths := by
  unfold idleMonths recentMonths
  dsimp only
  split
  · rename_i h
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h
    omega
  · decide

/-- Pristavba, drobny majetek a stroj pri zruseni registrace v ruznych letech. Drobna vec starsi nez dvanact mesicu ani majetek
po uplynuti lhuty odpocet nevraci. -/
theorem closing_examples :
    [closing 315000 (dayOf 2019 5 24) (.capital true 2014), closing 5880 (dayOf 2019 5 24) (.small (dayOf 2018 9 1)),
      closing 4200 (dayOf 2022 12 20) (.small (dayOf 2022 9 20)), closing 94500 (dayOf 2027 6 1) (.capital false 2025),
      closing 21000 (dayOf 2019 5 24) .stock, closing 2940 (dayOf 2019 5 24) (.small (dayOf 2016 5 1)),
      closing 2099 (dayOf 2022 12 20) (.small (dayOf 2022 9 20)), closing 94500 (dayOf 2030 6 1) (.capital false 2025)] =
      [157500, 1470, 2800, 56700, 21000, 0, 0, 0] := by decide +kernel

/-- Neuhrazena faktura vrati nejvys odpocet, ktery platci jeste zbyl. Dluh starsi tri let uz odpocet nemeni. Do zari 2021 zakon
snizeni neznal, od rijna 2021 plati i pro starsi nakupy. -/
theorem debt_examples :
    [unpaid 7260 21 1260, unpaid 7260 21 1000, unpaid 3630 21 1260] = [1260, 1000, 630] ∧
      [owed ⟨dayOf 2026 10 1, dayOf 2026 10 31⟩ (dayOf 2027 7 15), owed ⟨dayOf 2024 5 1, dayOf 2024 5 31⟩ (dayOf 2027 7 15)] =
        [true, false] ∧
      [dayOf 2021 9 30, dayOf 2021 10 1].map (owed ⟨dayOf 2020 10 1, dayOf 2020 10 31⟩) = [false, true] := by decide +kernel

/-- Pet ztracenych notebooku s dani 2 520 Kc vrati cely odpocet. Zbozi se po lhute nevyrovnava, stavba na prodej ano. -/
theorem levelling_examples :
    levelling (5 * 2520) 0 = -12600 ∧
      [false, true].map (levelled (dayOf 2028 12 31) (dayOf 2029 1 1)) = [false, true] := by decide +kernel

/-- Po uplynuti lhuty uz prodej ani ztrata odpocet nemeni. -/
theorem single_expired (tax : Rat) (immovable : Bool) (original current : Rat) (acquired year : Int)
    (h : acquired + span immovable ≤ year) : single tax immovable original current acquired year = 0 := by
  have : remaining immovable acquired year = 0 := by
    cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] at h ⊢ <;> simp at h ⊢ <;> omega
  simp only [single, this]; grind

/-- Celorocni zmena je dvanact dvanactin a prodej v poslednim sledovanem roce upravi totez co jeden cely rok. -/
theorem last_year (tax : Rat) (immovable : Bool) (original current : Rat) (acquired : Int) :
    annual tax immovable original [(12, current)] = adjustment tax immovable original current ∧
      single tax immovable original current acquired (acquired + span immovable - 1) =
        adjustment tax immovable original current := by
  have : remaining immovable acquired (acquired + span immovable - 1) = 1 := by
    cases immovable <;> simp only [remaining, span, pos, movableYears, immovableYears] <;> simp <;> omega
  constructor
  · simp only [annual, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil]; grind
  · simp only [single, this]; grind

/-- Notebook s dani 10 000 Kc: polovicni soukrome uziti vrati za rok 1 000 Kc, petinove 400 Kc, desetinove nic. Dum s dani
2 100 000 Kc a 12 % bez naroku od dubna vrati 18 900 Kc. -/
theorem annual_examples :
    ([50, 80, 90, 100].map fun x => annual 10000 false 100 [(12, x)]) = [-1000, -400, 0, 0] ∧
      annual 2100000 true 100 [(3, 100), (9, 88)] = -18900 := by decide +kernel

/-- Snezna freza z roku 2016 ztracena v roce 2018: tri petiny z 42 000 Kc. Auto s odpoctem ze 70 % prodane s dani ve tretim
roce: tri petiny ze zbylych 30 %. -/
theorem single_examples :
    single 42000 false 100 0 2016 2018 = -25200 ∧ single 168000 false 70 100 2019 2021 = 30240 ∧
      [2020, 2021].map (single 42000 false 100 0 2016) = [-8400, 0] := by decide +kernel

/-- § 78 odst. 1 a 3: uprava za roky po porizeni i po puvodnim odpoctu, u movite veci porizene v roce 2022 naposledy za rok
2026. -/
theorem adjustable_examples :
    [2022, 2023, 2026, 2027].map (adjustable false 2022 2022) = [false, true, true, false] ∧
      [adjustable false 2022 2024 2023, adjustable false 2022 2024 2024, adjustable false 2023 2022 2023,
        adjustable true 2022 2022 2031] = [false, false, false, true] := by decide

/-- § 78a odst. 2 a 3: bez naroku je ukazatel nula, pri soubehu soucin koeficientu. Rozdil do deseti bodu vcetne odpocet nemeni
ani smerem nahoru. -/
theorem indicator_examples :
    [indicator true 80 50, indicator true 100 100, indicator false 80 50] = [40, 100, 0] ∧
      [90, 91].map (adjustment 10000 false 80) = [0, 220] := by decide +kernel

/-- § 72 odst. 4: kdyz auto limit vycerpalo uz drivejsi dani nad 420 000 Kc, z technickeho zhodnoceni se neodecte nic. -/
theorem car_exhausted : carTax (dayOf 2025 5 1) (dayOf 2025 5 1) 84000 500000 = 0 := by decide +kernel

/-- § 79 odst. 2 pism. b): cast stavby koupena tri roky pred registraci. Stavba muze zacit slouzit v poslednich dvanacti mesicich
pred registraci, od roku 2025 i v den registrace a pozdeji. -/
theorem construction_examples :
    let used (start : PlainDate) (u : PlainDate) := eligible start (dayOf 2022 3 5) (some u)
    [dayOf 2024 2 28, dayOf 2024 3 1, dayOf 2025 3 1, dayOf 2025 9 1].map (used (dayOf 2025 3 1)) = [false, true, true, true] ∧
      [dayOf 2024 2 28, dayOf 2024 3 1].map (used (dayOf 2024 3 1)) = [true, false] := by decide +kernel

/-- § 79a odst. 3: majetek porizeny v mesici zruseni registrace vraci jedenact dvanactin. Hranice 2 100 Kc uz odpocet vraci. -/
theorem closing_small :
    [idleMonths (dayOf 2022 12 5) (dayOf 2022 12 20), idleMonths (dayOf 2022 1 5) (dayOf 2022 12 20),
        idleMonths (dayOf 2021 12 5) (dayOf 2022 12 20)] = [11, 0, 0] ∧
      closing 2100 (dayOf 2022 12 20) (.small (dayOf 2022 9 20)) = 1400 := by decide +kernel

/-- § 79e odst. 1 pism. d): od konce rijna 2026 uplynou tri roky koncem rijna 2029. -/
theorem owed_until :
    [dayOf 2029 10 31, dayOf 2029 11 1].map (owed (containing (dayOf 2026 10 5) false)) = [true, false] := by decide +kernel

/-- § 77 odst. 1: v posledni den lhuty se zbozi jeste vyrovnava. -/
theorem levelled_last_day : levelled (dayOf 2028 12 31) (dayOf 2028 12 31) false = true := by decide +kernel

attribute [law_rule] recentMonths constructionMonths movableYears immovableYears span remaining within eligible opening carLimit carLimited carTax tolerance
  indicator adjustment annual adjustable single majorRepair levelled levelling
  smallClaim idleMonths closing debtYears owed unpaid

end CzLaw.Dph.Majetek
