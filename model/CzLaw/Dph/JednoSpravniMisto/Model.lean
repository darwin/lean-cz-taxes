import CzLaw.Dph.MistoPlneni.Model
import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.JednoSpravniMisto — prodej na dalku, digitalni sluzby a rezim Evropske unie

Zbozi odeslane spotrebiteli do jineho clenskeho statu a digitalni sluzby pro nej zdani prodavajici doma, dokud jejich
hodnota za rok neprekroci 10 000 EUR. Potom patri dan do statu zakaznika. Odvest ji lze jednim priznanim v rezimu
jednoho spravniho mista (One Stop Shop) v eurech, zvlast za kazdy stat.
-/

namespace CzLaw.Dph.JednoSpravniMisto

open Std.Time DanovyRad.Deadlines Tuzemsko MistoPlneni

/-- Den, od ktereho zakon zna spolecny limit a prodej zbozi na dalku.
-- MODEL: [vat.distance-2021] smernice platila uz od 1. 7. 2021 a slo ji pouzit primo. Prodeje pred 1. 10. 2021 pocitame jen
-- s ceskou dani, do hodnoty roku 2021 ale patri. -/
def since : PlainDate := dayOf 2021 10 1

/-- § 8 odst. 2 pism. c) a § 10i odst. 3 pism. c): rocni hodnota v eurech bez dane. -/
def euroLimit : Int := 10000

/-- Kurz Evropske centralni banky z 5. prosince 2017, kterym zakon prevadi limit do jine meny.
-- MODEL: [vat.distance-rate] limit v korunach je 256 530 Kc. Hodnotu uvadi Financni sprava, predpis jen urcuje den kurzu. -/
def limitRate : Rat := 25653 / 1000

/-- Hodnota plneni pro limit. Castka v eurech se neprepocitava. -/
def limitValue (euro : Bool) (value : Rat) : Rat := if euro then value else value / limitRate

/-- Soucet plneni jednoho kalendarniho roku. -/
structure Tally where
  year : Int
  total : Rat := 0
  /-- Limit prekrocil uz predchozi rok. -/
  carried : Bool := false

def Tally.exceeded (t : Tally) : Bool := decide ((euroLimit : Rat) < t.total)

/-- § 8 odst. 2 pism. c): rozhoduje prislusny a bezprostredne predchazejici kalendarni rok. -/
def Tally.add (t : Tally) (supply : PlainDate × Rat) : Tally :=
  let y := supply.1.year.toInt
  if y == t.year then { t with total := t.total + supply.2 }
  else { year := y, total := supply.2, carried := y == t.year + 1 && t.exceeded }

/-- § 8 odst. 1, 3 a 4 a § 10i odst. 1, 4 a 5: dan patri do statu zakaznika od plneni, kterym hodnota limit prekrocila. `chosen` je
den, od ktereho to plati z drivejsiho prekroceni nebo z vlastni volby.
-- MODEL: [vat.distance-value] vsechna plneni za oba roky jsou v evidenci a zbozi putuje z tuzemska. Pozdejsi sleva ani
-- vraceni zbozi hodnotu pro limit nesnizi. Volba plati nejmene do konce druheho dalsiho roku, jeji konec rika vstup. -/
def Tally.foreign (t : Tally) (chosen : Option PlainDate) (d : PlainDate) : Bool :=
  day since ≤ day d && (active chosen d || t.carried || t.exceeded)

/-- Pro kazde plneni v casovem poradi, zda ma misto ve statu zakaznika. -/
def destinations (chosen : Option PlainDate) (t : Tally) : List (PlainDate × Rat) → List Bool
  | [] => []
  | s :: rest => (t.add s).foreign chosen s.1 :: destinations chosen (t.add s) rest

/-- § 110b odst. 2 pism. b) a § 110l odst. 2: vybrana plneni rezimu Evropske unie. Vedle zbozi na dalku i kazda sluzba spotrebiteli
s mistem v jinem clenskem state, treba oprava jeho domu. -/
def selected (rule : Rule) (customer : Customer) (place : Territory) : Bool :=
  place == .member && (rule == .distance || customer == .consumer)

