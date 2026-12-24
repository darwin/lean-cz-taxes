import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.KontrolniHlaseni — udaje o tuzemskych dokladech platce

Platce v kontrolnim hlaseni rozepise plneni, ktera uvadi i v priznani. Zakon urcuje, kdo a za jake obdobi ho podava,
do kdy a jak se opravuje. Rozdeleni na casti a hranici pro samostatny radek urcuji pokyny k tiskopisu.
-/

namespace CzLaw.Dph.KontrolniHlaseni

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- § 101c: povinnost zaklada zdanitelne plneni s mistem plneni v tuzemsku, dan priznana prijemcem a odpocet dane,
kterou uplatnil jiny platce. Dovoz, vyvoz, dodani zbozi do jineho clenskeho statu, plneni s mistem mimo tuzemsko, osvobozene plneni, odpocet dane, kterou platce priznal sam,
ani rocni oprava pomerneho odpoctu sem nepatri. Odpocet krateny koeficientem se hlasi cely.
-- MODEL: [vat.statement-scope] bez zvlastniho rezimu pro investicni zlato. -/
def stated (r : Record) : Bool :=
  match r.scope with
  | .domestic | .transferred => true
  | .member | .foreign | .assumed | .acquired => !r.input
  | .imported | .reported | .abroad | .selected | .shipped | .exported | .credited | .exempt | .revision => false

/-- § 101e odst. 1 a 2: pravnicka osoba hlasi za kalendarni mesic, i kdyz priznani podava za ctvrtleti. Fyzicka osoba
hlasi za sve zdanovaci obdobi. -/
def statementPeriod (r : Regime) (legal : Bool) (d : PlainDate) : Period := containing d (!legal && quarterlyAt r d)

/-- § 101e: dvacet pet dnu po konci mesice, u fyzicke osoby lhuta pro priznani. -/
def statementDeadline (p : Period) : Deadline := deadline p

inductive Amendment where
  | corrective | subsequent
  deriving DecidableEq, Repr

/-- § 101f odst. 1 a 2: do konce lhuty nahradi podane hlaseni opravne, pote je nutne nasledne. -/
def amendment (due found : PlainDate) : Amendment := if day found ≤ day due then .corrective else .subsequent

/-- § 101f odst. 2: pet pracovnich dnu ode dne zjisteni. -/
def subsequentDeadline (found : PlainDate) : PlainDate := (List.range 5).foldl (fun d _ => lastDay (d.addDays 1)) found

/-- Casti podle pokynu MFin 25 5564/1. Cast A.3 patri k investicnimu zlatu, ktere model nepocita. -/
inductive Part where
  | a1 | a2 | a4 | a5 | b1 | b2 | b3
  deriving DecidableEq, Repr

/-- Hranice pro samostatny radek v korunach vcetne dane.
-- MODEL: [vat.statement-limit] castku uvadeji pokyny v priloze c. 14 vyhlasky c. 457/2020 Sb., zakon ji nema.
-- Prilohu otevrena data e-Sbirky neobsahuji, proto ji nedoklada citace. -/
def separateLimit : Int := 10000

/-- Rozhoduje cely doklad vcetne dane a v absolutni hodnote. Presne na hranici se jeste uvadi souhrnne. -/
def separate (whole : Rat) : Bool := (separateLimit : Rat) < whole || whole < -(separateLimit : Rat)

/-- Cast hlaseni podle druhu plneni a hodnoty celeho dokladu. Prodej odberateli bez tuzemskeho DIC se uvadi souhrnne
pri jakekoli cene. Plneni v preneseni danove povinnosti, oprava odpoctu z nezaplaceneho nakupu a oprava dane z nezaplaceneho prodeje maji vlastni
radek vzdy. -/
def part (r : Record) (whole : Rat) : Part :=
  if r.scope == .transferred then .a1
  else if r.scope == .assumed then .b1
  else if r.scope.selfAssessed then .a2
  else if r.input then (if r.paper.overdue || separate whole then .b2 else .b3)
  else if (r.paper.overdue || separate whole) && !r.paper.unidentified then .a4 else .a5

/-- Sloupec tiskopisu: zakladni sazba, prvni snizena a do konce roku 2023 druha snizena. -/
def column (rate : Int) : Nat := if rate == standardRate then 1 else if rate == 10 then 3 else 2

