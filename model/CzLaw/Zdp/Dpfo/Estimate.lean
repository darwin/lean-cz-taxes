import CzLaw.Zdp.Dpfo.Agreements

/-!
# CzLaw.Zdp.Dpfo.Estimate — rok bez vyhlasenych parametru

Rok, pro ktery narizeni vlady a sdeleni jeste nevysla, se pocita podle pravidel posledniho
zavedeneho obdobi a predpokladu mezd. Predpoklad neni pravni pravidlo: zadna deklarace tohoto
modulu ani pole struktury `Assumption` nenese `law_rule` ani citaci a `tools/check_quotes.py` to
hlida. Vety modelu vyzaduji `Params.Enacted` a na vypocet s predpokladem se nevztahuji.
-/

namespace CzLaw.Zdp.Dpfo

/-- Castka po rocnim rustu v procentech za dany pocet let, zaokrouhlena na cele Kc nahoru. -/
-- MODEL: [estimate.growth] rust se sklada po letech a vysledek se zaokrouhluje na cele Kc nahoru.
def Assumption.grown (amount : Int) (growthPct : Rat) (years : Nat) : Int :=
  ((amount : Rat) * (1 + growthPct / 100) ^ years).ceil

/-- Minimalni mzda po rocnim rustu v procentech, zaokrouhlena na cele stokoruny nahoru. -/
-- MODEL: [estimate.minimum] minimalni mzdu zaokrouhlujeme stejne, jako ji vyhlasuje § 111 odst. 3 zakoniku prace.
def Assumption.grownMinimum (amount : Int) (growthPct : Rat) (years : Nat) : Int :=
  (Assumption.grown amount growthPct years + 99) / 100 * 100

/-- Rozhodny prijem dohody o provedeni prace odhadnuty z prumerne mzdy. -/
-- MODEL: [estimate.agreement] pri pravidlech do roku 2024 ponechame pevnou hranici. Od roku 2025
-- pouzijeme ctvrtinu predpokladane prumerne mzdy zaokrouhlenou na cele petisetkoruny dolu.
def Assumption.agreementFrom (averageWage : Int) : Int := averageWage / 4 / 500 * 500

/-- Parametry roku `year` podle pravidel obdobi `base`. Mzdu lze zadat primo, jinak roste
z vyhlasene hodnoty obdobi `base`. -/
def Params.estimate (base : Params) (year : Nat) (averageWage minimumWage : Option Int)
    (averageGrowthPct minimumGrowthPct : Rat) (agreement : Option Int := none) : Params :=
  let years := year - base.year
  let average := averageWage.getD (Assumption.grown base.averageWage averageGrowthPct years)
  let minimum := minimumWage.getD (Assumption.grownMinimum base.minimumWage minimumGrowthPct years)
  let threshold := if base.period.year ≤ 2024 then agreementThreshold base else Assumption.agreementFrom average
  { period := base.period
    assumed := some ⟨year, average, minimum, agreement.getD threshold⟩ }

/-- § 7a ve zneni roku 2024: pri zpetnem porovnani samotny rust mezd nezmeni hranici DPP. -/
theorem estimate_agreement_2024 :
    let p := p2024.estimate 2025 (some 46557) (some 20800) 0 0
    !agreementInsured p 10000 ∧ agreementInsured p 10001 := by decide +kernel

/-- Odhad s nulovym rustem ma stejne parametry jako posledni vyhlasene obdobi. -/
theorem zero_growth_keeps_parameters :
    let e := p2026.estimate 2027 none none 0 0
    (e.averageWage, e.minimumWage, agreementThreshold e) =
      (p2026.averageWage, p2026.minimumWage, agreementThreshold p2026) ∧ e.year = 2027 := by
  decide +kernel

/-- Odhad minimalni mzdy pri rustu 5 % vyjde na cele stokoruny, pred zaokrouhlenim je to 26 145 Kc. -/
theorem estimate_minimum_2028 :
    Assumption.grown p2027.minimumWage 5 1 = 26145 ∧ (p2027.estimate 2028 none none 5 5).minimumWage = 26200 := by
  decide +kernel

/-- Zpetna zkouska parametru: rok 2026 odhadnuty z obdobi 2025 a skutecnych mezd ma vyhlasene parametry. -/
theorem backtest_2026_parameters :
    let e := p2025.estimate 2026 (some 48967) (some 22400) 0 0
    (e.averageWage, e.minimumWage, agreementThreshold e) =
      (p2026.averageWage, p2026.minimumWage, agreementThreshold p2026) := by
  decide +kernel

end CzLaw.Zdp.Dpfo