/-- § 101 odst. 7: zaklad vybraneho plneni uvede platce i v ceskem priznani, na radku 24.
-- MODEL: [vat.selected-row] stejne vykazujeme i plneni, ze ktereho se dan odvede primo ve state zakaznika. Do 30. 9. 2021 patrilo
-- na radek 26. -/
def scope (d : PlainDate) : Scope := if day d < day since then .abroad else .selected

/-- § 110zb pism. a). -/
def period (d : PlainDate) : Period := containing d true

/-- § 110zd odst. 1: opravu drivejsiho plneni uvede priznani za obdobi, ve kterem se o ni prodavajici dozvedel. -/
def correctedIn (learned : PlainDate) : Period := period learned

/-- § 110ze odst. 2: obdobi, jehoz kurzem se plneni prepocte. Oprava pouzije kurz puvodniho plneni. -/
def ratePeriod (supply : PlainDate) : Period := period supply

/-- § 110p odst. 2 pism. b) bod 1: posledni den prihlasky, se kterou se registrace vztahne uz na prvni plneni.
-- MODEL: [vat.oss-application] den z vikendu neposouvame. Pokyny Evropske komise uvadeji 10. duben 2022, ktery byl v nedeli
-- (doc/otazky.md, otazka 33). -/
def applicationDeadline (supply : PlainDate) : PlainDate := (containing supply false).finish.addDays 10

/-- § 110p odst. 2 a § 110r odst. 2 pism. a) a b): od prvniho dne dalsiho ctvrtleti, u vcas ohlaseneho prvniho plneni uz od nej.
-- MODEL: [vat.oss-first] den prvniho plneni uzivatel uvedl v prihlasce nebo ho vcas oznamil. Zmeskana lhuta u prvniho plneni
-- odlozi registraci i pro plneni nasledujici. -/
def registeredFrom (application : PlainDate) (first : Option PlainDate) : PlainDate :=
  let next := (period application).finish.addDays 1
  match first with
  | some d => if day d < day next && day application ≤ day (applicationDeadline d) then d else next
  | none => next

/-- § 110zc odst. 1 a 2: konec mesice po skonceni ctvrtleti. Na pracovni den se neposouva. -/
def returnDeadline (p : Period) : PlainDate := (containing (p.finish.addDays 1) false).finish

/-- § 110zd odst. 3. -/
def correctionYears : Nat := 3

/-- § 110zd odst. 3 a 4: posledni den, kdy lze opravu uvest v rezimu jednoho spravniho mista. -/
def correctionLimit (original : Period) : PlainDate :=
  (returnDeadline original).addMonthsClip (Month.Offset.ofNat (12 * correctionYears))

/-- § 110ze odst. 1: castka v eurech na dve desetinna mista. `perEuro` je pocet jednotek meny za jedno euro.
-- MODEL: [vat.oss-cents] zakon zaokrouhleni vylucuje, predpisuje ale dve desetinna mista. Prepocteny soucet za stat a sazbu proto
-- zapiseme na cely cent. -/
def inEuro (perEuro value : Rat) : Rat := cents (value / perEuro)

/-- § 110ze odst. 2 pism. a): kurz posledniho dne obdobi, nebo nejblizsiho dalsiho dne, pro ktery ho banka zverejnila.
-- MODEL: [vat.oss-rate] kurz doklada vstup. Kontrolujeme jen, ze je nejvys o pet dnu pozdejsi. -/
def validRate (p : Period) (quoted : PlainDate) : Bool := day p.finish ≤ day quoted && day quoted ≤ day (p.finish.addDays 5)

/-- § 110zg pism. b): platba se deli mezi staty nejvyse do dane tvrzene kazdemu z nich. Zaporny zustatek vrati jeho stat a dan
ostatnich nesnizi.
-- MODEL: [vat.oss-balance] ze se zustatky statu nezapocitavaji, vyslovne uvadeji pokyny Evropske komise. -/
def payable (balances : List Rat) : Rat := (balances.map fun b => if b < 0 then 0 else b).sum

