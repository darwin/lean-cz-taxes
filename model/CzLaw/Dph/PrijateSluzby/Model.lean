import CzLaw.Dph.MistoPlneni.Model
import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.PrijateSluzby — sluzby od osoby neusazene v tuzemsku

Osoba povinna k dani se sidlem v tuzemsku prijme sluzbu s mistem plneni v tuzemsku. Dan z ni prizna sama,
jako platce, nebo jako identifikovana osoba, kterou se tim muze teprve stat. Odpocet ma jen platce.
Rozdeleni sluzby na uplaty predem, konce roku a doplatek pouziva i modul poskytnutych sluzeb.
-/

namespace CzLaw.Dph.PrijateSluzby

open Std.Time DanovyRad.Deadlines Tuzemsko MistoPlneni

/-- Kdo sluzbu poskytl. U osoby neusazene v tuzemsku rozlisujeme, zda je registrovana k dani v jinem
clenskem state, protoze priznani pro ni ma jine radky. -/
inductive Supplier where
  | domestic | registered | unestablished
  deriving DecidableEq, Repr

/-- § 100 a § 101: radky 5 a 6 ma jen sluzba podle § 9 odst. 1 od osoby registrovane v jinem clenskem state. -/
def scope (supplier : Supplier) (rule : Rule) : Scope :=
  match supplier with
  | .domestic => .domestic
  | .registered => if rule == .recipient then .member else .foreign
  | .unestablished => .foreign

/-- Cast ceny k jednomu dni. Hodnota je v mene dokladu, kurz v korunach za jednotku. -/
structure Step where
  date : PlainDate
  value : Rat
  rate : Int := 0
  exchange : Rat := 1
  /-- Evidencni cislo danoveho dokladu. -/
  number : Option String := none
  deriving Repr

/-- § 4 odst. 8, § 37, § 39 a § 40: zaklad v korunach a dan z nej. Sluzba bez ceske dane ma sazbu nula. -/
def Step.amount (s : Step) : Amount := invoiced false (price s.rate false (cents (s.value * s.exchange)) 0 0)

/-- § 4 odst. 8: kurz platny ke dni vzniku povinnosti. Posledni kurz se vyhlasuje v pracovni den, u svatku
prijmeme i pozdejsi kurz Evropske centralni banky.
-- MODEL: [vat.exchange] kurz doklada vstup. Vyhlasenou hodnotu neoverujeme, kontrolujeme jen jeji den. Kurz jineho dne
-- podle vnitrniho predpisu nebo mesicni kurz ostatnich men musi vstup vyslovne potvrdit. -/
def validQuote (event quoted : PlainDate) (internal : Bool) : Bool :=
  let working := ((List.range 10).map fun n => event.addDays (-(Day.Offset.ofNat n))).find? isWorkingDay |>.getD event
  day quoted ≤ day event && (internal || day working ≤ day quoted)

/-- Sluzba s cenou bez ceske dane. Uplaty predem jsou jen ty, u kterych byla znama sluzba, sazba i misto plneni,
rocni casti pripadaji na konec kalendarniho roku.
-- MODEL: [vat.received] sluzba neni osvobozena a misto plneni i cenu dolozi vstup. Vyssi uplaty predem nez cena
-- vypocet odmitne, vracenou cast zapisuje oprava. -/
structure Service extends Step where
  advances : List Step := []
  yearly : List Step := []

/-- § 24 odst. 3, § 24a odst. 3 a § 20a odst. 3: uplata pred uskutecnenim sluzby zname dostatecne urcite. -/
def prepaid (supply paid : PlainDate) (certain : Bool) : Bool := certain && day paid < day supply

/-- § 24 odst. 2 a § 24a odst. 2: sluzba podle § 9 odst. 1 se uskutecni dnem poskytnuti, ostatni podle § 21,
tedy uz drivejsim vystavenim dokladu. U vlastni sluzby plati prvni cast jen pro souhrnne hlaseni. -/
def completionDay (byRecipient : Bool) (delivery : PlainDate) (invoice : Option PlainDate) : PlainDate :=
  if byRecipient then delivery else taxPoint .service delivery invoice none

