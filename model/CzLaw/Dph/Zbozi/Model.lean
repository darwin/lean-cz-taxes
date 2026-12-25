import CzLaw.Dph.PoskytnuteSluzby.Model

/-!
# CzLaw.Dph.Zbozi — porizeni z jineho clenskeho statu, dovoz, dodani do EU a vyvoz

O dani ze zbozi rozhoduje, kde jeho preprava zacala a kde skoncila. Porizeni z jineho clenskeho statu priznava
porizovatel, dovoz platce v priznani nebo ostatni osoby u celniho uradu. Dodani firme registrovane v jinem clenskem
state a vyvoz jsou osvobozene s narokem na odpocet, kdyz dodavatel prepravu dolozi.
-/

namespace CzLaw.Dph.Zbozi

open Std.Time DanovyRad.Deadlines Tuzemsko MistoPlneni PrijateSluzby

/-- § 22 odst. 1 a § 25 odst. 1: patnacty den mesice po mesici dodani, nebo uz den vystaveni drivejsiho dokladu.
-- MODEL: [vat.goods-early-invoice] podle doslovneho zneni rozhoduje i doklad vystaveny jeste pred dodanim. -/
def declaredOn (supply : PlainDate) (invoice : Option PlainDate) : PlainDate :=
  let last := ((dayOf supply.year.toInt supply.month 1).addMonthsClip 1).addDays 14
  earlier last (invoice.getD last)

/-- § 25 odst. 1 a § 6g: povinnost vznika platci nebo identifikovane osobe. Kdo v den drive vystaveneho dokladu neni ani jedno,
stane se identifikovanou osobou az porizenim, a dan proto prizna nejdriv k nemu. -/
def acquiredOn (payer identified : Option PlainDate) (supply : PlainDate) (invoice : Option PlainDate) : PlainDate :=
  let d := declaredOn supply invoice
  if liable payer identified d then d else later supply d

/-- § 2a odst. 2: hodnota zbozi bez dane za kalendarni rok, do ktere porizeni neplatce neni predmetem dane. -/
def acquisitionLimit : Int := 326000

/-- § 2a odst. 2 a 3 a § 2b: den, od ktereho dani podleha kazde porizeni neplatce. Zalozi ho porizeni, kterym rocni hodnota
limit prekroci, a trva do konce pristiho roku. `known` je takovy den z minulosti vcetne vlastni volby.
-- MODEL: [vat.acquisition-limit] vsechno zbozi z EU v roce je v evidenci. Novy dopravni prostredek, zbozi se spotrebni dani
-- a porizeni osoby, ktera ma jen plneni bez naroku nad hranici obratu, limit nemaji a evidence je nerozezna. -/
def taxableFrom (year : Int) (known : Option PlainDate) (acquired : List (PlainDate × Rat)) : Option PlainDate :=
  let recent := acquired.filter fun x => year - 1 ≤ x.1.year.toInt
  let reached (d : PlainDate) : Rat :=
    ((recent.filter fun x => x.1.year.toInt == d.year.toInt && day x.1 ≤ day d).map (·.2)).sum
  (recent.filter fun x => decide ((acquisitionLimit : Rat) < reached x.1)).foldl (fun known x => firstDate known (some x.1)) known

/-- § 2a odst. 2: porizeni platce podleha dani vzdy, porizeni neplatce od dne `since`. -/
def taxedAcquisition (payer since : Option PlainDate) (supply : PlainDate) : Bool := active payer supply || active since supply

/-- Radky priznani nakupu od osoby neusazene v tuzemsku podle mista, kde preprava zacala. Porizeni je jen od osoby registrovane
v jinem clenskem state (§ 16 odst. 1 a 2), dovoz ze treti zeme bez ohledu na dodavatele (§ 20). Ze zbozi, ktere uz bylo
v tuzemsku, prizna dan platce podle § 108 odst. 3 pism. b).
-- MODEL: [vat.goods-scope] bez montaze, dodani soustavami, tristranneho obchodu, skladu a premisteni vlastniho zbozi. -/
def scope (supplier : Supplier) (origin : Territory) : Option Scope :=
  match origin, supplier with
  | .third, _ => some .imported
  | .domestic, .domestic => some .domestic
  | .domestic, _ => some .foreign
  | .member, .registered => some .acquired
  | .member, _ => none

