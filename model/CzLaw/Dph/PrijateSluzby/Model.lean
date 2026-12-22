import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.PrijateSluzby — sluzby od osoby neusazene v tuzemsku

Osoba povinna k dani se sidlem v tuzemsku prijme sluzbu s mistem plneni podle § 9 odst. 1. Dan z ni prizna sama,
jako platce, nebo jako identifikovana osoba, kterou se tim muze teprve stat. Odpocet ma jen platce.
-/

namespace CzLaw.Dph.PrijateSluzby

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- Prijata sluzba. Urcitost znamena, ze v den uplaty byla znama sluzba, sazba i misto plneni.
-- MODEL: [vat.received] jedina uplata za celou sluzbu. Sluzba trva nejdele dvanact mesicu, neni osvobozena
-- a misto plneni ma podle § 9 odst. 1 v tuzemsku. Tyto skutecnosti doklada vstup. -/
structure Service where
  supply : PlainDate
  paid : Option PlainDate := none
  certain : Bool := false

/-- § 24 odst. 3 a § 20a odst. 3: uplata pred poskytnutim sluzby zname dostatecne urcite. -/
def prepaid (s : Service) : Option PlainDate :=
  s.paid.filter fun p => s.certain && day p < day s.supply

/-- § 6h: den, ke kteremu sluzba zaklada postaveni identifikovane osoby. Do konce roku 2024 den prijeti,
pote drivejsi z prijeti a uplaty, ze ktere vznikla povinnost priznat dan. Uplata neregistrovane osoby
z roku 2024 tuto povinnost nezalozila, proto u ni zustava den prijeti. -/
def statusDay (s : Service) : PlainDate :=
  ((prepaid s).filter (·.year.toInt ≥ 2025)).getD s.supply

/-- § 6h, § 6l a § 107 odst. 4: prvni den identifikovane osoby podle predchozi registrace nebo prijatych sluzeb.
Sluzba prijata uz jako platce toto postaveni nezaklada.
-- MODEL: [vat.identified] bez zruseni registrace a clenstvi ve skupine. Predchozi registraci doklada vstup. -/
def identifiedFrom (payer registered : Option PlainDate) (services : List Service) : Option PlainDate :=
  services.foldr (fun s known => if active payer (statusDay s) then known else firstDate (some (statusDay s)) known)
    registered

/-- § 108 odst. 3 pism. a) bod 1: dan priznava platce nebo identifikovana osoba. -/
def liable (payer identified : Option PlainDate) (d : PlainDate) : Bool :=
  active payer d || active identified d

/-- § 24 odst. 1 az 3: den vzniku povinnosti priznat dan. Uplata predem rozhoduje jen u toho, kdo v jeji den dan
priznava, jinak den poskytnuti sluzby. Na dni vystaveni dokladu nezalezi. -/
def taxDay (payer identified : Option PlainDate) (s : Service) : PlainDate :=
  ((prepaid s).filter (liable payer identified)).getD s.supply

/-- § 97: patnact dnu ode dne, ve kterem se osoba stala identifikovanou, s posunem na pracovni den. -/
def registrationDeadline (start : PlainDate) : Deadline := .of (start.addDays 15)

/-- § 73 odst. 1 pism. b), odst. 2 a 3: odpocet dane, kterou platce sam priznal. Doklad lze nahradit jinym
dukazem a po uplynuti lhuty narok trva, protoze platci vznikla povinnost dan priznat. -/
def claimable (p : Period) (taxed : PlainDate) (submitted : Option PlainDate) : Bool :=
  day taxed ≤ day p.finish && submitted.all (day p.finish < day ·)

/-- § 99, § 101 odst. 1 pism. b) a odst. 5 a § 107 odst. 4: obdobim identifikovane osoby je mesic a priznani podava
jen za mesic, ve kterem ji vznikla povinnost priznat dan.
-- MODEL: [vat.two-roles] stane-li se behem mesice platcem, vedeme dan identifikovane osoby v samostatnem priznani
-- za dny pred platcovstvim. Lhuta bezi od konce celeho mesice. -/
def identifiedPeriods (year : Int) (payer : Option PlainDate) (taxed : List PlainDate) : List Period :=
  (List.range 12).filterMap fun m => do
    let month := containing (monthDay year (m + 1) 1) false
    guard (taxed.any fun d => month.contains d && !active payer d)
    let finish := match payer with
      | some p => if month.contains p then p.addDays (-1) else month.finish
      | none => month.finish
    return { month with finish }

theorem active_mono (start : Option PlainDate) {a b : PlainDate} (h : day a ≤ day b)
    (ha : active start a = true) : active start b = true := by
  cases start with
  | none => simp [active] at ha
  | some x => simp only [active, Option.any_some, decide_eq_true_eq] at ha ⊢; omega