/-- § 24 odst. 4 a § 24a odst. 4: konce roku, ke kterym se povazuje za uskutecnenou sluzba delsi nez dvanact mesicu.
Od roku 2025 az rok po zahajeni a jen rok bez zdanene uplaty. Drive kazdy rok, dokud zadna zdanena uplata neprisla.
-- MODEL: [vat.yearly] zneni do konce roku 2024 posuzujeme k poslednimu dni kazdeho roku podle uplat do tohoto dne. -/
def yearEnds (start supply : PlainDate) (paid : List PlainDate) : List PlainDate :=
  if day supply < day (start.addMonthsClip 12) then [] else
  (List.range (supply.year.toInt - start.year.toInt).toNat).filterMap fun (n : Nat) => do
    let y := start.year.toInt + (n : Int)
    let finish := dayOf y 12 31
    guard (if y ≤ 2024 then !paid.any (day · ≤ day finish) else 0 < n && !paid.any (·.year.toInt == y))
    return finish

/-- § 6h a § 6i: den, ke kteremu sluzba zaklada postaveni identifikovane osoby. Od roku 2025 i den uplaty predem.
Uplata neregistrovane osoby z roku 2024 tuto povinnost nezalozila, proto u ni zustava den uskutecneni. -/
def statusDay (s : Service) : PlainDate :=
  (((s.advances.map (·.date)).filter (·.year.toInt ≥ 2025)) ++ s.yearly.map (·.date)).foldl earlier s.date

/-- § 6h, § 6i, § 6l a § 107 odst. 4: prvni den identifikovane osoby podle predchozi registrace nebo dnu, ke kterym
toto postaveni zalozila nektera sluzba. Kdo uz je platcem, identifikovanou osobou se nestane.
-- MODEL: [vat.identified] bez zruseni registrace a clenstvi ve skupine. Predchozi registraci doklada vstup. -/
def identifiedFrom (payer registered : Option PlainDate) (days : List PlainDate) : Option PlainDate :=
  days.foldr (fun d known => if active payer d then known else firstDate (some d) known) registered

/-- § 108 odst. 3 pism. a) bod 1: dan priznava platce nebo identifikovana osoba. -/
def liable (payer identified : Option PlainDate) (d : PlainDate) : Bool :=
  active payer d || active identified d

/-- Cim povinnost priznat dan nebo plneni vznikla. -/
inductive Cause where
  | advance | yearEnd | completion
  deriving DecidableEq, Repr

structure Event extends Step where
  cause : Cause
  deriving Repr

/-- § 24 odst. 3 a 4 a § 24a odst. 3 a 4: uplata nejdriv kryje priznanou a dosud nezaplacenou rocni cast (`owed`),
povinnost vznika jen z jejiho zbytku. Uplatu, kterou v jeji den nikdo nepriznava, do teto casti jen zapocteme.
-- MODEL: [vat.yearly-paid] poradi zapocteni zakon vyslovne neuvadi, zbytek ceny by jinak zdanil dvakrat. -/
def dutiable (declares : PlainDate → Bool) (owed : Rat) : List Event → List Event
  | [] => []
  | e :: es =>
    if e.cause != .advance then e :: dutiable declares (owed + e.value) es
    else if declares e.date then
      let covered := if owed ≤ 0 then 0 else min owed e.value
      { e with value := e.value - covered } :: dutiable declares (owed - covered) es
    else dutiable declares (owed - e.value) es

/-- § 24 a § 24a, § 37a odst. 1 a 2: uplata predem rozhoduje jen u toho, kdo ji v jeji den priznava. Zbytek ceny
patri ke dni uskutecneni a pouzije jeho sazbu a kurz. -/
def events (declares : PlainDate → Bool) (s : Service) : List Event :=
  let parts := s.advances.map (fun x => (⟨x, .advance⟩ : Event)) ++ s.yearly.map (fun x => (⟨x, .yearEnd⟩ : Event))
  let before := dutiable declares 0 (sortBy (fun a b => day a.date ≤ day b.date) parts)
  before ++ [⟨{ s.toStep with value := remaining s.value (before.map (·.value)) }, .completion⟩]