/-- Plneni, kterym hodnota limit prekrocila, patri cele do statu zakaznika. -/
theorem crossing_supply (chosen : Option PlainDate) (t : Tally) (s : PlainDate × Rat) (rest : List (PlainDate × Rat))
    (lawful : day since ≤ day s.1) (same : s.1.year.toInt = t.year) (over : (euroLimit : Rat) < t.total + s.2) :
    (destinations chosen t (s :: rest)).head? = some true := by
  simp [destinations, Tally.foreign, Tally.add, Tally.exceeded, lawful, same, over]

private theorem below (t : Tally) (supplies : List (PlainDate × Rat)) (fresh : t.carried = false) (start : 0 ≤ t.total)
    (positive : ∀ s ∈ supplies, 0 ≤ s.2) (total : t.total + (supplies.map (·.2)).sum ≤ (euroLimit : Rat)) :
    ∀ b ∈ destinations none t supplies, b = false := by
  induction supplies generalizing t with
  | nil => simp [destinations]
  | cons s rest ih =>
    have now := positive s (.head _)
    have later : ∀ x ∈ rest, 0 ≤ x.2 := fun x h => positive x (.tail _ h)
    have remaining : 0 ≤ (rest.map (·.2)).sum := by
      clear ih total
      induction rest with
      | nil => simp
      | cons x xs h => simp only [List.map_cons, List.sum_cons]; have := later x (.head _); have := h (fun y hy => by
          rcases List.mem_cons.1 hy with rfl | hy
          · exact now
          · exact later y (.tail _ hy)) (fun y hy => later y (.tail _ hy)); grind
    simp only [List.map_cons, List.sum_cons] at total
    have low : ¬ (euroLimit : Rat) < t.total := by grind
    have next : (t.add s).carried = false ∧ 0 ≤ (t.add s).total ∧ (t.add s).total ≤ t.total + s.2 := by
      unfold Tally.add
      by_cases h : s.1.year.toInt = t.year
      · simp only [h, beq_self_eq_true, ite_true]; exact ⟨fresh, by grind, by grind⟩
      · simp only [beq_eq_false_iff_ne.2 h, Bool.false_eq_true, ite_false, Tally.exceeded, low, decide_false, Bool.and_false]
        exact ⟨trivial, now, by grind⟩
    intro b hb
    rcases List.mem_cons.1 hb with rfl | hb
    · have : ¬ (euroLimit : Rat) < (t.add s).total := by grind
      simp [Tally.foreign, active, next.1, Tally.exceeded, this]
    · exact ih (t.add s) next.1 next.2.1 later (by grind) b hb

/-- Dokud vsechna plneni dohromady limit neprekroci, zustava misto kazdeho z nich v tuzemsku. -/
theorem below_limit (year : Int) (supplies : List (PlainDate × Rat)) (positive : ∀ s ∈ supplies, 0 ≤ s.2)
    (total : (supplies.map (·.2)).sum ≤ (euroLimit : Rat)) : ∀ b ∈ destinations none { year } supplies, b = false :=
  below { year } supplies rfl (by simp) positive (by show (0 : Rat) + _ ≤ _; rw [Rat.zero_add]; exact total)

/-- Pres rezim jednoho spravniho mista se nikdy neplati zaporna castka. -/
theorem payable_nonneg (balances : List Rat) : 0 ≤ payable balances := by
  unfold payable
  induction balances with
  | nil => simp
  | cons b bs ih => simp only [List.map_cons, List.sum_cons]; split <;> grind

/-- Preplatek v jednom state platbu ostatnim nesnizi. -/
theorem refund_separate (b : Rat) (balances : List Rat) (refund : b < 0) : payable (b :: balances) = payable balances := by
  simp [payable, refund, Rat.zero_add]

