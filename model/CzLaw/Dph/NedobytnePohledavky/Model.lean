import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.NedobytnePohledavky — dan z prodeje, ktery odberatel nezaplatil

Dodavatel (veritel) smi snizit zaklad dane, kdyz odberatel (dluznik) nezaplati a nastane nektery z duvodu podle § 46.
Vyse opravy je v kazdem okamziku zaklad a dan z ceny, kterou veritel podle poslednich udaju nedostane. Zaznam v priznani
je rozdil dvou po sobe jdoucich stavu, a stejne se proto promitne dalsi duvod, uprava odhadu, uhrada i zruseni konkursu.
-/

namespace CzLaw.Dph.NedobytnePohledavky

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- § 46 odst. 1, duvody v poradi pismen a) az i). -/
inductive Ground where
  /-- Vlastni exekuce, ve ktere se pohledavka dosud nevymohla. -/
  | enforcement
  /-- Vlastni exekuce zastavena pro nemajetnost. -/
  | exhausted
  /-- Prihlasena pohledavka v konkursu, oddluzeni nebo zastavenem insolvencnim rizeni. -/
  | insolvency
  /-- Skoncene rizeni o pozustalosti. -/
  | estate
  /-- Kvalifikovany odhad v rizeni, ktere jeste neskoncilo. -/
  | estimate
  /-- Insolvence, do ktere veritel pohledavku neprihlasil. -/
  | unfiled
  /-- Exekuce jine pohledavky za tymz dluznikem zastavena pro nemajetnost. -/
  | otherExhausted
  /-- Bezici exekuce jine pohledavky za tymz dluznikem. -/
  | otherEnforcement
  /-- Dve pisemne vyzvy u male pohledavky. -/
  | reminders
  deriving DecidableEq, Repr

/-- Zneni § 46, ktere se na opravu pouzije. -/
inductive Wording where
  | until2024 | from2025 | from2027
  deriving DecidableEq, Repr

/-- Cl. II bod 1 zakona c. 461/2024 Sb. a § 33 body 1 a 2 zakona c. 180/2026 Sb. Zneni od roku 2027 plati i pro plneni
z let 2025 a 2026, pokud oprava patri do obdobi, ktere zacalo nejdriv 1. ledna 2027.
-- MODEL: [vat.bad-debt-2025] zakon c. 461/2024 Sb. k § 46 vlastni prechodne ustanoveni nema. Na plneni z doby pred rokem 2025
-- proto pouzivame dosavadni zneni podle obecneho pravidla o pravech souvisejicich se starsimi danovymi povinnostmi. -/
def wording (supplied corrected : PlainDate) : Wording :=
  if supplied.year.toInt < 2025 then .until2024 else if corrected.year.toInt < 2027 then .from2025 else .from2027

/-- § 46 odst. 1: duvody f) az i) zna az zneni od roku 2025. -/
def Ground.available (g : Ground) (w : Wording) : Bool :=
  w != .until2024 || [.enforcement, .exhausted, .insolvency, .estate, .estimate].contains g

/-- § 46 odst. 1 pism. a) ve zneni do konce roku 2024: roky od prvniho exekucniho prikazu. -/
def longEnforcement : Int := 2

/-- § 46 odst. 1 pism. a) a h) ve zneni od roku 2025. -/
def shortEnforcement : Int := 1

/-- § 46 odst. 1 pism. e) ve zneni do konce roku 2024: roky od konce zdanovaciho obdobi plneni. -/
def longEstimate : Int := 5

/-- § 46 odst. 1 pism. e) ve zneni od roku 2025. -/
def shortEstimate : Int := 3

/-- § 46 odst. 1 pism. i) bod 2 ve zneni do konce roku 2026: mesice po splatnosti. -/
def longReminder : Int := 6

/-- § 46 odst. 1 pism. i) bod 2 ve zneni od roku 2027. -/
def shortReminder : Int := 3

/-- § 46 odst. 1 pism. i) bod 1 ve zneni do konce roku 2026: nejvyssi pohledavka vcetne dane. -/
def smallClaim2026 : Int := 10000

/-- § 46 odst. 1 pism. i) bod 1 ve zneni od roku 2027. -/
def smallClaim : Int := 20000