/-- Podklady pro zaklad dane pri dovozu v korunach. -/
structure Import where
  /-- Zaklad pro vymereni cla. -/
  customs : Rat
  /-- Clo, davky a poplatky splatne z duvodu dovozu. -/
  duty : Rat := 0
  /-- Vedlejsi vydaje do prvniho mista urceni, ktere v zakladu pro clo nejsou. -/
  costs : Rat := 0
  excise : Rat := 0
  deriving Repr

/-- § 38 odst. 1. -/
def Import.base (x : Import) : Rat := x.customs + x.duty + x.costs + x.excise

/-- § 64 odst. 1 a § 66 odst. 2: osvobozene dodani podle odberatele a mista, kde preprava skoncila. Bez dolozene prepravy
zustava dodani zdanitelne.
-- MODEL: [vat.goods-proof] dolozeni prepravy i vystupu z EU rika vstup. Zbozi veze prodavajici, nebo kupujici, ktery u vyvozu
-- nema sidlo v tuzemsku. Vyvoz v osobnim zavazadle cestujiciho evidence nezna.
-- MODEL: [vat.distance] zbozi pro odberatele z jineho clenskeho statu, ktery tam k dani registrovany neni, osvobozene neni.
-- Kde se dani, urcuje JednoSpravniMisto. -/
def exemption (customer : Customer) (target : Territory) (proven : Bool) : Option Scope :=
  if !proven then none else match target, customer with
  | .member, .registered => some .shipped
  | .third, _ => some .exported
  | _, _ => none

/-- § 21 odst. 1 a § 66 odst. 7: vyvoz se uskutecni dnem, kdy zbozi opusti uzemi Evropske unie, ostatni dodani dnem dodani. -/
def suppliedOn (scope : Scope) (delivery : PlainDate) (exit : Option PlainDate) : PlainDate :=
  if scope == .exported then exit.getD delivery else delivery

/-- § 102 odst. 5 az 7: ctvrtletni platce hlasi po mesicich od zacatku ctvrtleti, ve kterem poprve dodal zbozi do jineho
clenskeho statu, az do konce roku. `goods` je den prvniho takoveho dodani v roce.
-- MODEL: [vat.report-goods] za uskutecneni bereme den, ke kteremu vznikla povinnost dodani priznat. -/
def reportPeriod (r : Regime) (payer goods : Option PlainDate) (d : PlainDate) : Period :=
  if goods.any fun g => day (containing g true).start ≤ day d then containing d false
  else PoskytnuteSluzby.reportPeriod r payer d

/-- § 102 odst. 5 a 7: mesice, ktere ve ctvrtleti predchazely prvnimu dodani zbozi, se hlasi do 25 dnu po mesici dodani. -/
def reportDeadline (r : Regime) (goods : Option PlainDate) (p : Period) : Deadline :=
  match goods with
  | some g => if quarterlyAt r g && (containing g true).contains p.start && day p.finish < day g
      then deadline (containing g false) else deadline p
  | none => deadline p

theorem declaredOn_invoice (supply invoice : PlainDate) : day (declaredOn supply (some invoice)) ≤ day invoice :=
  earlier_right _ _

/-- Doklad muze povinnost jen uspisit. -/
theorem declaredOn_latest (supply : PlainDate) (invoice : Option PlainDate) :
    day (declaredOn supply invoice) ≤ day (declaredOn supply none) := by
  cases invoice with
  | none => exact Int.le_refl _
  | some i => simpa [declaredOn, earlier] using earlier_left _ _

/-- Kdo neni platcem ani identifikovanou osobou, neprizna dan drive, nez zbozi poridi. -/
theorem acquiredOn_after (supply : PlainDate) (invoice : Option PlainDate) :
    day supply ≤ day (acquiredOn none none supply invoice) := by
  simp only [acquiredOn, liable, active, Option.any_none, Bool.or_self, Bool.false_eq_true, ite_false, later]
  split <;> omega

