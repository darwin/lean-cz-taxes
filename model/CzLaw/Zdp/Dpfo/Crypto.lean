import Std.Time.Date
import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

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

/-- § 4 odst. 3: sestaveni explicitne zadanych kvalifikovanych prevodu. -/
def cryptoGroup (short : Transfers) (held : List HeldCrypto) : HoldingGroup :=
  let proceeds := (held.map (·.proceeds)).sum
  { ordinary := { short with annualTotal := some (short.annualTotal.getD (short.proceeds + proceeds)) },
    heldProceeds := proceeds, heldCost := (held.map (·.cost)).sum }

/-- § 4 odst. 3: samostatny strop dlouhodobych prevodu kryptoaktiv za rok 2026. -/
def cryptoTransfers (short : Transfers) (held : List HeldCrypto) : Transfers :=
  (holdingTransfers p2026 {} (cryptoGroup short held) {}).2.1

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

attribute [law_rule] Transfers.breakdown cryptoExemptionStart cryptoHoldingCap cryptoTaxableShare HoldingGroup.addCrypto HoldingGroup.taxable holdingTransfers cryptoTransfers

end CzLaw.Zdp.Dpfo
