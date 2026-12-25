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

/-- § 10 odst. 3 pism. c): prilezitostne dary od jednoho darce se scitaji a do 50 000 Kc vcetne jsou osvobozene.
Vyssi uhrn se zdani cely. Dar od pribuzneho nebo clena domacnosti osvobozuje vztah, opakovany dar od nikoho jineho
osvobozeny neni. -/
theorem gift_examples :
    let gift (donor : Nat) (amount : Int) (occasional := true) (exemption := GiftExemption.none) : ReceivedGift :=
      ⟨donor, amount, occasional, exemption⟩
    taxableGifts [gift 1 30000, gift 1 20000, gift 2 50001] = 50001 ∧
    taxableGifts [gift 1 50000, gift 1 1000 false] = 1000 ∧
    taxableGifts [gift 1 700000 true .relative, gift 2 700000 false .household] = 0 := by decide +kernel

/-- § 10 odst. 3 pism. c): do konce roku 2023 byla mez pro jednoho darce 15 000 Kc. -/
theorem gift_limit_change :
    [p2023, p2024].map (fun p => [15000, 15001, 50000, 50001].map fun amount => taxableGifts [⟨1, amount, true, .none⟩] p) =
      [[0, 15001, 50000, 50001], [0, 0, 0, 50001]] := by decide +kernel

attribute [law_rule] occasionalGiftLimit taxableGifts

end CzLaw.Zdp.Dpfo