/-- § 46 odst. 1 pism. i) bod 3 ve zneni do konce roku 2026: souhrn za dluznika a kalendarni rok. -/
def yearlyClaims2026 : Int := 20000

/-- § 46 odst. 1 pism. i) bod 3 ve zneni od roku 2027. -/
def yearlyClaims : Int := 100000

/-- § 46 odst. 5, do konce roku 2024 odst. 4: roky od konce zdanovaciho obdobi plneni. -/
def correctionYears : Int := 3

/-- § 46c odst. 6: roky od konce zdanovaciho obdobi opravy. -/
def additionalYears : Int := 5

/-- § 46b odst. 2: mensi rozdil zakladu proti odhadu se neopravuje. -/
def smallestRevision : Int := 1000

/-- § 46e odst. 1 a 2: dny na vystaveni opravneho dokladu. -/
def issueDays : Int := 30

/-- § 33 odst. 1 danoveho radu: posledni den lhuty v letech. -/
def yearsAfter (event : PlainDate) (years : Int) : PlainDate := monthsAfter event (12 * years).toNat

/-- Udaje, podle kterych se pozna nejdrivejsi den opravy. -/
structure Facts where
  /-- Zdanovaci obdobi, ve kterem se plneni uskutecnilo. -/
  supplied : Period
  due : Option PlainDate := none
  /-- Den vydani prvniho exekucniho prikazu. -/
  order : Option PlainDate := none

/-- § 46 odst. 1 pism. g) a h): konec tretiho mesice po mesici splatnosti. -/
def thirdMonth (due : PlainDate) : PlainDate := (containing ((containing due false).start.addMonthsClip 3) false).finish

/-- § 46 odst. 1: den, kdy uplyne cekaci doba duvodu. Opravit lze az potom. Ostatni duvody cekaci dobu nemaji.
-- MODEL: [vat.bad-debt-wait] doby v letech a mesicich pocitame podle § 33 odst. 1 danoveho radu jako informace GFR.
-- Nejde o lhutu k ukonu, konec o vikendu proto neposouvame. -/
def Ground.waiting (g : Ground) (w : Wording) (x : Facts) : Option PlainDate :=
  match g with
  | .enforcement => x.order.map (yearsAfter · (if w == .until2024 then longEnforcement else shortEnforcement))
  | .estimate => some (yearsAfter x.supplied.finish (if w == .until2024 then longEstimate else shortEstimate))
  | .otherExhausted => x.due.map thirdMonth
  | .otherEnforcement => do
      let due ← x.due
      let order ← x.order
      return later (thirdMonth due) (yearsAfter order shortEnforcement)
  | .reminders => x.due.map (monthsAfter · (if w == .from2027 then shortReminder else longReminder).toNat)
  | _ => none

/-- § 46 odst. 1 pism. g): exekuce jine pohledavky skoncila nejdriv v roce pred rokem splatnosti. -/
def recent (ended due : PlainDate) : Bool := decide (due.year.toInt - 1 ≤ ended.year.toInt)

/-- § 46 odst. 1 pism. i) bod 1. -/
def smallEnough (w : Wording) (claim : Rat) : Bool :=
  decide (claim ≤ ((if w == .from2027 then smallClaim else smallClaim2026 : Int) : Rat))

/-- § 46 odst. 1 pism. i) bod 3. `all` je souhrn vsech opravenych pohledavek za dluznikem v roce, `small` jen tech,
u kterych stacily dve vyzvy. Od roku 2027 se pocitaji jen ty. -/
def withinYear (w : Wording) (all small : Rat) : Bool :=
  if w == .from2027 then decide (small ≤ (yearlyClaims : Rat)) else decide (all ≤ (yearlyClaims2026 : Rat))

/-- § 46 odst. 9, jen v letech 2025 a 2026: oprava po dvou vyzvach patri do posledniho obdobi roku, ve kterem se
podminky splnily. `last` je posledni zdanovaci obdobi roku. -/
def onTime (w : Wording) (met corrected : PlainDate) (last : Period) : Bool :=
  w != .from2025 || (met.year.toInt == corrected.year.toInt && last.contains corrected)

