import CzLaw.Zdp.Mzdy.Remittance

/-! Dve cteni § 35d odst. 5 od roku 2027 (doc/otazky.md, otazka 21): snizuje mesicni bonus i odvod samostatne zalohy? -/

namespace CzViews.Zdp.Mzdy.BonusRemittance
open CzLaw (pos)
open CzLaw.Zdp.Mzdy

/-- Zalohy srazene za jeden mesic a vyplacene bonusy. -/
structure Month where
  ordinary : Int
  /-- Zaloha ze samostatneho zakladu podle § 6 odst. 4. -/
  separate : Int
  bonus : Int

/-- Mesicni odvody, kdyz bonus snizuje uhrn vsech zaloh. Tak pocita model. -/
def joint (carried : Int) (ms : List Month) : List Int :=
  (advancePayments carried (ms.map fun m => (m.ordinary + m.separate, m.bonus))).map (·.paid)

/-- Odvody beznych zaloh, kdyz je bonus snizuje jen je. -/
def ordinaryOnly (carried : Int) (ms : List Month) : List AdvancePayment :=
  advancePayments carried (ms.map fun m => (m.ordinary, m.bonus))

/-- Mesicni odvody, kdyz se samostatna zaloha odvadi vzdy cela. -/
def apart (carried : Int) (ms : List Month) : List Int :=
  List.zipWith (fun r m => r.paid + m.separate) (ordinaryOnly carried ms) ms

/-- **Cteni se lisi prave tehdy, kdyz v nektery mesic bezne zalohy na bonusy nestaci a firma pritom srazi samostatnou zalohu.** -/
theorem equal_iff (carried : Int) (ms : List Month) (h : ∀ m ∈ ms, 0 ≤ m.separate) :
    joint carried ms = apart carried ms ↔ ∀ x ∈ (ordinaryOnly carried ms).zip ms, x.1.left = 0 ∨ x.2.separate = 0 := by
  induction ms generalizing carried with
  | nil => simp [joint, apart, ordinaryOnly, advancePayments]
  | cons m ms ih =>
    have hm := h m (by simp)
    have next := ih (pos (-(m.ordinary - m.bonus - carried))) fun x hx => h x (by simp [hx])
    simp only [joint, apart, ordinaryOnly, advancePayments, List.map_cons, List.zipWith_cons_cons, List.zip_cons_cons,
      List.cons.injEq, List.mem_cons, forall_eq_or_imp] at next ⊢
    by_cases same : pos (-(m.ordinary - m.bonus - carried)) = 0 ∨ m.separate = 0
    · have carry : pos (-(m.ordinary + m.separate - m.bonus - carried)) = pos (-(m.ordinary - m.bonus - carried)) := by
        unfold pos at *; omega
      have head : pos (m.ordinary + m.separate - m.bonus - carried) = pos (m.ordinary - m.bonus - carried) + m.separate := by
        unfold pos at *; omega
      rw [carry]
      exact ⟨fun e => ⟨same, next.mp e.2⟩, fun e => ⟨head, next.mpr e.2⟩⟩
    · constructor
      · intro e
        have := e.1
        unfold pos at *; omega
      · exact fun e => absurd e.1 same

/-- Kdyz se samostatna zaloha odvadi cela, prevadi se do dalsich mesicu aspon tolik bonusu jako podle modelu. -/
theorem carry_le (carried carried' : Int) (ms : List Month) (h : ∀ m ∈ ms, 0 ≤ m.separate) (hc : carried ≤ carried') :
    bonusLeft carried (ms.map fun m => (m.ordinary + m.separate, m.bonus)) ≤
      bonusLeft carried' (ms.map fun m => (m.ordinary, m.bonus)) := by
  induction ms generalizing carried carried' with
  | nil => simpa [bonusLeft, advancePayments] using hc
  | cons m ms ih =>
    have hm := h m (by simp)
    have next := ih (pos (-(m.ordinary + m.separate - m.bonus - carried))) (pos (-(m.ordinary - m.bonus - carried')))
      (fun x hx => h x (by simp [hx])) (by unfold pos; omega)
    cases ms <;> simp_all [bonusLeft, advancePayments, List.getLast?_cons]

private theorem apart_sum (carried : Int) (ms : List Month) :
    (apart carried ms).sum = ((ordinaryOnly carried ms).map (·.paid)).sum + (ms.map (·.separate)).sum := by
  induction ms generalizing carried with
  | nil => simp [apart, ordinaryOnly, advancePayments]
  | cons m ms ih =>
    have := ih (pos (-(m.ordinary - m.bonus - carried)))
    simp only [apart, ordinaryOnly, advancePayments, List.map_cons, List.zipWith_cons_cons, List.sum_cons] at this ⊢
    omega

private theorem advances_sum (ms : List Month) :
    (ms.map fun m => m.ordinary + m.separate).sum = (ms.map (·.ordinary)).sum + (ms.map (·.separate)).sum := by
  induction ms with
  | nil => simp
  | cons m ms ih => simp only [List.map_cons, List.sum_cons, ih]; omega

/-- **Za celou radu mesicu se odvody lisi presne o bonus, ktery se navic prevadi dal.** -/
theorem total_difference (carried : Int) (ms : List Month) :
    (apart carried ms).sum - (joint carried ms).sum =
      bonusLeft carried (ms.map fun m => (m.ordinary, m.bonus)) -
        bonusLeft carried (ms.map fun m => (m.ordinary + m.separate, m.bonus)) := by
  have one := advance_payments_total carried (ms.map fun m => (m.ordinary + m.separate, m.bonus))
  have two := advance_payments_total carried (ms.map fun m => (m.ordinary, m.bonus))
  have three := advances_sum ms
  rw [apart_sum]
  simp only [joint, ordinaryOnly, List.map_map, Function.comp_def] at *
  omega

/-- Leden: zaloha 100 Kc, samostatna 50 Kc a bonus 200 Kc. V unoru je zaloha 300 Kc. Podle modelu firma odvede 0 a 250 Kc,
podle druheho cteni 50 a 200 Kc. Uhrn je stejny, protoze unor bonus pokryje. -/
theorem january_february : let ms : List Month := [⟨100, 50, 200⟩, ⟨300, 0, 0⟩]
    joint 0 ms = [0, 250] ∧ apart 0 ms = [50, 200] := by decide +kernel

end CzViews.Zdp.Mzdy.BonusRemittance
