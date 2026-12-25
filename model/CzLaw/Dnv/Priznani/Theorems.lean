import CzLaw.Dnv.Priznani.Model

/-! Vlastnosti podani a plateb dane z nemovitych veci. -/

namespace CzLaw.Dnv.Priznani

open CzLaw.DanovyRad.Deadlines
open Std.Time

/-- § 13a odst. 1: beze zmeny se priznani nepodava. -/
theorem nothing_iff (c : Changes) : filing c = .nothing ↔ (c.acquired || c.altered || c.lost) = false := by
  obtain ⟨a, b, l, k⟩ := c
  revert a b l k
  decide

/-- § 13a odst. 9: oznameni staci, jen kdyz poplatnik u spravce dane o vsechny nemovitosti prisel. -/
theorem notice_iff (c : Changes) :
    filing c = .notice ↔ c.lost = true ∧ c.acquired = false ∧ c.altered = false ∧ c.kept = false := by
  obtain ⟨a, b, l, k⟩ := c
  revert a b l k
  decide

/-- § 15 odst. 1 a 2: splatky daji celou dan a lisi se nejvyse o korunu. -/
theorem payments_sum (year tax : Int) (farming : Bool) (filed : Deadline) (h : collectedFrom ≤ tax) :
    ((payments year tax farming filed).map (·.2)).sum = tax := by
  simp only [payments, collectedFrom, singleLimit] at *
  rw [ite_eq_right (by omega)]
  split
  · simp
  · cases farming <;> simp only [Bool.false_eq_true, ite_false, ite_true] <;> (split <;> rename_i h1 <;> simp <;> omega)

theorem instalments_close (tax : Int) : (tax + 1) / 2 - tax / 2 = 0 ∨ (tax + 1) / 2 - tax / 2 = 1 := by omega

/-- § 13a odst. 1 a § 33 odst. 4 danoveho radu: lhuty v letech 2025 az 2027. -/
theorem filing_days :
    [2025, 2026, 2027].map (fun y => ymd (filingDay y).last) = [(2025, 1, 31), (2026, 2, 2), (2027, 2, 1)] := by decide +kernel

/-- § 15 odst. 1: splatnost v letech 2025 az 2027. -/
theorem due_days :
    [2025, 2026, 2027].map (fun y => (payments y 5001 false (filingDay y)).map fun p => (ymd p.1.last, p.2)) =
      [[((2025, 6, 2), 2501), ((2025, 12, 1), 2500)], [((2026, 6, 1), 2501), ((2026, 11, 30), 2500)],
       [((2027, 5, 31), 2501), ((2027, 11, 30), 2500)]] := by decide +kernel

/-- § 13a odst. 11 a § 15 odst. 5: vklad zapsany 10. brezna 2027 se prizna do 30. cervna a tehdy je splatna i dan. -/
theorem late_registration :
    ymd (lateFilingDay (dayOf 2027 3 10)).last = (2027, 6, 30) ∧
      (payments 2027 1200 false (lateFilingDay (dayOf 2027 3 10))).map (fun p => (ymd p.1.last, p.2)) =
        [((2027, 6, 30), 1200)] := by decide +kernel

/-- § 13a odst. 1 a 9: vsechny kombinace. Prvni priznani podava jen ten, kdo u spravce dane drive nic nezdanoval. Kdo o vsechno
prisel a zaroven neco nabyl, podava priznani se zmenami. -/
theorem filing_table :
    let row (acquired altered : Bool) := [(false, false), (false, true), (true, false), (true, true)].map fun (lost, kept) =>
      filing { acquired, altered, lost, kept }
    row false false = [.nothing, .nothing, .notice, .change] ∧ row true false = [.first, .change, .change, .change] ∧
    row false true = List.replicate 4 .change ∧ row true true = List.replicate 4 .change := by decide

/-- § 13a odst. 1 a 2: casove omezene osvobozeni se priznava jen v roce po rozhodne udalosti. -/
theorem relief_first_year :
    [2024, 2025, 2026, 2027].map (claimsRelief · 2025 true) = [false, false, true, false] ∧ claimsRelief 2026 2025 false = false := by
  decide

/-- § 15 odst. 1 az 3: do 49 Kc se dan nepredepise, do 5 000 Kc je splatna najednou koncem kvetna i u zemedelce, vyssi se
deli na dve splatky a zemedelec plati prvni az koncem srpna. -/
theorem payment_limits :
    let plan (year tax : Int) (farming : Bool) := (payments year tax farming (filingDay year)).map fun p => (ymd p.1.last, p.2)
    [49, 50, 5000].map (plan 2025 · false) = [[], [((2025, 6, 2), 50)], [((2025, 6, 2), 5000)]] ∧
    plan 2025 5000 true = [((2025, 6, 2), 5000)] ∧
    plan 2027 10001 true = [((2027, 8, 31), 5001), ((2027, 11, 30), 5000)] := by decide +kernel

/-- § 15 odst. 5: splatka, ktera mela byt zaplacena pred koncem prodlouzene lhuty pro priznani, se plati v jeji posledni den.
Po 30. listopadu se tak plati cela dan najednou. -/
theorem payments_after_late_filing :
    let plan (registered : PlainDate) (farming : Bool) :=
      (payments 2027 10001 farming (lateFilingDay registered)).map fun p => (ymd p.1.last, p.2)
    plan (dayOf 2027 6 10) false = [((2027, 9, 30), 5001), ((2027, 11, 30), 5000)] ∧
    plan (dayOf 2027 4 10) true = [((2027, 8, 31), 5001), ((2027, 11, 30), 5000)] ∧
    plan (dayOf 2027 9 10) false = [((2027, 12, 31), 10001)] := by decide +kernel

end CzLaw.Dnv.Priznani
