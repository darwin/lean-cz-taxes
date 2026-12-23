import CzLaw.DanovyRad.Deadlines.Model
import CzLaw.Zdp.Mzdy.Model

/-!
# CzLaw.Zdp.Mzdy.Remittance — mesicni odvod dane ze mzdy (§ 6 odst. 4, § 35d odst. 5, § 38d odst. 3, § 38h a § 38hb)

Zalohy odvadi zamestnavatel jednim uhrnem snizenym o vyplacene mesicni bonusy. Bonus, na ktery zalohy nestaci,
snizuje dalsi odvody tehoz roku. Dan srazenou podle § 6 odst. 4 plati do konce roku 2026 zvlast.
-/

namespace CzLaw.Zdp.Mzdy

open Dpfo
open DanovyRad.Deadlines (Deadline monthDay ymd)

/-- Dan z jedne mesicni vyplaty. Samostatny zaklad podle § 6 odst. 4 stoji mimo beznou zalohu. -/
structure WageTax where
  advance : Int
  bonus : Int := 0
  separate : Int := 0

/-- § 6 odst. 4 a § 38h odst. 10: uhrn zaloh za mesic. Od roku 2027 k nemu patri i zaloha ze samostatneho zakladu. -/
def monthlyAdvances (p : Params) (rows : List WageTax) : Int :=
  (rows.map (·.advance)).sum + if p.period.from2027 then (rows.map (·.separate)).sum else 0

/-- § 6 odst. 4 a § 38d odst. 3 do konce roku 2026: uhrn dane vybirane srazkou ze mzdy. -/
def monthlyWithholding (p : Params) (rows : List WageTax) : Int :=
  if p.period.from2027 then 0 else (rows.map (·.separate)).sum

/-- Odvod zaloh za jeden mesic. -/
structure AdvancePayment where
  withheld : Int
  bonuses : Int
  /-- Bonus z drivejsich mesicu, ktery zalohy dosud nepokryly. -/
  carried : Int
  paid : Int
  /-- Bonus, ktery snizi dalsi odvody nebo o nej platce pozada. -/
  left : Int

/-- § 35d odst. 5: vyplacene bonusy snizi odvod zaloh za dany mesic a zbytek odvody dalsich mesicu.
-- MODEL: [remittance.bonus] o poukazani chybejici castky platce nezada. Od roku 2027 bonus snizuje i zalohu ze samostatneho
-- zakladu, protoze zakon mluvi o celkovem objemu zaloh. Doplatky z rocniho zuctovani nezapocitavame. -/
def advancePayments (carried : Int) : List (Int × Int) → List AdvancePayment
  | [] => []
  | (withheld, bonuses) :: rest =>
    let net := withheld - bonuses - carried
    ⟨withheld, bonuses, carried, pos net, pos (-net)⟩ :: advancePayments (pos (-net)) rest

/-- § 38h odst. 7 a 10, od roku 2027 § 38hb ZDP a § 7 odst. 1 zakona c. 323/2025 Sb.: odvod zaloh ze mzdy za dany mesic. -/
-- MODEL: [remittance.settlement] mzdu za mesic zamestnavatel zuctuje a vyplati v nasledujicim mesici.
def wageAdvanceDue (year month : Nat) : Deadline := .of (monthDay year (month + 1) 20)

/-- § 38d odst. 1 a 3: srazka pri vyplate v nasledujicim mesici, odvod do konce mesice po ni. -/
def wageWithholdingDue (year month : Nat) : Deadline := .of ((monthDay year (month + 3) 1).addDays (-1))

attribute [law_rule] monthlyAdvances monthlyWithholding advancePayments wageAdvanceDue wageWithholdingDue

/-- Zmena rezimu v roce 2027 presouva samostatny zaklad mezi platbami, uhrn dane nemeni. -/
theorem monthly_tax_total (p : Params) (rows : List WageTax) :
    monthlyAdvances p rows + monthlyWithholding p rows = (rows.map (·.advance)).sum + (rows.map (·.separate)).sum := by
  unfold monthlyAdvances monthlyWithholding
  split <;> omega

theorem advance_payments_nonneg (carried : Int) (rows : List (Int × Int)) :
    ∀ r ∈ advancePayments carried rows, 0 ≤ r.paid ∧ 0 ≤ r.left := by
  induction rows generalizing carried with
  | nil => simp [advancePayments]
  | cons r rs ih =>
    simp only [advancePayments, List.mem_cons, forall_eq_or_imp]
    exact ⟨⟨pos_nonneg _, pos_nonneg _⟩, ih _⟩

/-- Bonus, ktery zbyva po poslednim mesici rady. -/
def bonusLeft (carried : Int) (rows : List (Int × Int)) : Int :=
  ((advancePayments carried rows).getLast?.map (·.left)).getD carried

/-- Prenos bonusu nic neztrati: odvody snizene o nevyporadany zbytek jsou zalohy bez bonusu. -/
theorem advance_payments_total (carried : Int) (rows : List (Int × Int)) :
    ((advancePayments carried rows).map (·.paid)).sum - bonusLeft carried rows =
      (rows.map (·.1)).sum - (rows.map (·.2)).sum - carried := by
  induction rows generalizing carried with
  | nil => simp [advancePayments, bonusLeft]
  | cons r rs ih =>
    have tail : bonusLeft carried (r :: rs) = bonusLeft (pos (-(r.1 - r.2 - carried))) rs := by
      cases rs <;> simp [bonusLeft, advancePayments, List.getLast?_cons]
    have := ih (pos (-(r.1 - r.2 - carried)))
    simp only [tail, advancePayments, List.map_cons, List.sum_cons]
    unfold pos at *
    omega

/-- Mzda za leden 2026: zalohy do patku 20. unora, srazka do 31. brezna. Za cervenec 2026 je 20. srpen ctvrtek.
Zaloha za leden 2027 pripada na pondeli 22. unora. -/
theorem wage_tax_due :
    [ymd (wageAdvanceDue 2026 1).last, ymd (wageWithholdingDue 2026 1).last, ymd (wageAdvanceDue 2026 7).last,
     ymd (wageAdvanceDue 2027 1).last, ymd (wageWithholdingDue 2026 12).last] =
    [(2026, 2, 20), (2026, 3, 31), (2026, 8, 20), (2027, 2, 22), (2027, 3, 1)] := by decide +kernel

end CzLaw.Zdp.Mzdy