/-- Rizeni, po jehoz dobu lhuta nebezi. Bez konce dosud trva. -/
structure Proceeding where
  start : PlainDate
  finish : Option PlainDate

/-- § 46 odst. 6, do konce roku 2024 odst. 5: lhuta se prodlouzi o kazdy den rizeni. Soubezna rizeni se pocitaji jednou
a rizeni zahajene az po uplynuti lhuty ji neobnovi. Rizeni jdou podle dne zahajeni a dokud nektere trva, vysledek je `none`.
`counted` je posledni zapocteny den. -/
def extended : PlainDate → PlainDate → List Proceeding → Option PlainDate
  | limit, _, [] => some limit
  | limit, counted, x :: rest =>
    let start := later x.start (counted.addDays 1)
    if day limit < day start then extended limit counted rest
    else match x.finish with
      | none => none
      | some finish =>
        if day finish < day start then extended limit counted rest
        else extended (limit.addDays (.ofInt (day finish - day start + 1))) finish rest

/-- § 46 odst. 5 (do konce roku 2024 odst. 4) a § 46c odst. 6: posledni den lhuty, ktera pocala koncem obdobi `p`.
-- MODEL: [vat.bad-debt-work] prevzeti celeho dila u dilcich plneni z doby pred rokem 2025 lhutu neposouva. -/
def limit (p : Period) (years : Int) (proceedings : List Proceeding) : Option Deadline :=
  (extended (yearsAfter p.finish years) p.finish proceedings).map .of

/-- § 46e odst. 1 a 2. -/
def issueLimit (fact : PlainDate) : Deadline := .of (fact.addDays (.ofInt issueDays))

/-- § 46f odst. 1: snizeni zakladu se uskutecni dorucenim opravneho dokladu, zvyseni dnem rozhodne skutecnosti. Kdo nemel
povinnost doklad vystavit, opravi zaklad vzdy ke dni skutecnosti. -/
def effective (fact : PlainDate) (delivered : Option PlainDate) (decrease : Bool) : PlainDate :=
  if decrease then delivered.getD fact else fact

/-- Pohledavka z jednoho plneni. `amount` je zaklad a dan po opravach ceny, `paid` uhrady vcetne pojistneho plneni
a `written` cast ceny vcetne dane, kterou veritel podle posledni opravy nedostane. -/
structure Receivable where
  amount : Amount
  paid : Rat := 0
  written : Option Rat := none
  /-- Vyse posledni opravy je kvalifikovany odhad. -/
  estimated : Bool := false

/-- Nezaplaceny zbytek ceny vcetne dane. -/
def Receivable.unpaid (c : Receivable) : Rat := max 0 (c.amount.gross - c.paid)

/-- § 46a odst. 1 a 2: neobdrzena uplata nikdy neprevysi to, co skutecne zbyva zaplatit. -/
def Receivable.lost (c : Receivable) : Rat := match c.written with
  | none => 0
  | some x => min x c.unpaid

/-- § 46a odst. 1 a § 46g: zaklad a dan z casti ceny v puvodni sazbe a kurzu. -/
def Receivable.portion (c : Receivable) (price : Rat) : Amount :=
  ⟨cents (c.amount.base * price / c.amount.gross), cents (c.amount.tax * price / c.amount.gross)⟩

/-- O kolik je zaklad a dan plneni snizeny. -/
def Receivable.reduction (c : Receivable) : Amount := c.portion c.lost

/-- Co se s pohledavkou stane. -/
inductive Event where
  /-- Uhrada dluznika, pojistne nebo castka ze zajisteni ci postoupeni. -/
  | paid (value : Rat)
  /-- Oprava zakladu dane podle § 42. -/
  | repriced (change : Amount)
  /-- Duvod podle § 46 odst. 1. Bez castky jde o cely nezaplaceny zbytek. -/
  | corrected (value : Option Rat) (estimate : Bool)
  /-- § 46c odst. 4: veritel dostane mene, nez pri oprave cekal. -/
  | revised (value : Rat)
  /-- § 46d: zruseny konkurs. -/
  | cancelled
  deriving Repr

