import CzLaw.SocialniPojistne.Zamestnanec.Remittance
import CzLaw.Zdp.Mzdy.Remittance
import CzLaw.ZdravotniPojistne.Zamestnanec.Remittance

/-!
# CzLaw.Zdp.Mzdy.Cost — naklad firmy na mzdy a platby, na ktere se rozdeli

Naklad se scita z hodnoty prace a povinnosti firmy, platby ze srazek, bonusu a odvodu podle prijemcu.
Obe strany se pocitaji ruznou cestou, jejich rovnost proto hlida, ze zadna koruna nechybi ani se neplati dvakrat.
Zakonne pojisteni odpovednosti stoji mimo, firma ho plati ctvrtletne z uhrnu a zadnemu mesici nepatri.
-/

namespace CzLaw.Zdp.Mzdy

open Dpfo
open SocialniPojistne.Zamestnanec (RemittedWage remittance employerPremium employerDiscount)
open ZdravotniPojistne.Zamestnanec (remittances remittances_total)

/-- Naklad firmy na mzdy za jeden mesic. -/
structure MonthCost where
  value : Int
  social : Int
  discount : Int
  health : Int
  savings : Int

def MonthCost.total (c : MonthCost) : Int := c.value + c.social + c.health + c.savings

/-- Socialni pojistne firmy i jeji sleva se pocitaji jednou z uhrnu za vsechny zamestnance (viz `remittance`), zdravotni
pojistne se scita po zamestnancich. -/
def monthCost (p : Params) (rows : List Insurance) : MonthCost :=
  let discount := employerDiscount (rows.map (·.employerDiscountBase))
  ⟨(rows.map (·.value)).sum, employerPremium p.year (rows.map (·.bases)) - discount, discount,
    (rows.map (·.health.employer)).sum, (rows.map (·.savingsDue)).sum⟩

/-- Vyplata jednoho zamestnance za mesic a pojistovna, u ktere je pojisten. -/
structure PaidWage (α : Type) where
  insurance : Insurance
  tax : WageTax
  insurer : α

/-- Penize, ktere zamestnanec dostane. -/
def PaidWage.net (s : PaidWage α) : Int :=
  s.insurance.cash - s.insurance.employee - s.tax.advance + s.tax.bonus - s.tax.separate

/-- Plneni, ktere zamestnanec dostane jinak nez v penezich. -/
def PaidWage.inKind (s : PaidWage α) : Int := s.insurance.value - s.insurance.cash

/-- Podklady pro socialni pojistne pred slevami. -/
def Insurance.remitted (i : Insurance) : RemittedWage :=
  ⟨i.bases, i.employeeSocial + i.employeeDiscount, i.employeeDiscount, i.employerDiscountBase⟩

/-- Platby firmy za mzdy jednoho mesice podle prijemcu. -/
structure MonthPayments (α : Type) where
  social : SocialniPojistne.Zamestnanec.Remittance
  health : List (ZdravotniPojistne.Zamestnanec.Remittance α)
  advance : AdvancePayment
  withholding : Int
  savings : Int

def MonthPayments.total (m : MonthPayments α) : Int :=
  m.social.amount + (m.health.map (·.amount)).sum + m.advance.paid + m.withholding + m.savings

/-- Zalohy a bonusy jednotlivych mesicu. -/
def taxFlow (p : Params) (months : List (List (PaidWage α))) : List (Int × Int) :=
  months.map fun rows => (monthlyAdvances p (rows.map (·.tax)), (rows.map (·.tax.bonus)).sum)

/-- Platby za jeden mesic, ve kterem se zalohy odvedou podle `advance`. -/
def monthPayments [BEq α] (p : Params) (rows : List (PaidWage α)) (advance : AdvancePayment) : MonthPayments α :=
  ⟨remittance p (rows.map (·.insurance.remitted)), remittances (rows.map fun s => (s.insurer, s.insurance.health)), advance,
    monthlyWithholding p (rows.map (·.tax)), (rows.map (·.insurance.savingsDue)).sum⟩

