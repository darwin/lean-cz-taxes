import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Zdp.Dpfo.Filing
import CzLaw.Zdp.Dpfo.Model
import CzLaw.Zdp.Mzdy.Model

/-!
# CzLaw.Zdp.Mzdy.Settlement — rocni zuctovani zaloh a danoveho zvyhodneni (§ 35d odst. 6 az 9 a § 38ch)

Posledni platce spocte rocni dan jen ze mzdy a porovna ji se srazenymi zalohami a vyplacenymi mesicnimi bonusy.
Doplatek vyplati, nedoplatek nesrazi. Kdo podava priznani, zuctovani nema.
-/

namespace CzLaw.Zdp.Mzdy

open Dpfo
open DanovyRad.Deadlines (Deadline monthDay)

/-! ## Kdo muze o zuctovani pozadat -/

/-- § 38ch odst. 1 a 3 a § 38g: proc platce zuctovani neprovede. -/
inductive Obstacle where
  | noWage | concurrent | unsigned | mustFile | willFile | notRequested | noDocuments
  deriving Repr, DecidableEq

/-- § 38g: priznani je povinne z duvodu, ktery vysledek pojmenuje. Nezname udaje povinnost neurci. -/
def mustFile : FilingReason → Bool
  | .solidarityTax | .loss | .grossIncome | .otherIncome | .concurrent | .unsigned | .failedFlat => true
  | .lowIncome | .employeeExemption | .flatTax | .needEmployers | .needDeclarations => false

/-- Skutecnosti, ktere poplatnik dolozi poslednimu platci do 15. unora. -/
structure SettlementFacts where
  /-- Uhrn mezd, ktere do zuctovani vstupuji. -/
  wage : Int
  concurrent : Bool
  signed : Bool
  filing : FilingReason
  willFile : Bool := false
  requested : Bool := true
  documents : Bool := true

/-- § 38ch odst. 1 a 3: vsechny prekazky zuctovani. Prazdny seznam znamena, ze ho platce provede. -/
-- MODEL: [settlement.request] zadost, doklady predchozich platcu a jejich vcasnost potvrzuje vstup. Posledni
-- platce trva, zuctovani spravcem dane po zaniku platce (§ 38ch odst. 2) nepocitame.
def obstacles (f : SettlementFacts) : List Obstacle :=
  (if f.wage ≤ 0 then [.noWage] else []) ++
  (if f.concurrent then [.concurrent] else []) ++
  (if f.signed then [] else [.unsigned]) ++
  -- Soubeh a chybejici prohlaseni uz seznam uvadi jako samostatnou prekazku.
  (if mustFile f.filing && f.filing != .concurrent && f.filing != .unsigned then [.mustFile] else []) ++
  (if f.willFile then [.willFile] else []) ++
  (if f.requested then [] else [.notRequested]) ++
  (if f.documents then [] else [.noDocuments])

/-- § 38k odst. 7: dodatecne prohlaseni u vyjmenovanych platcu. Mesicni zalohy uz nezmeni. -/
def Group.signedLater (g : Group) (late : List Nat) : Group :=
  { g with signed := g.signed || g.payer.any late.contains }

/-- § 38k odst. 6: na stejne obdobi ma prohlaseni nejvyse jeden platce, i kdyz ho poplatnik ucini dodatecne. -/
def declaredOnce (gs : List Group) : Bool :=
  !gs.any fun g => gs.any fun h => g.signed && h.signed && g.month == h.month && g.payer != h.payer &&
    (g.lines.flatMap (·.days)).any (h.lines.flatMap (·.days)).contains

/-! ## Vypocet -/

/-- § 38ch odst. 4 a § 35d odst. 6 a 7: do rocni dane vstupuje jen mzda, nezdanitelne casti a osobni slevy. -/
-- MODEL: [settlement.scope] dalsi prijmy do limitu § 38g odst. 2 zuctovani nemeni. Ztratu, zapocet ani samostatny
-- zaklad lze uplatnit jen v priznani.
def wagesOnly (t : Taxpayer) : Taxpayer :=
  { employment := t.employment, employerPremium := t.employerPremium, deductions := t.deductions, personal := t.personal }

structure Settlement where
  /-- § 35d odst. 7: srazene zalohy minus dan po vsech slevach. -/
  tax : Int
  /-- § 35d odst. 7: rocni bonus minus vyplacene mesicni bonusy. -/
  bonus : Int
  deriving Repr, DecidableEq

/-- § 35d odst. 6 a 7 a § 38ch odst. 4 a 5: rozdil na dani a rozdil na bonusu. -/
-- MODEL: [settlement.retained] pri prijmu pod sestinasobkem minimalni mzdy je rozdil na bonusu nula, jak uvadi pokyn
-- k radku 30 tiskopisu 25 5460/1. Vyplacene mesicni bonusy proto nesnizi ani preplatek na dani.
def settle (p : Params) (t : Taxpayer) (withheld paidBonuses : Int) : Settlement :=
  let r := compute p (wagesOnly t)
  { tax := withheld - (r.taxAfterCredits - r.childCredit)
    bonus := if bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t) then r.annualBonus - paidBonuses else 0 }

/-- § 35d odst. 8 a § 38ch odst. 5: castka, kterou musi doplatek prevysit. -/
def settlementMinimum : Int := 50

/-- § 35d odst. 7: oba rozdily se sectou i s opacnymi znamenky. -/
def Settlement.total (s : Settlement) : Int := s.tax + s.bonus

/-- § 35d odst. 8 a § 38ch odst. 5: maly doplatek se nevyplaci a nedoplatek se nesrazi. -/
def Settlement.payout (s : Settlement) : Int := if settlementMinimum < s.total then s.total else 0