/-- § 97: patnact dnu ode dne, ve kterem se osoba stala identifikovanou, s posunem na pracovni den. -/
def registrationDeadline (start : PlainDate) : Deadline := .of (start.addDays 15)

/-- § 73 odst. 1 pism. b), odst. 2 a 3: odpocet dane, kterou platce sam priznal. Doklad lze mimo dovoz nahradit jinym
dukazem a po uplynuti lhuty narok trva, protoze platci vznikla povinnost dan priznat. -/
def claimable (p : Period) (taxed : PlainDate) (submitted : Option PlainDate) : Bool :=
  day taxed ≤ day p.finish && submitted.all (day p.finish < day ·)

/-- § 42 odst. 3 a 6 a § 74 odst. 1, 4 a 6: prijemce opravi priznanou dan ke dni zmeny ceny, protoze opravny doklad
sam nevystavuje. Odpocet snizi v obdobi, kdy se o zmene dozvedel, a zvysi nejdrive s dorucenym dokladem.
-- MODEL: [vat.own-correction] stejne postupuje i identifikovana osoba. Od roku 2025 to § 42 uvadi vyslovne uz jen
-- pro porizeni a dovoz zbozi. -/
def ownCorrection (fact learned receipt : PlainDate) (decrease : Bool) : PlainDate × PlainDate :=
  (fact, if decrease then learned else receipt)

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

theorem earlier_left (a b : PlainDate) : day (earlier a b) ≤ day a := by
  unfold earlier; split <;> omega

theorem earlier_right (a b : PlainDate) : day (earlier a b) ≤ day b := by
  unfold earlier; split <;> omega

theorem foldl_earlier (ds : List PlainDate) (x : PlainDate) :
    day (ds.foldl earlier x) ≤ day x ∧ ∀ d ∈ ds, day (ds.foldl earlier x) ≤ day d := by
  induction ds generalizing x with
  | nil => simp
  | cons a as ih =>
    have h := ih (earlier x a)
    refine ⟨Int.le_trans h.1 (earlier_left x a), ?_⟩
    intro d hd
    cases hd with
    | head => exact Int.le_trans h.1 (earlier_right x a)
    | tail _ hd => exact h.2 d hd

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

theorem identified_active (payer registered : Option PlainDate) (days : List PlainDate) (d : PlainDate)
    (h : d ∈ days) (p : ¬active payer d = true) : active (identifiedFrom payer registered days) d = true := by
  induction days with
  | nil => cases h
  | cons x xs ih =>
    simp only [identifiedFrom, List.foldr_cons]
    cases h with
    | head => rw [ite_eq_right p]; exact firstDate_left _ _ _ (Int.le_refl _)
    | tail _ hx =>
      split
      · exact ih hx
      · exact firstDate_right _ _ _ (ih hx)

/-- Kazda cast s povinnosti vychazi ze zadane uplaty, kterou v jeji den nekdo priznava, nebo z konce roku. -/
theorem dutiable_source (declares : PlainDate → Bool) (owed : Rat) (es : List Event) :
    ∀ e ∈ dutiable declares owed es, ∃ x ∈ es, x.date = e.date ∧ (x.cause = .advance → declares x.date = true) := by
  induction es generalizing owed with
  | nil => simp [dutiable]
  | cons a as ih =>
    intro e he
    unfold dutiable at he
    split at he
    · cases he with
      | head => exact ⟨a, .head _, rfl, fun h => by simp_all⟩
      | tail _ h => obtain ⟨x, hx, p⟩ := ih _ e h; exact ⟨x, .tail _ hx, p⟩
    · split at he
      · cases he with
        | head => exact ⟨a, .head _, rfl, fun _ => ‹_›⟩
        | tail _ h => obtain ⟨x, hx, p⟩ := ih _ e h; exact ⟨x, .tail _ hx, p⟩
      · obtain ⟨x, hx, p⟩ := ih _ e he; exact ⟨x, .tail _ hx, p⟩

