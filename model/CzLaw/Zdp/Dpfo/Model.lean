import CzLaw.Zdp.Dpfo.IncomeTax
import CzLaw.Zdp.Dpfo.Credits

/-!
# CzLaw.Zdp.Dpfo.Model — vypocet dane z prijmu fyzickych osob za rok

Model rocniho vypoctu podle casti prvni zakona c. 586/1992 Sb. (a casti treti pro
slevy a zvyhodneni) pro danoveho rezidenta CR. Poradi vypoctu sleduje radky danoveho
priznani:

1. dilci zaklady dane § 6 az § 10,
2. zaklad dane § 5 (ztrata z § 7 a § 9 snizuje jen uhrn § 7 az § 10),
3. nezdanitelne casti § 15, zaokrouhleni na sta Kc dolu § 16 odst. 2,
4. dan § 16 (15 % / 23 %), zaokrouhleni nahoru na cele Kc,
5. slevy § 35ba, danove zvyhodneni a bonus § 35c, dan poplatnika § 16ab,
6. predepsana dan podle § 38b a jeji rocni rozdil proti naroku na bonus.

Co model zamerne vynechava, je oznaceno `-- MODEL:` a shrnuto v `doc/hranice-modelu.md`.
-/

namespace CzLaw.Zdp.Dpfo

/-- § 38b: mala dan se nepredepise, s vyjimkou dane nebo zalohy vybrane srazkou. -/
def assessedTax (withheld : Bool) (income : Rat) (tax : Int) (p : Params := p2026) : Int :=
  let limit := if p.period.year < 2023 then earlierIncomeLimit else unassessedIncomeLimit
  if withheld then tax else if tax ≤ unassessedTaxLimit ∨ income ≤ limit then 0 else tax

/-- § 38b: predepsana dan. Mez prijmu se posuzuje vcetne prijmu v samostatnem zakladu. -/
def dueTax (p : Params) (t : Taxpayer) (separateIncome : Option Int) (tax : Int) : Int :=
  let income := match separateIncome with | none => taxableIncome t p | some amount => taxableIncome t p + amount
  assessedTax t.withheld income tax p

attribute [law_rule] assessedTax dueTax

/-! ## Vysledek -/

/-- Mezivysledky a vysledek, v poradi radku priznani. -/
structure Result where
  partial6 : Int
  partial7 : Rat
  partial8 : Int
  partial9 : Rat
  partial10 : Rat
  unusedLoss : Rat
  taxBase : Rat
  deductions : Rat
  reducedBase : Int
  tax16 : Int
  credits35ba : Int
  /-- Cast slev § 35ba, ktera skutecne snizila dan. Dan pred slevami uz snizil zapocet zahranicni dane. -/
  creditsApplied : Int
  /-- Dan po slevach § 35ba (nejvyse do nuly). -/
  taxAfterCredits : Int
  childBenefit : Int
  /-- Sleva na dani podle § 35c odst. 2. -/
  childCredit : Int
  /-- Danovy bonus podle § 35c odst. 3 a 4 (rocni narok). -/
  annualBonus : Int
  /-- Dan poplatnika (§ 16ab odst. 1, bez § 16a). -/
  taxComputed : Int
  /-- § 38b: predepsana rocni dan pred zohlednenim plateb. -/
  taxDue : Int
  /-- Konstrukce modelu: rocni predepsana dan minus rocni narok na bonus.
  -- MODEL: [ordinary.net] bez zapoctu zaloh, vyplacenych mesicnich bonusu a jejich zuctovani (§ 35c odst. 12, § 35d). -/
  annualNet : Int
  deriving Repr, DecidableEq