/-- § 35d odst. 8 a 9: cast doplatku, ktera je preplatkem na dani. -/
def Settlement.refund (s : Settlement) : Int := min s.payout (pos s.tax)

/-- § 35d odst. 8 a 9: cast doplatku, ktera je doplatkem na bonusu. -/
def Settlement.topUp (s : Settlement) : Int := s.payout - s.refund

/-- § 38h odst. 9 a § 35d odst. 8: bez priznani zustane poplatnikovi dan ze srazenych zaloh po vyplacenych
bonusech a doplatku ze zuctovani. -/
def finalWageTax (a : TaxPayments) (payout : Int) : Int := a.withheld - a.refunded - a.bonuses - payout

/-- § 35c odst. 12 a § 38ch odst. 5: pozdejsi priznani zapocte vyporadane castky prave jednou, preplatek proti
zaloham a doplatek na bonusu k vyplacenym bonusum. -/
def Settlement.record (s : Settlement) (a : TaxPayments) : TaxPayments :=
  { a with refunded := a.refunded + s.refund, bonuses := a.bonuses + s.topUp }

/-! ## Lhuty -/

/-- § 38ch odst. 1 a 3 a § 38k odst. 5 a 7: zadost, doklady i dodatecne prohlaseni do 15. unora. -/
def requestDeadline (year : Int) : Deadline := .of (monthDay (year + 1) 2 15)

/-- § 38ch odst. 4: vypocet do 31. brezna. Za rok 2027 uz tuto lhutu zakon neuvadi, vysledek patri do hlaseni
za brezen (odst. 7). -/
def settlementDeadline (year : Int) : Option Deadline :=
  if year ≤ 2026 then some (.of (monthDay (year + 1) 3 31)) else none

/-! ## Vlastnosti -/

/-- § 35d odst. 8: vyplaci se jen castka nad 50 Kc, poplatnik nikdy nedoplaci. -/
theorem payout_limits (s : Settlement) : s.payout = 0 ∨ settlementMinimum < s.payout := by
  unfold Settlement.payout; split <;> omega

/-- § 35d odst. 8 a 9: preplatek na dani a doplatek na bonusu jsou nezaporne a daji vyplacenou castku. -/
theorem payout_parts (s : Settlement) : 0 ≤ s.refund ∧ 0 ≤ s.topUp ∧ s.refund + s.topUp = s.payout := by
  unfold Settlement.topUp Settlement.refund Settlement.payout settlementMinimum pos
  split <;> omega

/-- § 35d odst. 6: pod sestinasobkem minimalni mzdy vyplacene mesicni bonusy vysledek nezmeni. -/
theorem retained_bonuses (p : Params) (t : Taxpayer) (withheld a b : Int)
    (h : ¬ bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t)) :
    settle p t withheld a = settle p t withheld b := by
  simp [settle, h]

/-- § 35c odst. 12 a § 35d odst. 8: pozdejsi priznani na stejnou dan po bonusu srovna jen to, co zuctovani nevyplatilo.
Pod sestinasobkem minimalni mzdy navic vrati vyplacene mesicni bonusy, ktere by po zuctovani zustaly. -/
theorem later_return (p : Params) (t : Taxpayer) (withheld bonuses : Int) :
    let s := settle p t withheld bonuses
    let r := compute p (wagesOnly t)
    (s.record { withheld, bonuses }).balance (r.taxAfterCredits - r.childCredit - r.annualBonus) =
      s.payout - s.total + if bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t) then 0 else bonuses := by
  intro s r
  have parts := (payout_parts s).2.2
  have total : s.total = withheld - (r.taxAfterCredits - r.childCredit) +
      if bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t) then r.annualBonus - bonuses else 0 := rfl
  have none : ¬ bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t) → r.annualBonus = 0 := by
    intro h; simp [r, compute, h]
  simp only [Settlement.record, TaxPayments.balance]
  split at total <;> simp_all <;> omega

/-- § 35d odst. 8: po vyplacenem doplatku uz radne priznani ze stejnych udaju nic nezmeni. -/
theorem paid_once (p : Params) (t : Taxpayer) (withheld bonuses : Int)
    (eligible : bonusIncomeThreshold p ≤ bonusIncome (wagesOnly t))
    (paid : 0 < (settle p t withheld bonuses).payout) :
    let r := compute p (wagesOnly t)
    ((settle p t withheld bonuses).record { withheld, bonuses }).balance
      (r.taxAfterCredits - r.childCredit - r.annualBonus) = 0 := by
  have h := later_return p t withheld bonuses
  simp only [eligible, ite_true] at h
  intro r
  rw [h]
  revert paid
  unfold Settlement.payout
  split <;> omega

/-- § 38ch odst. 1 a 4: za rok 2025 zadost do pondeli 16. unora 2026, vypocet do 31. brezna 2026. Za rok 2023
konci bezna lhuta po Velikonocich 2. dubna 2024. -/
theorem settlement_deadlines :
    [2023, 2025, 2026].map (fun y => DanovyRad.Deadlines.ymd (requestDeadline y).last) =
      [(2024, 2, 15), (2026, 2, 16), (2027, 2, 15)] ∧
    [2023, 2025, 2026, 2027].map (fun y => (settlementDeadline y).map fun d => DanovyRad.Deadlines.ymd d.last) =
      [some (2024, 4, 2), some (2026, 3, 31), some (2027, 3, 31), none] := by
  decide +kernel

attribute [law_rule] mustFile obstacles Group.signedLater declaredOnce wagesOnly settle settlementMinimum
  Settlement.total Settlement.payout Settlement.refund Settlement.topUp finalWageTax Settlement.record
  requestDeadline settlementDeadline

end CzLaw.Zdp.Mzdy