private theorem sum_filter_le (f : PlainDate × Rat → Bool) (xs : List (PlainDate × Rat)) (h : ∀ x ∈ xs, 0 ≤ x.2) :
    ((xs.filter f).map (·.2)).sum ≤ (xs.map (·.2)).sum := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (.head _)
    have rest := ih fun y hy => h y (.tail _ hy)
    cases hf : f x <;> simp only [List.filter_cons, hf, Bool.false_eq_true, ite_false, ite_true, List.map_cons, List.sum_cons] <;> grind

/-- Dokud vsechna porizeni dohromady limit neprekroci, zadne z nich neplatci dani nepodleha. -/
theorem below_limit (year : Int) (known : Option PlainDate) (acquired : List (PlainDate × Rat))
    (positive : ∀ x ∈ acquired, 0 ≤ x.2) (total : (acquired.map (·.2)).sum ≤ (acquisitionLimit : Rat)) :
    taxableFrom year known acquired = known := by
  unfold taxableFrom
  have none : (acquired.filter fun x => year - 1 ≤ x.1.year.toInt).filter (fun x => decide ((acquisitionLimit : Rat) <
      (((acquired.filter fun x => year - 1 ≤ x.1.year.toInt).filter fun y =>
        y.1.year.toInt == x.1.year.toInt && day y.1 ≤ day x.1).map (·.2)).sum)) = [] := by
    rw [List.filter_eq_nil_iff]
    intro x _ above
    have first := sum_filter_le (fun y => y.1.year.toInt == x.1.year.toInt && day y.1 ≤ day x.1)
      (acquired.filter fun x => year - 1 ≤ x.1.year.toInt) fun y hy => positive y (List.mem_filter.1 hy).1
    have second := sum_filter_le (fun x => decide (year - 1 ≤ x.1.year.toInt)) acquired positive
    simp only [decide_eq_true_eq] at above
    grind
  simp only [none, List.foldl_nil]

/-- Dan neplatci zalozi uz porizeni, kterym limit prekroci. Hranice sama jeste nestaci a novy rok pocita od nuly. -/
theorem limit_examples :
    let first := dayOf 2026 3 5
    let second := dayOf 2026 9 10
    let next := dayOf 2027 1 20
    (taxableFrom 2026 none [(first, 200000), (second, 126000)]).map ymd = none ∧
      (taxableFrom 2026 none [(first, 200000), (second, 126001)]).map ymd = some (2026, 9, 10) ∧
      (taxableFrom 2027 none [(first, 200000), (next, 200000)]).map ymd = none ∧
      (taxableFrom 2027 none [(first, 400000), (next, 100)]).map ymd = some (2026, 3, 5) := by decide +kernel

/-- Zbozi z 28. brezna. Bez dokladu se priznava k 15. dubnu, s dokladem z 2. dubna uz k nemu. Pozdni doklad nic nezmeni. -/
theorem declared_examples :
    [none, some (dayOf 2026 4 2), some (dayOf 2026 4 20), some (dayOf 2026 3 20)].map
        (fun invoice => ymd (declaredOn (dayOf 2026 3 28) invoice)) =
      [(2026, 4, 15), (2026, 4, 2), (2026, 4, 15), (2026, 3, 20)] ∧
    ymd (acquiredOn none none (dayOf 2026 3 28) (some (dayOf 2026 3 20))) = (2026, 3, 28) := by decide +kernel