/-- § 46a odst. 3 a 8 a § 46b az 46d: stav po udalosti. Rozdil do 1 000 Kc zakladu proti odhadu se neopravuje. -/
def Receivable.after (c : Receivable) : Event → Receivable
  | .paid x => { c with paid := c.paid + x }
  | .repriced x => { c with amount := ⟨c.amount.base + x.base, c.amount.tax + x.tax⟩ }
  | .corrected x estimate =>
    let next := { c with written := some (x.getD c.unpaid), estimated := estimate }
    let gap := next.reduction.base - c.reduction.base
    if c.estimated && !estimate && max gap (-gap) < (smallestRevision : Rat) then { c with estimated := false } else next
  | .revised x => { c with written := some x, estimated := false }
  | .cancelled => { c with written := none, estimated := false }

/-- § 46a odst. 3, § 46b odst. 3, § 46c odst. 5 a § 46d odst. 2: zmena zakladu a dane po kazde udalosti. Zaporna snizuje
dan veritele, kladna ji vraci. -/
def movements : Receivable → List Event → List Amount
  | _, [] => []
  | c, e :: rest => c.reduction.minus (c.after e).reduction :: movements (c.after e) rest

theorem lost_range (c : Receivable) (h : ∀ x ∈ c.written, 0 ≤ x) : 0 ≤ c.lost ∧ c.lost ≤ c.unpaid := by
  unfold Receivable.lost Receivable.unpaid
  cases hw : c.written with
  | none => simp only; grind
  | some x =>
    have := h x (by simp [hw])
    simp only
    grind

/-- Soucet zmen je rozdil mezi puvodni a konecnou opravou, at mezi nimi nastalo cokoli. -/
theorem movements_total (c : Receivable) (events : List Event) :
    (sum (movements c events)).base = c.reduction.base - (events.foldl Receivable.after c).reduction.base ∧
      (sum (movements c events)).tax = c.reduction.tax - (events.foldl Receivable.after c).reduction.tax := by
  induction events generalizing c with
  | nil => simp [movements, Tuzemsko.sum, Rat.sub_self]
  | cons e rest ih =>
    have := ih (c.after e)
    simp only [movements, List.foldl_cons, Tuzemsko.sum, Amount.minus] at this ⊢
    grind

/-- Kdo nakonec dostane celou cenu, nema snizeno nic. -/
theorem paid_whole (c : Receivable) (h : c.amount.gross ≤ c.paid) : c.lost ≤ 0 := by
  unfold Receivable.lost Receivable.unpaid
  cases c.written <;> simp only <;> grind

/-- Priklady GFR k plneni z 13. 6. 2019 a k dilu prevzatemu 30. 6. 2020. Lhuta konci 1. 7. 2022, po 144 dnech rozhodciho a
215 dnech exekucniho rizeni 26. 6. 2023. Dokud rizeni trva, neskonci. -/
theorem limit_examples :
    let june := containing (dayOf 2019 6 13) false
    let past : List Proceeding := [⟨dayOf 2020 6 26, some (dayOf 2020 11 16)⟩, ⟨dayOf 2020 12 14, some (dayOf 2021 7 16)⟩]
    let last (p : Period) (xs : List Proceeding) := (limit p correctionYears xs).map (ymd ·.last)
    [last june [], last june past, last june [⟨dayOf 2020 5 20, none⟩], last (containing (dayOf 2020 6 30) false) []] =
      [some (2022, 7, 1), some (2023, 6, 26), none, some (2023, 7, 3)] := by decide +kernel

/-- Soubezna rizeni prodlouzi lhutu jen jednou a rizeni zahajene po jejim konci uz ji neobnovi. -/
theorem overlap_examples :
    let june := containing (dayOf 2025 6 13) false
    let last (xs : List Proceeding) := (limit june correctionYears xs).map (ymd ·.nominal)
    [last [⟨dayOf 2026 1 1, some (dayOf 2026 1 10)⟩, ⟨dayOf 2026 1 6, some (dayOf 2026 1 20)⟩],
      last [⟨dayOf 2028 9 1, some (dayOf 2028 9 30)⟩]] = [some (2028, 7, 21), some (2028, 7, 1)] := by decide +kernel

