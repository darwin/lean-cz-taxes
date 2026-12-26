import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.Preneseni — tuzemske preneseni danove povinnosti

U vybranych plneni mezi dvema platci neprizna dan dodavatel, ale prijemce. Dodavatel uvede jen hodnotu plneni.
Prijemce dan dopocita sam a podle svych podminek ji zaroven odecte.
-/

namespace CzLaw.Dph.Preneseni

open Std.Time DanovyRad.Deadlines Tuzemsko

/-- Predmet plneni, u ktereho preneseni zavadi zakon, nebo podle § 92f narizeni vlady.
-- MODEL: [vat.reverse-subject] zatrideni prace podle CZ-CPA, zbozi podle celniho sazebniku i to, ze dodani nemovite
-- veci je na zaklade volby nebo rozhodnuti zdanitelne, doklada vstup. -/
inductive Subject where
  | gold | goldAgency | property | construction | workers | scrap | collateral | retention
  | allowances | crops | metals | phones | circuits | computers | consoles | certificates | electricity | gas | telecom
  deriving DecidableEq, Repr

/-- § 2 odst. 2 a 3 narizeni vlady c. 361/2014 Sb.: vybrane zbozi, u ktereho rozhoduje cena. -/
def selected : Subject → Bool
  | .crops | .metals | .phones | .circuits | .computers | .consoles => true
  | _ => false

/-- § 2 odst. 2 narizeni vlady c. 361/2014 Sb. -/
def selectedLimit : Int := 100000

/-- Okolnosti, ktere o rezimu rozhoduji. Vsechny doklada vstup. -/
structure Supply where
  subject : Subject
  /-- Dodavatel i prijemce jsou ke dni uskutecneni zverejneni jako platci. -/
  payers : Bool
  /-- Prijemce jedna jako osoba povinna k dani, a to i v den uplaty predem. -/
  acting : Bool
  /-- Nuceny prodej obchodniho majetku. -/
  forced : Bool
  /-- § 2 odst. 5 narizeni vlady c. 361/2014 Sb.: pisemna dohoda stran o pouziti rezimu u vybraneho zbozi.
  -- MODEL: [vat.reverse-agreement] prijimame ji i u zakladu presne 100 000 Kc. Narizeni mluvi o nizsi castce, informace GFR
  -- o castce, ktera limit neprekroci. -/
  agreed : Bool
  /-- Zaklad dane veskereho vybraneho zbozi v plneni. -/
  total : Rat
  deriving Repr

inductive Obstacle where
  | status | capacity | forced | limit
  deriving DecidableEq, Repr

/-- § 92a odst. 1 az 4 a 6, § 92b az § 92f a § 2 narizeni vlady: duvod, proc se preneseni nepouzije. Bez nej dan
priznava prijemce. Nuceny prodej rezim vylucuje od roku 2025, do te doby se u nemovite veci naopak pouzil.
-- MODEL: [vat.reverse-total] za jedno plneni vybraneho zbozi povazujeme polozky na jednom danovem dokladu. -/
def obstacle (d : PlainDate) (s : Supply) : Option Obstacle :=
  if !s.payers then some .status
  else if !s.acting then some .capacity
  else if s.forced && 2025 ≤ d.year.toInt then some .forced
  else if selected s.subject && !s.agreed && s.total ≤ (selectedLimit : Rat) then some .limit
  else none

/-- § 92a odst. 1 a 7, § 37a odst. 1 a 2: hodnota plneni patri ke dni uskutecneni. Uplaty predem se nezdanuji.
Pokud uz z nektere vznikla dan v beznem rezimu, preneseni se tyka jen zbytku zakladu a pripadny preplatek se vraci
v beznem rezimu. -/
def settlement (d : PlainDate) (value : Rat) (taxed : List Posting) : List Posting :=
  let rest := remaining value (taxed.map (·.amount.base))
  if rest < 0 then refund d false (-rest) taxed.reverse
  else if rest = 0 then [] else [⟨d, 0, ⟨rest, 0⟩, "preneseni", none⟩]