/-- Ke kazde sluzbe existuje ten, kdo ji priznava. V den uplaty predem, konce roku i uskutecneni je osoba platcem
nebo identifikovanou osobou, at ma jakekoli dalsi sluzby a predchozi registraci. -/
theorem always_liable (payer registered : Option PlainDate) (days : List PlainDate) (declares : PlainDate → Bool)
    (s : Service) (h : statusDay s ∈ days)
    (own : ∀ d, declares d = true → liable payer (identifiedFrom payer registered days) d = true) :
    ∀ e ∈ events declares s, liable payer (identifiedFrom payer registered days) e.date = true := by
  have after (d : PlainDate) (hd : day (statusDay s) ≤ day d) :
      liable payer (identifiedFrom payer registered days) d = true := by
    unfold liable
    by_cases p : active payer (statusDay s) = true
    · simp [active_mono payer hd p]
    · simp [active_mono _ hd (identified_active payer registered days _ h p)]
  have bound := foldl_earlier
    (((s.advances.map (·.date)).filter (·.year.toInt ≥ 2025)) ++ s.yearly.map (·.date)) s.date
  intro e he
  simp only [events, List.mem_append, List.mem_singleton] at he
  rcases he with he | rfl
  · obtain ⟨x, hx, same, declared⟩ := dutiable_source _ _ _ e he
    rw [mem_sortBy, List.mem_append, List.mem_map, List.mem_map] at hx
    rw [← same]
    rcases hx with ⟨y, _, rfl⟩ | ⟨y, hy, rfl⟩
    · exact own _ (declared rfl)
    · exact after _ (bound.2 _ (List.mem_append_right _ (List.mem_map_of_mem hy)))
  · exact after _ bound.1

/-- Uplaty predem, rocni casti a zbytek daji dohromady prave sjednanou cenu v mene dokladu. -/
theorem events_total (declares : PlainDate → Bool) (s : Service) :
    ((events declares s).map (·.value)).sum = s.value := by
  simp only [events, List.map_append, List.sum_append, List.map_singleton, List.sum_singleton]
  exact once _ _

/-- Cast 60 priznana ke konci roku 2026 a lednova uplata. Ta nejdriv zaplati uz priznanou cast, dan vznikne ze zbytku. -/
theorem yearly_paid_examples :
    [40, 60, 120].map (fun (paid : Rat) =>
      (dutiable (fun _ => true) 0 [⟨{date := dayOf 2026 12 31, value := 60}, .yearEnd⟩,
        ⟨{date := dayOf 2027 1 15, value := paid}, .advance⟩]).map (·.value)) =
    [[60, 0], [60, 0], [60, 60]] := by decide +kernel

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
      let s : Service := { date := dayOf (y + 1) 1 10, value := 100, advances := [{date := dayOf y 12 20, value := 100}] }
      let start := identifiedFrom none none [statusDay s]
      (start.map ymd, ((events (liable none start) s).filter (·.value != 0)).map (ymd ·.date),
        start.map (ymd <| registrationDeadline · |>.last))) =
    [(some (2025, 1, 10), [(2025, 1, 10)], some (2025, 1, 27)),
     (some (2025, 12, 20), [(2025, 12, 20)], some (2026, 1, 5))] := by decide +kernel

/-- Sluzba od cervna 2023 do brezna 2027. Bez uplat vznika dan ke konci let 2023 az 2026, rok zahajeni se do roku 2024
nevynechava. Zdanena uplata v roce 2025 vyradi konec tohoto roku. Dvanact mesicu presne jeste nestaci. -/
theorem year_end_examples :
    let start := dayOf 2023 6 1
    [[], [dayOf 2025 5 5]].map (fun paid => (yearEnds start (dayOf 2027 3 31) paid).map (·.year.toInt)) =
        [[2023, 2024, 2025, 2026], [2023, 2024, 2026]] ∧
      yearEnds start (dayOf 2024 5 31) [] = [] ∧
      (yearEnds (dayOf 2025 6 1) (dayOf 2027 3 31) []).map (·.year.toInt) = [2026] := by decide +kernel

