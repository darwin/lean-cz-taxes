import CzLaw.Zdp.Dpfo.Model

namespace CzLaw.Zdp.Dpfo

/-- § 4 odst. 3: rocni strop osvobozeni prijmu z kvalifikovanych prevodu kryptoaktiv. -/
def cryptoHoldingCap : Int := 40000000

/-- § 4 odst. 1 pism. zk): prevod, jehoz narok podle doby drzby potvrdil poplatnik. -/
structure HeldCrypto where
  proceeds : Rat
  cost : Rat
  deriving Repr

/-- § 4 odst. 3: jednotny podil neosvobozene casti za cely rok. -/
def cryptoTaxableShare (total : Rat) : Rat :=
  if total ≤ (cryptoHoldingCap : Rat) then 0 else (total - cryptoHoldingCap) / total

/-- § 4 odst. 3 a § 10 odst. 4: pomer se pouzije na prijmy i jejich prokazane vydaje. -/
def cryptoTransfers (short : Transfers) (held : List HeldCrypto) : Transfers :=
  let proceeds := (held.map (·.proceeds)).sum
  let costs := (held.map (·.cost)).sum
  let share := cryptoTaxableShare proceeds
  { short with
    annualTotal := some (short.annualTotal.getD (short.proceeds + proceeds)),
    excludedProceeds := short.excludedProceeds + proceeds * share,
    excludedCost := short.excludedCost + costs * share }

/-- Rozdeleni jednotlivych kvalifikovanych prevodu nezmeni zdanitelny uhrn prijmu ani vydaju. -/
theorem crypto_share_sum (q : Rat) (amounts : List Rat) :
    (amounts.map (· * q)).sum = amounts.sum * q := by
  induction amounts with
  | nil => simp
  | cons a rest ih => simp only [List.map_cons, List.sum_cons, ih, Rat.add_mul]

attribute [law_rule] cryptoHoldingCap cryptoTaxableShare cryptoTransfers

end CzLaw.Zdp.Dpfo