/-- Platby po mesicich. Bonus, na ktery zalohy nestaci, prechazi do dalsich mesicu. -/
def wagePayments [BEq α] (p : Params) (months : List (List (PaidWage α))) : List (MonthPayments α) :=
  months.zipWith (monthPayments p) (advancePayments 0 (taxFlow p months))

private theorem sum_add (f g : β → Int) (rows : List β) :
    (rows.map fun x => f x + g x).sum = (rows.map f).sum + (rows.map g).sum := by
  induction rows with
  | nil => rfl
  | cons r rs ih => simp only [List.map_cons, List.sum_cons, ih]; omega

private theorem sum_sub (f g : β → Int) (rows : List β) :
    (rows.map fun x => f x - g x).sum = (rows.map f).sum - (rows.map g).sum := by
  induction rows with
  | nil => rfl
  | cons r rs ih => simp only [List.map_cons, List.sum_cons, ih]; omega

/-- Jeden mesic pri libovolnem odvodu zaloh. -/
private theorem month_split [BEq α] (p : Params) (rows : List (PaidWage α)) (advance : AdvancePayment) :
    (monthCost p (rows.map (·.insurance))).total + advance.paid =
      (rows.map (·.net)).sum + (rows.map (·.inKind)).sum + (monthPayments p rows advance).total +
        (monthlyAdvances p (rows.map (·.tax)) - (rows.map (·.tax.bonus)).sum) := by
  have tax := monthly_tax_total p (rows.map (·.tax))
  simp only [monthPayments, MonthPayments.total, remittances_total]
  simp only [monthCost, MonthCost.total, remittance, SocialniPojistne.Zamestnanec.Remittance.amount,
    SocialniPojistne.Zamestnanec.Remittance.companyPart, SocialniPojistne.Zamestnanec.Remittance.employeePart,
    PaidWage.net, PaidWage.inKind, Insurance.remitted, Insurance.employee, List.map_map, Function.comp_def, sum_add, sum_sub] at *
  omega

private theorem months_split [BEq α] (p : Params) (months : List (List (PaidWage α))) (advances : List AdvancePayment)
    (h : advances.length = months.length) :
    (months.map fun rows => (monthCost p (rows.map (·.insurance))).total).sum + (advances.map (·.paid)).sum =
      (months.map fun rows => (rows.map (·.net)).sum).sum + (months.map fun rows => (rows.map (·.inKind)).sum).sum +
      (months.zipWith (fun rows advance => (monthPayments p rows advance).total) advances).sum +
      (((taxFlow p months).map (·.1)).sum - ((taxFlow p months).map (·.2)).sum) := by
  induction months generalizing advances with
  | nil => cases advances <;> simp_all [taxFlow]
  | cons rows rest ih => cases advances with
    | nil => simp at h
    | cons a as =>
      have tail := ih as (by simpa using h)
      have here := month_split p rows a
      simp only [taxFlow, List.zipWith_cons_cons, List.map_cons, List.sum_cons] at tail ⊢
      omega

private theorem advances_length (carried : Int) (rows : List (Int × Int)) :
    (advancePayments carried rows).length = rows.length := by
  induction rows generalizing carried with
  | nil => rfl
  | cons r rs ih => simp [advancePayments, ih]

/-- Naklad firmy na mzdy se cely rozdeli na ciste vyplaty, nepenezni plneni a platby uradum, pojistovnam a penzijnim
spolecnostem. Bonus, ktery zalohy do konce rady nepokryly, zaplatila firma navic a ma ho dostat zpet. -/
theorem wage_cost_paid [BEq α] (p : Params) (months : List (List (PaidWage α))) :
    (months.map fun rows => (monthCost p (rows.map (·.insurance))).total).sum + bonusLeft 0 (taxFlow p months) =
      (months.map fun rows => (rows.map (·.net)).sum).sum + (months.map fun rows => (rows.map (·.inKind)).sum).sum +
      ((wagePayments p months).map (·.total)).sum := by
  have advances := advance_payments_total 0 (taxFlow p months)
  have all := months_split p months (advancePayments 0 (taxFlow p months)) (by simp [advances_length, taxFlow])
  simp only [wagePayments, List.map_zipWith]
  omega

end CzLaw.Zdp.Mzdy