/-- Pro nedeli 17. kvetna 2026 plati patecni kurz. Pondelni jeste ne, ctvrtecni jen podle vnitrniho predpisu. -/
theorem quote_examples :
    let event := dayOf 2026 5 17
    [(14, false), (15, false), (17, false), (18, false), (14, true), (18, true)].map
        (fun (d, own) => validQuote event (dayOf 2026 5 d) own) = [false, true, true, false, true, false] := by
  decide +kernel

/-- Platce od 15. kvetna. Dan ze sluzby z 10. kvetna patri identifikovane osobe za dny pred platcovstvim,
ze sluzby z 20. kvetna uz platci. Samotna pozdejsi sluzba by identifikovanou osobu nezalozila. -/
theorem role_examples :
    let payer := some (dayOf 2026 5 15)
    let early := dayOf 2026 5 10
    let late := dayOf 2026 5 20
    (identifiedPeriods 2026 payer [early, late]).map
        (fun p => (ymd p.start, ymd p.finish)) = [((2026, 5, 1), (2026, 5, 14))] ∧
      identifiedFrom payer none [late] = none := by decide +kernel

/-- § 100 a § 101: radky 5 a 6 patri jen sluzbe podle § 9 odst. 1 od osoby registrovane v jinem clenskem state. -/
theorem scope_examples :
    [(Supplier.registered, Rule.recipient), (.registered, .property), (.unestablished, .recipient), (.domestic, .recipient)].map
      (fun (supplier, rule) => scope supplier rule) = [.member, .foreign, .foreign, .domestic] := by decide

/-- § 4 odst. 8 a § 37: 100 EUR po 25,123 Kc je zaklad 2 512,30 Kc a dan 527,58 Kc. -/
theorem step_amount :
    let amount := Step.amount { date := dayOf 2026 3 5, value := 100, rate := 21, exchange := 25123 / 1000 }
    (amount.base, amount.tax) = (25123 / 10, 52758 / 100) := by decide +kernel

/-- § 24 odst. 2: u sluzby podle § 9 odst. 1 rozhoduje den poskytnuti, u ostatnich i drivejsi doklad. -/
theorem completion_examples :
    [true, false].map (fun byRecipient => ymd (completionDay byRecipient (dayOf 2026 3 5) (some (dayOf 2026 2 20)))) =
      [(2026, 3, 5), (2026, 2, 20)] := by decide +kernel

/-- § 24 odst. 3: povinnost zaklada jen urcita uplata prijata pred dnem uskutecneni. -/
theorem prepaid_examples :
    let supply := dayOf 2026 3 5
    [prepaid supply (dayOf 2026 3 4) true, prepaid supply (dayOf 2026 3 4) false, prepaid supply supply true] =
      [true, false, false] := by decide +kernel

/-- § 24 odst. 4: sluzba od 1. cervna 2023 presne do 1. cervna 2024 uz trva dele nez dvanact mesicu, dan proto vznika
i posledni den roku 2023. -/
theorem year_end_day : (yearEnds (dayOf 2023 6 1) (dayOf 2024 6 1) []).map ymd = [(2023, 12, 31)] := by decide +kernel