/-- Objednavky za 6 000, 3 999,99 a 0,02 EUR. Limit prekroci az treti a zdani se cela v cizine. Dalsi rok patri do statu
zakaznika od zacatku, o rok pozdeji uz zase rozhoduje jen nova hodnota. -/
theorem limit_examples :
    let sale (y : Int) (m : Month.Ordinal) (v : Rat) := (dayOf y m 10, v)
    destinations none { year := 2024 } [sale 2024 2 6000, sale 2024 3 (399999 / 100), sale 2024 4 (2 / 100), sale 2025 1 50, sale 2026 1 50] =
        [false, false, true, true, false] ∧
      destinations none { year := 2024 } [sale 2024 2 6000, sale 2024 3 4000, sale 2025 1 50] = [false, false, false] ∧
      destinations (some (dayOf 2024 3 1)) { year := 2024 } [sale 2024 2 10, sale 2024 3 10] = [false, true] ∧
      (euroLimit : Rat) * limitRate = 256530 := by decide +kernel

/-- Priklady z pokynu Evropske komise a Financni spravy: prihlaska z 15. unora plati od 1. dubna, plneni z 1. brezna ohlasene do
10. dubna uz od 1. brezna, o den pozdeji az od dalsiho ctvrtleti. -/
theorem registration_examples :
    [(dayOf 2022 2 15, none), (dayOf 2022 4 10, some (dayOf 2022 3 1)), (dayOf 2022 4 11, some (dayOf 2022 3 1)),
        (dayOf 2021 8 10, some (dayOf 2021 7 20))].map (fun (a, f) => ymd (registeredFrom a f)) =
      [(2022, 4, 1), (2022, 3, 1), (2022, 7, 1), (2021, 7, 20)] := by decide +kernel

/-- Priznani za prvni ctvrtleti 2026 ma lhutu do 30. dubna, za ctvrte ctvrtleti do nedele 31. ledna 2027. Opravit je lze tri roky. -/
theorem deadline_examples :
    [dayOf 2026 2 1, dayOf 2026 12 1].map (fun d => (ymd (returnDeadline (period d)), ymd (correctionLimit (period d)))) =
      [((2026, 4, 30), (2029, 4, 30)), ((2027, 1, 31), (2030, 1, 31))] := by decide +kernel

/-- Tri priklady z pokynu Evropske komise k opravam a dva staty soucasne. -/
theorem balance_examples :
    [[200 - 50], [100 - 150], [100 - 100], [100 - 150, 80]].map payable = [150, 0, 0, 80] := by decide +kernel

/-- Prodej na dalku a digitalni sluzby zna zakon od 1. rijna 2021. Do te doby je dan tuzemska a v priznani radek 26. -/
theorem since_examples :
    let over : Tally := { year := 2021, total := 20000 }
    [dayOf 2021 9 30, dayOf 2021 10 1].map (fun d => (over.foreign none d, scope d)) =
      [(false, .abroad), (true, .selected)] := by decide +kernel

/-- § 110b odst. 2 pism. b) a § 110l odst. 2: do rezimu patri zbozi na dalku komukoli a sluzba spotrebiteli, jen kdyz ma misto
v jinem clenskem state. -/
theorem selected_examples :
    [(Rule.distance, Customer.unregistered, Territory.member), (.property, .consumer, .member), (.property, .registered, .member),
        (.distance, .consumer, .domestic), (.digital, .consumer, .third)].map (fun (rule, customer, place) =>
      selected rule customer place) = [true, true, false, false, false] := by decide

/-- § 110ze: 100 Kc po 24,30 Kc za euro je 4,12 EUR. Kurz posledniho dne ctvrtleti smi byt nejvys o pet dnu pozdejsi. -/
theorem rate_examples :
    inEuro (243 / 10) 100 = 412 / 100 ∧
    [dayOf 2026 6 29, dayOf 2026 6 30, dayOf 2026 7 5, dayOf 2026 7 6].map (validRate (period (dayOf 2026 4 7))) =
      [false, true, true, false] := by decide +kernel

/-- § 110zg pism. b): zaplati se i zustatek mensi nez jedno euro. -/
theorem payable_cents : payable [1 / 2, -3, 1 / 4] = 3 / 4 := by decide +kernel

attribute [law_rule] euroLimit Tally.add Tally.foreign destinations selected scope period correctedIn ratePeriod applicationDeadline registeredFrom returnDeadline
  correctionYears correctionLimit inEuro validRate payable

end CzLaw.Dph.JednoSpravniMisto
