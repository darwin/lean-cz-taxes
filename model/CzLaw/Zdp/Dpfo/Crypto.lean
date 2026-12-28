import Std.Time.Date
import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Zdp.Dpfo.TaxBase

namespace CzLaw.Zdp.Dpfo

open Std.Time DanovyRad.Deadlines

/-- § 4 odst. 3: rocni strop kvalifikovanych prevodu. V roce 2025 zahrnuje i prevody CP a podilu. -/
def cryptoHoldingCap : Int := 40000000

/-- § 4 odst. 1 pism. zk): prevod, jehoz narok podle doby drzby potvrdil poplatnik. -/
structure HeldCrypto where
  proceeds : Rat
  cost : Rat
  deriving Repr

/-- § 4 odst. 3: jednotny podil neosvobozene casti u prevodu zahrnutych do stropu daneho roku. -/
def cryptoTaxableShare (total : Rat) : Rat :=
  if total ≤ (cryptoHoldingCap : Rat) then 0 else (total - cryptoHoldingCap) / total

/-- Cl. XXII zakona c. 32/2025 Sb.: prvni den, kdy muze prevod vyuzit osvobozeni. -/
def cryptoExemptionStart : Std.Time.PlainDate := .ofYearMonthDayClip 2025 2 15

/-- § 4 odst. 1 pism. zj) a zk), § 10 odst. 1: zarazeni prevodu podle data realizace.
-- MODEL: [dated-crypto.holding] splneni doby drzby a dalsich podminek prebira model ze vstupu. -/
def HoldingGroup.addCrypto (g : HoldingGroup) (date : Std.Time.PlainDate) (held : Bool)
    (proceeds cost : Rat) : HoldingGroup :=
  let s := g.ordinary
  if date.toEpochDay.val < cryptoExemptionStart.toEpochDay.val then
    { g with ordinary := { s with excludedProceeds := s.excludedProceeds + proceeds, excludedCost := s.excludedCost + cost } }
  else
    let total := some (s.annualTotal.getD s.proceeds + proceeds)
    if held then
      { ordinary := { s with annualTotal := total }, heldProceeds := g.heldProceeds + proceeds, heldCost := g.heldCost + cost }
    else
      { g with ordinary := { s with annualTotal := total, proceeds := s.proceeds + proceeds, cost := s.cost + cost } }

/-- § 4 odst. 3 a § 10 odst. 4: pomer se pouzije na prijmy i jejich prokazane vydaje. -/
def HoldingGroup.taxable (g : HoldingGroup) (ratio : Rat) : Transfers :=
  { g.ordinary with excludedProceeds := g.ordinary.excludedProceeds + g.heldProceeds * ratio,
                    excludedCost := g.ordinary.excludedCost + g.heldCost * ratio,
                    heldTaxable := g.heldProceeds * ratio, heldExpense := g.heldCost * ratio }

/-- § 10 odst. 1 pism. b) bod 3 a § 4 odst. 3: v roce 2025 je strop spolecny pro podily, CP a kryptoaktiva, pote jen pro kryptoaktiva.
-- MODEL: [cap2025.order] hodnotove osvobozeni predchazi casovemu testu. Podily hodnotovy test nemaji. -/
def holdingTransfers (p : Params) (shares crypto interests : HoldingGroup) : Transfers × Transfers × Transfers :=
  if p.period.year ≤ 2024 then
    -- § 10 odst. 1 pism. b) bod 3: pred novelou c. 32/2025 Sb. zadny z testu kryptoaktiv neplati.
    let s := crypto.ordinary
    (shares.taxable 0,
      { excludedProceeds := s.excludedProceeds + s.proceeds + crypto.heldProceeds,
        excludedCost := s.excludedCost + s.cost + crypto.heldCost }, interests.taxable 0)
  else
  let countedShares := p.period == .tax2025 && !shares.ordinary.withinLimit securitiesExemptLimit
  let countedCrypto := !crypto.ordinary.withinLimit cryptoExemptLimit
  let ratio := cryptoTaxableShare ((if countedShares then shares.heldProceeds else 0) +
    (if countedCrypto then crypto.heldProceeds else 0) + (if p.period == .tax2025 then interests.heldProceeds else 0))
  (shares.taxable (if countedShares then ratio else 0), crypto.taxable (if countedCrypto then ratio else 0),
   interests.taxable (if p.period == .tax2025 then ratio else 0))