/-- Rocni cast 60 a tri lednove uplaty po 40. Prvni ji splati, z druhe se zdani zbytek a treti cela. Uplata, kterou jeste
nikdo nepriznaval, cast jen zmensi a preplatek dalsi uplatu nezvysi. -/
theorem owed_examples :
    let taxed (yearEnd : Rat) (paid : List (PlainDate × Rat)) :=
      (dutiable (fun d => day (dayOf 2027 1 10) ≤ day d) 0 (⟨{ date := dayOf 2026 12 31, value := yearEnd }, .yearEnd⟩ ::
        paid.map fun (date, value) => ⟨{ date, value }, .advance⟩)).map (·.value)
    taxed 60 [(dayOf 2027 1 11, 40), (dayOf 2027 1 12, 40), (dayOf 2027 1 13, 40)] = [60, 0, 20, 40] ∧
      taxed 60 [(dayOf 2027 1 5, 30), (dayOf 2027 1 11, 40)] = [60, 10] ∧
      taxed 60 [(dayOf 2027 1 5, 100), (dayOf 2027 1 11, 40)] = [60, 40] ∧
      taxed 1 [(dayOf 2027 1 11, 1)] = [1, 0] := by decide +kernel

/-- Uplaty jdou podle dne, dve ze stejneho dne v poradi zadani. Zbytek ceny patri ke dni uskutecneni. -/
theorem event_order :
    let pay (date : PlainDate) (value : Rat) : Step := { date, value }
    (events (fun _ => true) { date := dayOf 2026 5 1, value := 100, advances := [pay (dayOf 2026 3 5) 30, pay (dayOf 2026 2 1) 10, pay (dayOf 2026 2 1) 20] }).map
      (fun e => (ymd e.date, e.value)) = [((2026, 2, 1), 10), ((2026, 2, 1), 20), ((2026, 3, 5), 30), ((2026, 5, 1), 40)] := by
  decide +kernel

/-- § 97: identifikovana osoba od pondeli 2. brezna 2026 podava prihlasku do utery 17. brezna. -/
theorem registration_example : ymd (registrationDeadline (dayOf 2026 3 2)).last = (2026, 3, 17) := by decide +kernel

/-- § 73 odst. 1 pism. b), odst. 2 a 3: dan priznana nejpozdeji posledni den obdobi a priznani podane az po nem. -/
theorem claimable_examples :
    let march := containing (dayOf 2026 3 5) false
    [(dayOf 2026 3 31, none), (dayOf 2026 4 1, none), (dayOf 2026 3 31, some (dayOf 2026 3 31)),
        (dayOf 2026 3 31, some (dayOf 2026 4 1)), (dayOf 2026 4 1, some (dayOf 2026 4 1))].map
      (fun (taxed, submitted) => claimable march taxed submitted) = [true, false, false, true, false] := by decide +kernel

/-- § 42 odst. 3 a 6 a § 74: dan se opravi vzdy ke dni zmeny ceny. Odpocet se snizi, kdyz se o ni prijemce dozvi, a zvysi
s dorucenym dokladem. -/
theorem own_correction_examples :
    [true, false].map (fun decrease =>
      let (tax, deduction) := ownCorrection (dayOf 2026 1 5) (dayOf 2026 2 5) (dayOf 2026 3 5) decrease
      (ymd tax, ymd deduction)) = [((2026, 1, 5), 2026, 2, 5), ((2026, 1, 5), 2026, 3, 5)] := by decide +kernel

/-- § 101 odst. 5: identifikovana osoba podava priznani jen za mesice s povinnosti, od ledna do prosince daneho roku. Mesice
pred mesicem registrace platce zustavaji cele. -/
theorem identified_months :
    let finishes (payer : Option PlainDate) (taxed : List PlainDate) := (identifiedPeriods 2026 payer taxed).map (ymd ·.finish)
    finishes none [dayOf 2026 1 31, dayOf 2026 12 1, dayOf 2027 1 10] = [(2026, 1, 31), (2026, 12, 31)] ∧
      finishes (some (dayOf 2026 5 15)) [dayOf 2026 3 5, dayOf 2026 5 14] = [(2026, 3, 31), (2026, 5, 14)] := by decide +kernel

attribute [law_rule] scope Step.amount validQuote prepaid completionDay yearEnds statusDay identifiedFrom liable dutiable
  events registrationDeadline claimable ownCorrection identifiedPeriods

end CzLaw.Dph.PrijateSluzby