/-- Kod predmetu plneni z ciselniku kontrolniho hlaseni. Kod 3a patri nucenemu prodeji nemovite veci do roku 2024. -/
def code (s : Supply) : String :=
  match s.subject with
  | .gold => "1" | .goldAgency => "1a" | .property => if s.forced then "3a" else "3"
  | .construction => "4" | .workers => "4a" | .scrap => "5" | .collateral => "6" | .retention => "7"
  | .allowances => "11" | .crops => "12" | .metals => "13" | .phones => "14" | .circuits => "15"
  | .computers => "16" | .consoles => "17" | .certificates => "18" | .electricity => "19" | .gas => "20"
  | .telecom => "21"

/-- Dan prizna prijemce jen mezi platci, kdyz jedna jako osoba povinna k dani. -/
theorem between_payers (d : PlainDate) (s : Supply) (h : obstacle d s = none) : s.payers = true ∧ s.acting = true := by
  unfold obstacle at h
  cases hp : s.payers <;> cases ha : s.acting <;> simp_all

/-- Zvyseni ceny nikoho z preneseni nevyradi. Hranice proto muze rezim jen prinest, ne odebrat. -/
theorem limit_monotone (d : PlainDate) (s : Supply) (more : Rat) (hm : s.total ≤ more) (h : obstacle d s = none) :
    obstacle d { s with total := more } = none := by
  unfold obstacle at h ⊢
  cases hp : s.payers <;> cases ha : s.acting <;> cases hf : s.forced <;> cases hs : selected s.subject <;>
    cases hg : s.agreed <;> simp_all <;> grind

/-- Uplaty zdanene v beznem rezimu a zbytek v preneseni daji dohromady cenu bez dane. -/
theorem settlement_base (d : PlainDate) (value : Rat) (taxed : List Posting)
    (h : (taxed.map (·.amount.base)).sum ≤ value) :
    ((taxed ++ settlement d value taxed).map (·.amount.base)).sum = value := by
  have hn : ¬remaining value (taxed.map (·.amount.base)) < 0 := by unfold remaining; grind
  have whole := once value (taxed.map (·.amount.base))
  by_cases hz : remaining value (taxed.map (·.amount.base)) = 0
  · have closed : settlement d value taxed = [] := by simp [settlement, hz]
    rw [closed, List.append_nil]
    grind
  · simp only [settlement, hn, hz, ite_false, List.map_append, List.sum_append, List.map_singleton, List.sum_singleton]
    exact whole

/-- Dodavatel v preneseni vykaze hodnotu bez dane. -/
theorem supplier_untaxed (d : PlainDate) (value : Rat) (h : 0 ≤ value) :
    ∀ p ∈ settlement d value [], p.amount.tax = 0 := by
  have hn : ¬remaining value [] < 0 := by unfold remaining; grind
  intro p hp
  by_cases hz : remaining value [] = 0
  · simp [settlement, hz] at hp
  · simp only [settlement, List.map_nil, hn, hz, ite_false, List.mem_singleton] at hp
    rw [hp]

/-- Tataz plneni jako v beznem rezimu, jen dan z nich prizna prijemce. -/
def assumedBy (r : Record) : Record := { r with scope := .assumed }

private theorem moved_line (rs : List Record) (h : ∀ r ∈ rs, r.scope = .domestic ∧ r.input = false) (n m : Nat)
    (hl : ∀ r : Record, r.scope = .domestic → r.input = false → (line (assumedBy r) == m) = (line r == n)) :
    lineAmount (rs.map assumedBy) m = lineAmount rs n := by
  have same : (rs.map assumedBy).filter (line · == m) = (rs.filter (line · == n)).map assumedBy := by
    rw [List.filter_map]
    congr 1
    apply List.filter_congr
    intro r hr
    exact hl r (h r hr).1 (h r hr).2
  simp only [lineAmount, same, List.map_map]
  rfl