/-- Ctvrtletni platce poskytl v dubnu sluzbu a v kvetnu poprve dodal zbozi do Nemecka. Duben i kveten hlasi do 25. cervna, prvni
ctvrtleti zustava cele a od cervna plati mesice. -/
theorem report_examples :
    let r : Regime := { year := 2026, quarterly := true }
    let start := some (dayOf 2024 1 1)
    let goods := some (dayOf 2026 5 20)
    [dayOf 2026 2 3, dayOf 2026 4 7, dayOf 2026 5 20, dayOf 2026 9 1].map (fun d =>
        let p := reportPeriod r start goods d
        (ymd p.start, ymd p.finish, ymd (reportDeadline r goods p).last)) =
      [((2026, 1, 1), (2026, 3, 31), (2026, 4, 27)), ((2026, 4, 1), (2026, 4, 30), (2026, 6, 25)),
        ((2026, 5, 1), (2026, 5, 31), (2026, 6, 25)), ((2026, 9, 1), (2026, 9, 30), (2026, 10, 26))] := by decide +kernel

/-- § 25 odst. 1 a § 2a odst. 2: doklad vystaveny uz pred dodanim uspisi povinnost platci i tomu, kdo uz identifikovanou osobou
je. Kdo se ji stane az timto porizenim, prizna dan k nemu. Neplatci dan vznikne jen
z porizeni po prekroceni limitu a porizeni starsi nez z minuleho roku ho nezalozi. -/
theorem acquired_examples :
    let payer := some (dayOf 2024 1 1)
    let supply := dayOf 2026 3 28
    [(payer, none), (none, some (dayOf 2026 3 20)), (none, some (dayOf 2026 3 21)), (none, none)].map
      (fun (p, identified) => ymd (acquiredOn p identified supply (some (dayOf 2026 3 20)))) =
      [(2026, 3, 20), (2026, 3, 20), (2026, 3, 28), (2026, 3, 28)] ∧
    [(payer, none), (none, some (dayOf 2026 3 28)), (none, some (dayOf 2026 3 29)), (none, none)].map
      (fun (p, since) => taxedAcquisition p since supply) = [true, true, false, false] ∧
    [2026, 2027].map (fun year => (taxableFrom year none [(dayOf 2025 3 5, 400000)]).map ymd) =
      [some (2025, 3, 5), none] := by decide +kernel

/-- § 38 odst. 1: zaklad pri dovozu je soucet zakladu pro clo, cla, vedlejsich vydaju a spotrebni dane. -/
theorem import_base_example : Import.base ⟨100000, 5000, 2000, 1000⟩ = 108000 := by decide +kernel

/-- § 64 odst. 1 a § 66: osvobozene je dodani firme registrovane v jinem clenskem state a vyvoz komukoli, vzdy jen
s dolozenou prepravou. -/
theorem exemption_examples :
    [(Customer.registered, Territory.member), (.unregistered, .member), (.consumer, .member), (.consumer, .third),
        (.registered, .domestic)].map (fun (customer, target) =>
      (exemption customer target true, exemption customer target false)) =
      [(some .shipped, none), (none, none), (none, none), (some .exported, none), (none, none)] := by decide

/-- § 66 odst. 7: vyvoz se uskutecni az vystupem z Evropske unie, dodani do jineho clenskeho statu dnem dodani. -/
theorem supplied_examples :
    let delivery := dayOf 2026 3 30
    let exit := some (dayOf 2026 4 2)
    [(Scope.exported, exit), (.exported, none), (.shipped, exit)].map (fun (scope, exit) => ymd (suppliedOn scope delivery exit)) =
      [(2026, 4, 2), (2026, 3, 30), (2026, 3, 30)] := by decide +kernel

/-- § 102 odst. 5: po mesicich se hlasi uz od prvniho dne ctvrtleti, ve kterem platce zbozi dodal. -/
theorem report_start :
    let period := reportPeriod { year := 2026, quarterly := true } (some (dayOf 2024 1 1)) (some (dayOf 2026 5 20))
    [dayOf 2026 3 31, dayOf 2026 4 1].map (fun d => ymd (period d).finish) = [(2026, 3, 31), (2026, 4, 30)] := by
  decide +kernel

attribute [law_rule] declaredOn acquiredOn acquisitionLimit taxableFrom taxedAcquisition scope Import.base exemption suppliedOn reportPeriod
  reportDeadline

end CzLaw.Dph.Zbozi