theorem status_before_supply (s : Service) : day (statusDay s) ≤ day s.supply := by
  unfold statusDay prepaid
  cases s.paid with
  | none => simp
  | some p =>
    by_cases h : (s.certain && decide (day p < day s.supply)) = true
    · by_cases y : p.year.toInt ≥ 2025
      · simp only [Bool.and_eq_true, decide_eq_true_eq] at h
        simp [Option.filter, h, y]; omega
      · simp [Option.filter, h, y]
    · simp [Option.filter, h]

theorem firstDate_left (a : PlainDate) (b : Option PlainDate) (d : PlainDate) (h : day a ≤ day d) :
    active (firstDate (some a) b) d = true := by
  cases b with
  | none => simpa [firstDate, active] using h
  | some x => simp only [firstDate, active, earlier, Option.any_some, decide_eq_true_eq]; split <;> omega

theorem firstDate_right (a : PlainDate) (b : Option PlainDate) (d : PlainDate) (h : active b d = true) :
    active (firstDate (some a) b) d = true := by
  cases b with
  | none => simp [active] at h
  | some x =>
    simp only [firstDate, active, earlier, Option.any_some, decide_eq_true_eq] at h ⊢; split <;> omega

/-- Dan z prijate sluzby ma vzdy koho zatizit. V den vzniku povinnosti je prijemce platcem nebo
identifikovanou osobou, at ma jakekoli dalsi sluzby, uplaty predem i predchozi registraci. -/
theorem always_liable (payer registered : Option PlainDate) (services : List Service) (s : Service)
    (h : s ∈ services) :
    let start := identifiedFrom payer registered services
    liable payer start (taxDay payer start s) = true := by
  intro start
  have atSupply : liable payer start s.supply = true := by
    unfold liable
    by_cases p : active payer (statusDay s) = true
    · simp [active_mono payer (status_before_supply s) p]
    · have own : active start (statusDay s) = true := by
        simp only [start]
        clear start
        induction services with
        | nil => cases h
        | cons x xs ih =>
          simp only [identifiedFrom, List.foldr_cons]
          cases h with
          | head =>
            rw [ite_eq_right p]
            exact firstDate_left _ _ _ (Int.le_refl _)
          | tail _ hx =>
            split
            · exact ih hx
            · exact firstDate_right _ _ _ (ih hx)
      simp [active_mono start (status_before_supply s) own]
  unfold taxDay
  cases hp : (prepaid s).filter (liable payer start) with
  | none => simpa using atSupply
  | some d => simpa using (Option.filter_eq_some_iff.mp hp).2

/-- Platce s plnym narokem odecte prave tu dan, kterou priznal, a jeho vlastni dan se nezmeni. -/
theorem neutral (payer : Option PlainDate) (d : PlainDate) (tax : Rat) (h : active payer d = true) :
    tax - entitlement payer d true tax tax = 0 := by
  simp only [entitlement, h, Bool.and_self, ite_true]
  grind

/-- Identifikovana osoba odpocet nema, cela priznana dan je jejim vydajem. -/
theorem no_deduction (payer : Option PlainDate) (d : PlainDate) (eligible : Bool) (tax charged : Rat)
    (h : active payer d = false) : entitlement payer d eligible tax charged = 0 := by
  simp [entitlement, h]

/-- Uplata 20. prosince za sluzbu z 10. ledna. V prosinci 2025 z ni neplatce uz priznava dan. O rok drive uplata
postaveni identifikovane osoby nezalozila, a dan proto vznika az poskytnutim sluzby v lednu 2025. -/
theorem prepayment_examples :
    [2024, 2025].map (fun y =>
      let s : Service := ⟨dayOf (y + 1) 1 10, some (dayOf y 12 20), true⟩
      let start := identifiedFrom none none [s]
      (start.map ymd, ymd (taxDay none start s), start.map (ymd <| registrationDeadline · |>.last))) =
    [(some (2025, 1, 10), (2025, 1, 10), some (2025, 1, 27)),
     (some (2025, 12, 20), (2025, 12, 20), some (2026, 1, 5))] := by decide +kernel

/-- Platce od 15. kvetna. Dan ze sluzby z 10. kvetna patri identifikovane osobe za dny pred platcovstvim,
ze sluzby z 20. kvetna uz platci. Samotna pozdejsi sluzba by identifikovanou osobu nezalozila. -/
theorem role_examples :
    let payer := some (dayOf 2026 5 15)
    let early : Service := ⟨dayOf 2026 5 10, none, false⟩
    let late : Service := ⟨dayOf 2026 5 20, none, false⟩
    (identifiedPeriods 2026 payer [early.supply, late.supply]).map
        (fun p => (ymd p.start, ymd p.finish)) = [((2026, 5, 1), (2026, 5, 14))] ∧
      identifiedFrom payer none [late] = none := by decide +kernel

attribute [law_rule] prepaid statusDay identifiedFrom liable taxDay registrationDeadline claimable identifiedPeriods

end CzLaw.Dph.PrijateSluzby