/-- § 16ab, § 35ba, § 35c a § 38b: rocni vypocet a predepsana dan. -/
def compute (p : Params) (t : Taxpayer) (separateIncome : Option Int := none) : Result :=
  -- MODEL: [ordinary.separate] samostatny zaklad tvori uhrn zvolenych zpusobilych zahranicnich dividend. Zapocet zahranicni dane pocita `computeCredited` jen ze zadanych polozek. Srazku z DPP pro § 36 odst. 6 predava modul Agreements.
  -- MODEL: [ordinary.deductions] bez odpoctu na vyzkum ci vzdelavani (§ 34 odst. 4) a bez slev § 35, 35a a 35b.
  let rb := reducedBase t p
  let d16 := incomeTax p t
  let c := credits35ba p t
  -- MODEL: [ordinary.credits] slevy § 35ba snizuji dan nejvyse na nulu (§ 35c odst. 2 a 3, pokyny k radku 71)
  let applied := min c d16
  let after := pos (d16 - c)
  let cb := childBenefit t.personal p.superGross
  let cc := min cb after
  let raw := cb - cc
  let bonus := if bonusIncomeThreshold p ≤ bonusIncome t ∧ bonusMin ≤ raw then cappedBonus p raw else 0
  let (calculated, bonus) := match separateIncome with
    | none => (after - cc, bonus)
    | some amount => offsetSeparate (after - cc) bonus (separateTax amount)
  let due := dueTax p t separateIncome calculated
  { partial6 := partial6 t, partial7 := partial7 t, partial8 := partial8 t, partial9 := partial9 t,
    partial10 := partial10 t p, unusedLoss := unusedLoss t p, taxBase := taxBase t p, deductions := deductions t p,
    reducedBase := rb, tax16 := d16, credits35ba := c, creditsApplied := applied, taxAfterCredits := after,
    childBenefit := cb, childCredit := cc, annualBonus := bonus, taxComputed := calculated, taxDue := due,
    annualNet := due - bonus }

attribute [law_rule] Result.annualBonus Result.taxComputed Result.taxDue compute

/-! ## Platby a penezni tok -/

/-- § 38a odst. 1 a § 35c odst. 12: skutecne platby k vyporadani v priznani. -/
structure TaxPayments where
  withheld : Int := 0
  refunded : Int := 0
  other : Int := 0
  bonuses : Int := 0
  deriving Repr

/-- § 38a odst. 1, § 35c odst. 12 a § 38ch odst. 5: radek 91 po zohledneni vracenych preplatku. -/
def TaxPayments.balance (a : TaxPayments) (annualNet : Int) : Int :=
  annualNet + a.bonuses - (a.withheld - a.refunded) - a.other

attribute [law_rule] TaxPayments.balance

/-- Skutecne prijate a zaplacene penize za rok, pred modelovanou DPFO. -/
structure CashFlow where
  receipts : Int
  payments : Int
  deriving Repr

/-- Konstrukce modelu: penezni tok po rocni DPFO. Prijem podle § 3 odst. 2 zahrnuje i nepenezni plneni.
-- MODEL: [ordinary-flow.year] penezni vstupy jsou samostatne, dan a bonus se priradi roku naroku.
Pojistne zde nepocitame, odecita ho `cashAfterPremiums`. -/
def CashFlow.afterTax (flow : CashFlow) (r : Result) : Int :=
  flow.receipts - flow.payments - r.annualNet

def cash (p : Params) (t : Taxpayer) (flow : CashFlow) : Int := flow.afterTax (compute p t)

/-- Konstrukce modelu: penezni tok po rocni DPFO a po rocnich pojistnych OSVC, ktera pocitaji
navazujici modely.
-- MODEL: [premium-flow.year] pojistne priradime roku, za ktery se plati. Zalohy, doplatek a preplatek nepocitame
a `flow.payments` je nesmi obsahovat. -/
def cashAfterPremiums (p : Params) (t : Taxpayer) (flow : CashFlow) (premiums : List Int) : Int :=
  cash p t flow - premiums.sum

-- `Result.annualNet`, `CashFlow.afterTax` a `cashAfterPremiums` jsou konstrukce modelu bez opory
-- v predpisu, proto bez `law_rule`.

end CzLaw.Zdp.Dpfo
