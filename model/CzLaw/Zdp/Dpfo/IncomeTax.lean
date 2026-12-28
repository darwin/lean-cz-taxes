import CzLaw.DanovyRad.Rounding.Model
import CzLaw.Zdp.Dpfo.TaxBase

/-!
# CzLaw.Zdp.Dpfo.IncomeTax — odpocty a dan pred slevami
-/

namespace CzLaw.Zdp.Dpfo

/-! ## Nezdanitelne casti zakladu dane § 15 -/

/-- § 15 odst. 1: dary jen nad 2 % zakladu dane nebo od 1 000 Kc, nejvyse 15 %, v letech 2020 az 2026
nejvyse 30 % (zakon c. 39/2021 Sb. a § 1 zakona c. 128/2022 Sb.). -/
-- MODEL: [gift.eligibility] prijemce, ucel, oceneni a podil na daru jiz byly overeny.
-- MODEL: [gift.precision] procentni strop ponechavame presny az do zaokrouhleni snizeneho zakladu (§ 16 odst. 2),
-- radek 46 priznani prebira cele Kc zadane poplatnikem (doc/otazky.md, otazka 9).
def giftDeduction (base : Rat) (gifts : Int) (p : Params := p2026) : Rat :=
  if base * giftMinPct < (gifts : Rat) * 100 ∨ giftMinAmount ≤ gifts then
    min gifts (percent p.giftMaxPct base)
  else 0

/-- § 15 odst. 4: limit uroku 150 000 Kc, pri placeni jen po cast roku 1/12 za kazdy mesic. -/
def mortgageCap (months : Nat) (annual : Int := mortgageInterestCap) : Int := annual * (min months 12 : Nat) / 12

/-- Cl. IV body 3 a 4 zakona c. 386/2020 Sb., § 15 odst. 3 a 4 pred zmenou. -/
def legacyHousing (year : Int) : Bool := year < 2021

/-- § 15 odst. 4 a cl. IV zakona c. 386/2020 Sb.: mesicni limity se urci pro kazdy rezim zvlast,
soucet obou rezimu omezuje strop dosavadniho rezimu. -/
-- MODEL: [mortgage-mixed.limit] soubeh obou rezimu prechodne ustanoveni vyslovne neresi. Podle metodiky Financni spravy
-- se nove uvery uplatni do 150 000 Kc a soucet vsech uveru do 300 000 Kc.
-- MODEL: [mortgage-mixed.months] spolecny strop kratime podle poctu mesicu, ve kterych domacnost platila jakekoli uroky.
-- Bez tohoto udaje predpokladame uplny prekryv obou obdobi, tedy delsi z nich.
-- MODEL: [mortgage.eligibility] vstup jiz splnuje podminky bydleni, vlastnictvi a pripadneho pomerneho uziti podle § 15 odst. 3 az 5.
def Deductions.interest (d : Deductions) : Int :=
  let recent := min (pos d.mortgageInterest) (mortgageCap d.mortgageMonths)
  let legacy := min (pos d.legacyInterest) (mortgageCap d.legacyMonths legacyMortgageCap)
  let months := d.householdMonths.getD (max d.mortgageMonths d.legacyMonths)
  let household := min (recent + legacy) (mortgageCap months legacyMortgageCap)
  min household (pos (d.allocatedInterest.getD household))

/-- § 15 odst. 5 a 6: do konce roku 2023 dva samostatne stropy, od roku 2024 spolecny. -/
def Deductions.savings (d : Deductions) (p : Params) : Int :=
  if p.period.year ≤ 2023 then
    min (pos d.pensionSaving) individualSavingsCap + min (pos d.lifeInsurance) individualSavingsCap
  else min (pos d.retirement) retirementCap

/-- Uhrn nezdanitelnych casti, nejvyse do vyse zakladu dane.
-- MODEL: [mortgage.allocation] vstup je uhrn uznatelnych uroku domacnosti. Jediny uplatnujici
pouzije cely odpocet; pri rozdeleni uzivatel zada svuj podil po omezeni. -/
def deductions (t : Taxpayer) (p : Params := p2026) : Rat :=
  let b := taxBase t p
  min (baseAfterLoss t p) (giftDeduction b (pos t.deductions.gifts) p +
    t.deductions.interest +
    t.deductions.savings p)

/-- § 16 odst. 2: zaklad snizeny o nezdanitelne casti, zaokrouhleny na sta Kc dolu. -/
def reducedBase (t : Taxpayer) (p : Params := p2026) : Int := roundDown100 (baseAfterLoss t p - deductions t p).floor

attribute [law_rule] giftDeduction mortgageCap legacyHousing Deductions.interest Deductions.savings
  deductions reducedBase

/-! ## Dan § 16 -/

/-- § 16 odst. 1: dan v halerich pred zaokrouhlenim, pro radek 57 priznani. -/
def tax16Halere (p : Params) (b : Int) : Int :=
  if p.superGross then rateBasic * b else rateBasic * min b (rateThreshold p) + rateHigh * pos (b - rateThreshold p)

/-- § 16: vysledek zaokrouhlen na cele Kc nahoru (§ 146 odst. 1 danoveho radu). -/
def tax16 (p : Params) (b : Int) : Int :=
  DanovyRad.Rounding.roundUpFromHalere (tax16Halere p b)

/-- § 16a odst. 2 a 3 do konce roku 2020: hrube prijmy § 6 a vysledek § 7, pred nezdanitelnymi castmi a slevami. -/
-- MODEL: [ordinary.solidarity] letosni ztratu ze samostatne cinnosti uplatnime i pro solidarni zvyseni.
-- MODEL: [ordinary.solidarity-loss] uplatnenou ztratu z minulych let odecteme podle rozsudku NSS 9 Afs 386/2018, nejvyse
-- vsak do vysledku § 7. Od prijmu § 6 ji odecist nelze (§ 5 odst. 3). Pokyny k priznani ji pomijeji (doc/otazky.md, otazka 34).
def solidarity (p : Params) (t : Taxpayer) : Rat :=
  if p.superGross then
    let earlier := min ((lossUses p t).map (·.used)).sum (max (partial7 t) 0)
    percent solidarityRate (max ((t.employment : Rat) + partial7 t - earlier - rateThreshold p) 0)
  else 0

/-- § 16 a § 16a ve zneni pro rok 2020: nejprve pricteme zvyseni, pote zaokrouhlime na cele Kc nahoru.
Bezna dan ze zakladu v celych stokorunach je v roce 2020 celociselna. -/
def incomeTax (p : Params) (t : Taxpayer) : Int :=
  tax16 p (reducedBase t p) + (solidarity p t).ceil

attribute [law_rule] tax16Halere tax16 solidarity incomeTax

/-! ## Samostatny zaklad dane -/

/-- § 16a odst. 1: samostatna sazba pro volbu podle § 8 odst. 8. -/
def separateRate : Int := 15

/-- § 16a odst. 2: samostatny zaklad zaokrouhleny na cela sta dolu. -/
def separateTax (income : Int) : Int := roundDown100 (pos income) * separateRate / 100

/-- § 16ab odst. 1 az 3: sleva na dani patri k § 16, nevycerpany bonus snizuje dan podle § 16a. -/
def offsetSeparate (general bonus separate : Int) : Int × Int :=
  (general + pos (separate - bonus), pos (bonus - separate))

attribute [law_rule] separateRate separateTax offsetSeparate

end CzLaw.Zdp.Dpfo