/-- Rozpis § 10 odst. 4. Soucet uznanych vydaju je prijem minus zisk celeho druhu.
-- MODEL: [cap2025.expenses] pri ztrate vykazeme nejprve vydaje do prijmu kazde skupiny,
-- zbylou ztratu jedne skupiny jen do zisku druhe. Rozpis nemeni dan. -/
def Transfers.breakdown (s : Transfers) (limit : Int) : List Rat :=
  let ordinary := if s.withinLimit limit then 0 else s.proceeds
  let exempt := s.annualTotal.getD s.proceeds - ordinary - s.heldTaxable
  let total := ordinary + s.excludedProceeds
  let allowed := total - s.gain limit
  let short := total - s.heldTaxable
  let held := min s.heldExpense (allowed - min short (s.excludedCost - s.heldExpense +
    if s.withinLimit limit then 0 else s.cost))
  [exempt, s.heldTaxable, held, short, allowed - held]

/-- Kratkodobe prevody a soucty tech, u kterych poplatnik potvrdil dobu drzby (§ 4 odst. 3). -/
def cryptoGroup (short : Transfers) (held : List HeldCrypto) : HoldingGroup :=
  let proceeds := (held.map (·.proceeds)).sum
  { ordinary := { short with annualTotal := some (short.annualTotal.getD (short.proceeds + proceeds)) },
    heldProceeds := proceeds, heldCost := (held.map (·.cost)).sum }

/-- Rozdeleni jednotlivych kvalifikovanych prevodu nezmeni zdanitelny uhrn prijmu ani vydaju. -/
theorem crypto_share_sum (q : Rat) (amounts : List Rat) :
    (amounts.map (· * q)).sum = amounts.sum * q := by
  induction amounts with
  | nil => simp
  | cons a rest ih => simp only [List.map_cons, List.sum_cons, ih, Rat.add_mul]

theorem crypto_without_exemption_2024 :
    let transfers := cryptoGroup { proceeds := 90000, cost := 10000 } [⟨10000, 3000⟩]
    ((holdingTransfers p2024 {} transfers {}).2.1.gain cryptoExemptLimit,
      (holdingTransfers p2025 {} transfers {}).2.1.gain cryptoExemptLimit) = (87000, 0) := by
  decide +kernel

theorem shared_cap_example :
    let group (n : Rat) : HoldingGroup := { heldProceeds := n, ordinary := { annualTotal := some n } }
    let (a, b, c) := holdingTransfers p2025 (group 30000000) (group 10000000) (group 60000000)
    a.heldTaxable = 18000000 ∧ b.heldTaxable = 6000000 ∧ c.heldTaxable = 36000000 := by decide +kernel

/-- § 4 odst. 3: do 40 000 000 Kc se nezdani nic, z uhrnu 50 000 000 Kc petina. -/
theorem crypto_share_examples :
    [10000000, 40000000, 50000000, 80000000].map cryptoTaxableShare = [0, 0, 1 / 5, 1 / 2] := by decide +kernel

/-- Cl. XXII zakona c. 32/2025 Sb.: prevod do 14. unora 2025 osvobodit nelze, od 15. unora se pocita do hodnotoveho
testu a dele drzena kryptoaktiva i do stropu 40 000 000 Kc. -/
theorem crypto_dates_example :
    let group (date : PlainDate) (held : Bool) :=
      let g := HoldingGroup.addCrypto { ordinary := { proceeds := 1000, cost := 100 } } date held 200 50
      ([g.ordinary.excludedProceeds, g.ordinary.excludedCost],
        [g.ordinary.annualTotal.getD 0, g.ordinary.proceeds, g.ordinary.cost], [g.heldProceeds, g.heldCost])
    [group (dayOf 2025 2 14) true, group (dayOf 2025 2 15) true, group (dayOf 2025 2 15) false] =
      [([200, 50], [0, 1000, 100], [0, 0]), ([0, 0], [1200, 1000, 100], [200, 50]), ([0, 0], [1200, 1200, 150], [0, 0])] := by
  decide +kernel