/-- Do hlaseni patri prave zaznamy z techto radku priznani. -/
theorem stated_lines (r : Record) : stated r = true ↔ line r ∈ [1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 25, 40, 41] := by
  unfold stated line
  cases r.scope <;> cases r.input <;> by_cases h : r.rate == standardRate <;> simp [h]

/-- At doklady rozdelime podle jakekoli hranice, oba dily daji dohromady radek priznani. Casti A.4 a A.5 se proto
vzdy sectou na radky 1 a 2, casti B.2 a B.3 na radky 40 a 41. -/
theorem split_total (f : Record → Bool) (rs : List Record) (n : Nat) :
    (lineAmount (rs.filter f) n).base + (lineAmount (rs.filter (!f ·)) n).base = (lineAmount rs n).base ∧
      (lineAmount (rs.filter f) n).tax + (lineAmount (rs.filter (!f ·)) n).tax = (lineAmount rs n).tax := by
  induction rs with
  | nil => simp [lineAmount, Tuzemsko.sum, Rat.add_zero]
  | cons r rs ih =>
    simp only [lineAmount, Tuzemsko.sum] at ih ⊢
    cases hf : f r <;> cases hn : line r == n <;> simp_all <;> grind

/-- Zaznamy mimo hlaseni nemeni zadny radek, ktery hlaseni opisuje. -/
theorem stated_total (rs : List Record) (n : Nat) (h : n ∈ [1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 25, 40, 41]) :
    lineAmount (rs.filter stated) n = lineAmount rs n := by
  have same : (rs.filter stated).filter (line · == n) = rs.filter (line · == n) := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro r _
    by_cases hl : line r = n
    · have := (stated_lines r).2 (hl ▸ h)
      simp [hl, this]
    · simp [hl]
  simp only [lineAmount, same]

/-- Oprava kvuli nezaplacenemu dokladu ma vlastni radek pri jakekoli cene. Souhrnne se uvede jen u odberatele bez DIC. -/
theorem overdue_row (r : Record) (whole : Rat) (domestic : r.scope = .domestic) (h : r.paper.overdue = true) :
    part r whole = if r.input then .b2 else if r.paper.unidentified then .a5 else .a4 := by
  simp only [part, domestic, h, Scope.selfAssessed]
  cases r.input <;> cases r.paper.unidentified <;> simp

/-- Fyzicka osoba podava hlaseni i priznani za totez obdobi. -/
theorem natural_period (r : Regime) (d : PlainDate) : statementPeriod r false d = containing d (quarterlyAt r d) := by
  simp [statementPeriod]

/-- Ctvrtletni platce v kvetnu 2026. Clovek podava hlaseni za cele ctvrtleti do 27. cervence, firma za kveten
do 25. cervna. -/
theorem period_examples :
    let r : Regime := { year := 2026, quarterly := true }
    [false, true].map (fun legal =>
      let p := statementPeriod r legal (dayOf 2026 5 12)
      (ymd p.start, ymd p.finish, ymd (statementDeadline p).last)) =
    [((2026, 4, 1), (2026, 6, 30), (2026, 7, 27)), ((2026, 5, 1), (2026, 5, 31), (2026, 6, 25))] := by decide +kernel

/-- Presne 10 000 Kc jeste samostatny radek nema. Zaporny doklad se posuzuje bez znamenka. -/
theorem limit_examples :
    [10000, 1000001/100, -3630, -10000, -15730].map separate = [false, true, false, false, true] := by decide +kernel

/-- Chyba v lednovem hlaseni za rok 2026. K 25. unoru jeste staci opravne, 26. unora uz je nutne nasledne
do pateho pracovniho dne. Velikonocni patek a pondeli 2026 se do nich nepocitaji. -/
theorem amendment_examples :
    let due := (statementDeadline (containing (dayOf 2026 1 10) false)).last
    ymd due = (2026, 2, 25) ∧
      [(2, 25), (2, 26)].map (fun ((m : Month.Ordinal), d) => amendment due (dayOf 2026 m d)) = [.corrective, .subsequent] ∧
      [(2, 26), (4, 1)].map (fun ((m : Month.Ordinal), d) => ymd (subsequentDeadline (dayOf 2026 m d))) =
        [(2026, 3, 5), (2026, 4, 10)] := by decide +kernel

attribute [law_rule] stated statementPeriod statementDeadline amendment subsequentDeadline

end CzLaw.Dph.KontrolniHlaseni
