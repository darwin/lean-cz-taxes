import CzLaw.Zdp.Dpfo.Params

namespace CzLaw.Zdp.Dpfo

/-- § 10 odst. 3 pism. c) bod 5: rocni mez prilezitostnych bezplatnych prijmu od jednoho darce. -/
def occasionalGiftLimit : Period → Int
  | .tax2020 | .tax2021 | .tax2022 | .tax2023 => 15000
  | _ => 50000

inductive GiftExemption where
  | none | relative | household
  deriving Repr, DecidableEq

/-- § 10 odst. 1 pism. n) a odst. 3 pism. c): soukromy penezni dar. -/
-- MODEL: [gifts.received] vztah podle bodu 1 nebo spolecnou domacnost vcetne dalsich podminek bodu 2 potvrzuje vstup.
structure ReceivedGift where
  donor : Nat
  amount : Int
  occasional : Bool
  exemption : GiftExemption
  deriving Repr

/-- § 10 odst. 3 pism. c): kazdy darce ma samostatny rocni test prilezitostnych prijmu. -/
def taxableGifts (gifts : List ReceivedGift) (p : Params := p2026) : Int :=
  let ordinary := gifts.filter (·.exemption == .none)
  let occasional := ordinary.filter (·.occasional)
  let donors := (occasional.map (·.donor)).eraseDups
  let taxable := donors.map fun donor =>
    let sum := ((occasional.filter (·.donor == donor)).map (·.amount)).sum
    if sum ≤ occasionalGiftLimit p.period then 0 else sum
  ((ordinary.filter (!·.occasional)).map (·.amount)).sum + taxable.sum

attribute [law_rule] occasionalGiftLimit taxableGifts

end CzLaw.Zdp.Dpfo
