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
                    excludedCost := g.ordinary.excludedCost + g.heldCost * ratio }

/-- § 4 odst. 3: v roce 2025 sdileji limit dlouhodobe prevody CP a kryptoaktiv, v roce 2026 jen kryptoaktiva.
-- MODEL: [cap2025.other-shares] zadne soubezne prevody podilu podle § 4 odst. 1 pism. q). Hodnotove osvobozeni predchazi casovemu testu. -/
def holdingTransfers (p : Params) (shares crypto : HoldingGroup) : Transfers × Transfers :=
  let countedShares := p.period == .tax2025 && !shares.ordinary.withinLimit securitiesExemptLimit
  let countedCrypto := !crypto.ordinary.withinLimit cryptoExemptLimit
  let ratio := cryptoTaxableShare ((if countedShares then shares.heldProceeds else 0) +
                                    (if countedCrypto then crypto.heldProceeds else 0))
  (shares.taxable (if countedShares then ratio else 0), crypto.taxable (if countedCrypto then ratio else 0))

/-- § 4 odst. 3: sestaveni explicitne zadanych kvalifikovanych prevodu. -/
def cryptoGroup (short : Transfers) (held : List HeldCrypto) : HoldingGroup :=
  let proceeds := (held.map (·.proceeds)).sum
  { ordinary := { short with annualTotal := some (short.annualTotal.getD (short.proceeds + proceeds)) },
    heldProceeds := proceeds, heldCost := (held.map (·.cost)).sum }

/-- § 4 odst. 3: samostatny strop dlouhodobych prevodu kryptoaktiv za rok 2026. -/
def cryptoTransfers (short : Transfers) (held : List HeldCrypto) : Transfers :=
  (holdingTransfers p2026 {} (cryptoGroup short held)).2

/-- Rozdeleni jednotlivych kvalifikovanych prevodu nezmeni zdanitelny uhrn prijmu ani vydaju. -/
theorem crypto_share_sum (q : Rat) (amounts : List Rat) :
    (amounts.map (· * q)).sum = amounts.sum * q := by
  induction amounts with
  | nil => simp
  | cons a rest ih => simp only [List.map_cons, List.sum_cons, ih, Rat.add_mul]

attribute [law_rule] cryptoExemptionStart cryptoHoldingCap cryptoTaxableShare HoldingGroup.addCrypto HoldingGroup.taxable holdingTransfers cryptoTransfers

end CzLaw.Zdp.Dpfo