/-- Priklad GFR: exekucni prikaz ze 14. 3. 2024 dovoli opravu od 16. 3. 2026, odhad po peti letech uz od 2. 7. 2024.
U plneni z roku 2025 staci rok, tri roky a u male pohledavky sest mesicu, od roku 2027 tri. -/
theorem waiting_examples :
    let old : Facts := { supplied := containing (dayOf 2019 6 13) false, order := some (dayOf 2024 3 14) }
    let new : Facts := { supplied := containing (dayOf 2025 6 13) false, due := some (dayOf 2025 6 27), order := some (dayOf 2025 9 1) }
    let first (g : Ground) (w : Wording) (x : Facts) := (g.waiting w x).map fun d => ymd (d.addDays 1)
    [first .enforcement .until2024 old, first .estimate .until2024 old] = [some (2026, 3, 16), some (2024, 7, 2)] ∧
      [Ground.enforcement, .estimate, .otherExhausted, .otherEnforcement, .reminders, .insolvency].map (first · .from2025 new) =
        [some (2026, 9, 3), some (2028, 7, 2), some (2025, 10, 1), some (2026, 9, 3), some (2025, 12, 29), none] ∧
      first .reminders .from2027 new = some (2025, 9, 29) := by decide +kernel

/-- Limity male pohledavky presne na hranici a tesne nad ni. V letech 2025 a 2026 se do rocniho souhrnu pocitaji i opravy
z jinych duvodu. -/
theorem small_examples :
    [(Wording.from2025, (10000 : Rat)), (.from2025, 1000001/100), (.from2027, 20000), (.from2027, 2000001/100)].map
        (fun (w, x) => smallEnough w x) = [true, false, true, false] ∧
      [(Wording.from2025, (20000 : Rat), (9000 : Rat)), (.from2025, 25000, 9000), (.from2027, 250000, 100000), (.from2027, 250000, 100001)].map
        (fun (w, all, small) => withinYear w all small) = [true, false, true, false] := by decide +kernel

/-- Priklady GFR se zakladni sazbou. Exekuce s castecnou uhradou a pojistnym plnenim, zpresneni odhadu nahoru a dolu,
pozdejsi vymozeni s pojistnym plnenim a zruseny konkurs. -/
theorem movement_examples :
    let claim (base : Rat) : Receivable := { amount := ⟨base, base * 21 / 100⟩ }
    [movements { claim 120000 with paid := 102850 + 14520 } [.corrected none false],
      movements (claim 250000) [.corrected (some 181500) true, .corrected none false],
      movements (claim 95000) [.corrected (some 90750) true, .corrected (some 39930) false],
      movements (claim 50000) [.corrected none false, .paid 42350, .paid 6050],
      movements (claim 50000) [.corrected (some 42350) true, .paid 24200, .paid 6050],
      movements (claim 60000) [.corrected (some 41140) true, .paid 27830, .revised 44770],
      movements (claim 95000) [.corrected none false, .cancelled]].map (·.map fun x => (x.base, x.tax)) =
    [[(-23000, -4830)], [(-150000, -31500), (-100000, -21000)], [(-75000, -15750), (42000, 8820)],
      [(-50000, -10500), (35000, 7350), (5000, 1050)], [(-35000, -7350), (5000, 1050), (5000, 1050)],
      [(-34000, -7140), (0, 0), (-3000, -630)], [(-95000, -19950), (95000, 19950)]] := by decide +kernel

/-- Rozdil zakladu 999 Kc proti odhadu se neopravi, 1 000 Kc uz ano. -/
theorem revision_examples :
    let estimated : Receivable := { amount := ⟨50000, 10500⟩, written := some 36300, estimated := true }
    [estimated.after (.corrected (some (30999 * 121 / 100)) false), estimated.after (.corrected (some (31000 * 121 / 100)) false)].map
      (·.reduction.base) = [30000, 31000] := by decide +kernel

/-- Zneni § 46 podle dne plneni a dne opravy. -/
theorem wording_examples :
    [(dayOf 2024 12 31, dayOf 2027 1 1), (dayOf 2025 1 1, dayOf 2026 12 31), (dayOf 2025 1 1, dayOf 2027 1 1)].map
      (fun (supplied, corrected) => wording supplied corrected) = [.until2024, .from2025, .from2027] := by decide +kernel