private theorem absent (rs : List Record) (n : Nat) (h : ∀ r ∈ rs, line r ≠ n) : lineAmount rs n = ⟨0, 0⟩ := by
  have : rs.filter (line · == n) = [] := by
    rw [List.filter_eq_nil_iff]
    intro r hr
    simpa using h r hr
  simp [lineAmount, this, Tuzemsko.sum]

/-- Preneseni nemeni celkovou dan. Prijemce prizna na radcich 10 a 11 presne tolik, kolik by jinak priznal dodavatel
na radcich 1 a 2, at jde o jakekoli doklady. -/
theorem same_tax (rs : List Record) (h : ∀ r ∈ rs, r.scope = .domestic ∧ r.input = false) :
    (balance (rs.map assumedBy)).output = (balance rs).output := by
  have own : ∀ r ∈ rs, line r = 1 ∨ line r = 2 := by
    intro r hr
    obtain ⟨hs, hi⟩ := h r hr
    unfold line
    by_cases hr : r.rate == standardRate <;> simp [hs, hi, hr]
  have theirs : ∀ r ∈ rs.map assumedBy, line r = 10 ∨ line r = 11 := by
    intro r hr
    obtain ⟨x, hx, rfl⟩ := List.mem_map.1 hr
    obtain ⟨_, hi⟩ := h x hx
    unfold line assumedBy
    by_cases hr : x.rate == standardRate <;> simp [hi, hr]
  have first := moved_line rs h 1 10 fun r hs hi => by
    unfold line assumedBy; by_cases hr : r.rate == standardRate <;> simp [hs, hi, hr]
  have second := moved_line rs h 2 11 fun r hs hi => by
    unfold line assumedBy; by_cases hr : r.rate == standardRate <;> simp [hs, hi, hr]
  have none1 (n : Nat) (hn : n ≠ 1 ∧ n ≠ 2) : lineAmount rs n = ⟨0, 0⟩ :=
    absent rs n fun r hr => by rcases own r hr with k | k <;> omega
  have none2 (n : Nat) (hn : n ≠ 10 ∧ n ≠ 11) : lineAmount (rs.map assumedBy) n = ⟨0, 0⟩ :=
    absent _ n fun r hr => by rcases theirs r hr with k | k <;> omega
  simp [balance, outputLines, first, second, none1, none2]
  omega

/-- Telefony za 80 000 a konzole za 90 000 Kc na jednom dokladu hranici presahnou spolecne, notebooky za 90 000 Kc
nebo presne za 100 000 Kc jen s pisemnou dohodou. Stavebni prace hranici nemaji. -/
theorem limit_examples :
    let s (subject : Subject) (total : Rat) (agreed : Bool) : Supply := ⟨subject, true, true, false, agreed, total⟩
    [s .phones 170000 false, s .computers 90000 false, s .computers 100000 false, s .computers 90000 true,
      s .computers 100000 true, s .construction 500 false].map (obstacle (dayOf 2026 7 1)) =
        [none, some .limit, some .limit, none, none, none] := by
  decide +kernel

/-- Nuceny prodej zdanovane stavby jinemu platci. Do konce roku 2024 dan prizna kupujici, od roku 2025 prodavajici. -/
theorem forced_examples :
    [2024, 2025].map (fun y => obstacle (dayOf y 6 1) ⟨.property, true, true, true, false, 0⟩) = [none, some .forced] := by
  decide +kernel

/-- Zaloha zdanena v beznem rezimu a cena 1 000 Kc. V preneseni zbyva 700 Kc bez dane i sazby, pri uplnem zaplaceni nic.
Preplatek 200 Kc se vraci se sazbou zalohy. -/
theorem settlement_examples :
    [300, 1000, 1200].map (fun (base : Rat) =>
      (settlement (dayOf 2026 3 5) 1000 [⟨dayOf 2026 2 1, 21, ⟨base, base * 21 / 100⟩, "zaloha", none⟩]).map
        fun x => (x.rate, x.amount.base, x.amount.tax)) = [[(0, 700, 0)], [], [(21, -200, -42)]] := by decide +kernel

attribute [law_rule] selected selectedLimit obstacle settlement

end CzLaw.Dph.Preneseni