/-- Nekolik prevodu za sebou: prijmy, vydaje i uhrn pro hodnotovy test se scitaji. -/
theorem crypto_dates_sum :
    let add (g : HoldingGroup) (x : PlainDate × Bool) := g.addCrypto x.1 x.2 200 50
    let g := [(dayOf 2025 1 5, false), (dayOf 2025 2 1, true), (dayOf 2025 3 1, true), (dayOf 2025 4 1, true),
      (dayOf 2025 5 1, false), (dayOf 2025 6 1, false)].foldl add {}
    [g.ordinary.excludedProceeds, g.ordinary.excludedCost] = [400, 100] ∧
    [g.ordinary.annualTotal.getD 0, g.ordinary.proceeds, g.ordinary.cost] = [800, 400, 100] ∧
    [g.heldProceeds, g.heldCost] = [400, 100] := by decide +kernel

/-- § 4 odst. 3 a § 10 odst. 4: zdanitelna petina prijmu 60 000 000 Kc i vydaju 10 000 000 Kc se pripocte k prevodum
bez osvobozeni. -/
theorem holding_taxable_example :
    let g : HoldingGroup :=
      { ordinary := { excludedProceeds := 7, excludedCost := 3 }, heldProceeds := 60000000, heldCost := 10000000 }
    let s := g.taxable (1 / 5)
    [s.excludedProceeds, s.excludedCost, s.heldTaxable, s.heldExpense] = [12000007, 2000003, 12000000, 2000000] := by decide +kernel

/-- § 4 odst. 3: v roce 2025 patri do stropu dlouhodobe drzene cenne papiry, kryptoaktiva i podily, jen kdyz je cely
neosvobodi uhrn do 100 000 Kc. Od roku 2026 strop plati jen pro kryptoaktiva, do roku 2024 neplatil zadny. -/
theorem holding_cap_scope :
    let group (n : Rat) : HoldingGroup := { heldProceeds := n, ordinary := { annualTotal := some n } }
    let taxed (p : Params) (shares crypto interests : Rat) :=
      let (a, b, c) := holdingTransfers p (group shares) (group crypto) (group interests)
      [a.heldTaxable, b.heldTaxable, c.heldTaxable]
    [taxed p2025 80000000 100000 0, taxed p2025 100000 50000000 0, taxed p2025 0 0 50000000] =
      [[40000000, 0, 0], [0, 10000000, 0], [0, 0, 10000000]] ∧
    [taxed p2024 80000000 0 90000000, taxed p2026 80000000 50000000 90000000] = [[0, 0, 0], [0, 10000000, 0]] := by decide +kernel

/-- § 4 odst. 3 a § 10 odst. 4: vedle kratkodobeho zisku 80 000 Kc se zdani petina z dlouhodobych prijmu 50 000 000 Kc
a z vydaju 15 000 000 Kc. -/
theorem crypto_transfers_example :
    let crypto := cryptoGroup { proceeds := 100000, cost := 20000 } [⟨30000000, 10000000⟩, ⟨20000000, 5000000⟩]
    (holdingTransfers p2026 {} crypto {}).2.1.gain cryptoExemptLimit = 7080000 := by decide +kernel

/-- § 10 odst. 4: osvobozena cast, prijem a vydaj z prodeju po casovem testu a prijem a vydaj z ostatnich prodeju.
Uznane vydaje nikdy neprevysi zdanitelny prijem. -/
theorem breakdown_examples :
    let group (short shortCost held heldCost : Rat) : Transfers :=
      { proceeds := short, cost := shortCost, annualTotal := some 200000, excludedProceeds := held, excludedCost := heldCost,
        heldTaxable := held, heldExpense := heldCost }
    [group 120000 50000 20000 5000, group 10000 50000 1000 100, group 10000 2000 1000 5000, group 10000 20000 1000 5000].map
      (·.breakdown cryptoExemptLimit) =
      [[60000, 20000, 5000, 120000, 50000], [189000, 1000, 100, 10000, 10900], [189000, 1000, 5000, 10000, 2000],
       [189000, 1000, 1000, 10000, 10000]] ∧
    ({ proceeds := 100000, cost := 70000, excludedProceeds := 5000, excludedCost := 3000 } : Transfers).breakdown
      cryptoExemptLimit = [100000, 0, 0, 5000, 3000] := by decide +kernel

attribute [law_rule] Transfers.breakdown cryptoExemptionStart cryptoHoldingCap cryptoTaxableShare HoldingGroup.addCrypto HoldingGroup.taxable holdingTransfers

end CzLaw.Zdp.Dpfo