/-- § 46 odst. 1: duvody podle pismen f) az i) zavedla az novela od roku 2025. -/
theorem available_examples :
    [Ground.enforcement, .exhausted, .insolvency, .estate, .estimate, .unfiled, .otherExhausted, .otherEnforcement, .reminders].map
      (fun g => (g.available .until2024, g.available .from2025)) =
      [(true, true), (true, true), (true, true), (true, true), (true, true), (false, true), (false, true), (false, true), (false, true)] := by
  decide

/-- § 46 odst. 1 pism. g): exekuce mohla skoncit nejdriv v roce pred rokem splatnosti. -/
theorem recent_examples :
    [dayOf 2024 12 31, dayOf 2025 1 1, dayOf 2027 3 5].map (recent · (dayOf 2026 5 1)) = [false, true, true] := by decide +kernel

/-- § 46 odst. 9: v letech 2025 a 2026 patri oprava po dvou vyzvach do posledniho obdobi roku, ve kterem se podminky splnily. -/
theorem on_time_examples :
    let last := containing (dayOf 2026 12 31) false
    [(dayOf 2026 6 1, dayOf 2026 12 5), (dayOf 2026 6 1, dayOf 2026 11 5), (dayOf 2025 6 1, dayOf 2026 12 5)].map
      (fun (met, corrected) => (onTime .from2025 met corrected last, onTime .from2027 met corrected last)) =
      [(true, true), (false, true), (false, true)] := by decide +kernel

/-- § 46f odst. 1: snizeni zakladu patri ke dni doruceni dokladu, zvyseni ke dni skutecnosti. -/
theorem effective_examples :
    [(some (dayOf 2026 3 5), true), (none, true), (some (dayOf 2026 3 5), false)].map
      (fun (delivered, decrease) => ymd (effective (dayOf 2026 1 5) delivered decrease)) =
      [(2026, 3, 5), (2026, 1, 5), (2026, 1, 5)] := by decide +kernel

/-- § 46 odst. 6: rizeni, ktere celou dobu bezelo vedle delsiho, lhutu neprodlouzi. O den delsi ji posune o ten jediny den a
rizeni zahajene v posledni den lhuty ji prodlouzi jeste cele. -/
theorem extended_examples :
    let june := containing (dayOf 2025 6 13) false
    let last (xs : List Proceeding) := (limit june correctionYears xs).map (ymd ·.nominal)
    [last [⟨dayOf 2026 1 1, some (dayOf 2026 1 20)⟩, ⟨dayOf 2026 1 5, some (dayOf 2026 1 10)⟩],
      last [⟨dayOf 2026 1 1, some (dayOf 2026 1 20)⟩, ⟨dayOf 2026 1 5, some (dayOf 2026 1 21)⟩],
      last [⟨dayOf 2028 7 1, some (dayOf 2028 7 10)⟩]] =
      [some (2028, 7, 21), some (2028, 7, 22), some (2028, 7, 11)] := by decide +kernel

/-- § 42 a § 46b odst. 2: oprava ceny meni zaklad i dan pohledavky. Maly rozdil se nechava byt jen u kvalifikovaneho odhadu. -/
theorem after_examples :
    let c : Receivable := { amount := ⟨50000, 10500⟩, written := some 36300 }
    let small : Event := .corrected (some (30999 * 121 / 100)) false
    let show' (c : Receivable) := (c.reduction.base, c.reduction.tax)
    show' (c.after small) = (30999, 650979 / 100) ∧ show' ({ c with estimated := true }.after small) = (30000, 6300) ∧
      show' ({ c with written := some 60500 }.after (.repriced ⟨-10000, -2100⟩)) = (40000, 8400) := by decide +kernel

attribute [law_rule] wording Ground.available longEnforcement shortEnforcement longEstimate shortEstimate longReminder shortReminder
  smallClaim2026 smallClaim yearlyClaims2026 yearlyClaims correctionYears additionalYears smallestRevision issueDays yearsAfter thirdMonth
  Ground.waiting recent smallEnough withinYear onTime extended limit issueLimit effective Receivable.lost Receivable.portion Receivable.after movements

end CzLaw.Dph.NedobytnePohledavky
