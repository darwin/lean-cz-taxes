import CzViews.Zdp.Dpfo.Stock
import CzLaw.Zdp.Dpfo.TaxBase

/-! Hypotezy nad tytmiz dolozenymi platbami. Penize na uctu urcuje vzdy Event.cash. -/

namespace CzViews.Zdp.Dpfo.Contracts
open CzLaw.Zdp.Dpfo

inductive Policy where
  | mechanism | portfolio | expiry | premiumYear | closure | price | allCosts
  deriving DecidableEq

def policies : List Policy := [.mechanism, .portfolio, .expiry, .premiumYear, .closure, .price, .allCosts]

private def support (policy : Policy) : Source :=
  let (anchor, scope) := match policy with
    | .mechanism => ("druh-příjmu", "Pokyn GFŘ D-59 připouští nehmotnou věc. Zařazení konkrétního plnění nedokládá.")
    | .portfolio => ("druh-příjmu", "Historické stanovisko MF z roku 2002 předchází změně druhů příjmů.")
    | .premiumYear => ("rok-vypsané-opce", "KV 563/18.03.20 řeší převod věci. Použití na odkup je analogie.")
    | .closure => ("rok-vypsané-opce", "Srovnání s okamžikem uzavření podle Taxera. Chybí přímá úřední opora.")
    | .price => ("přiřazení-a-uplatnění-opce", "§ 10 odst. 5 řeší výdaje. Přijatou prémii výslovně neřeší.")
    | .expiry | .allCosts => ("propadlá-opce", "Taxomat a Taxero se rozcházejí. Ověřte vztah výdaje k příjmu.")
  ⟨"doc/derivaty.md#" ++ anchor, "2026-12-20", scope⟩

-- MODEL: [derivatives.contracts.mechanism] Prevod prava patri do bodu 3, ostatni penezni vyporadani do zbytkoveho druhu.
-- Otevrenou vypsanou premii pocitame pri platbe, cenu drzeneho prava do vyporadani odkladame.
-- Pri potvrzenem pomernem deleni pripadne halerovy zbytek zbyvajicim kusum.
-- U dolozeneho prevodu ve vsech vetvich ocenime opci pri nakupu, vydaj priradime k prijmu z prevodu.
-- MODEL: [derivatives.contracts.portfolio] Kontrolni pokus pocita jeden zdanitelny druh mimo kryptoaktiva.
-- MODEL: [derivatives.contracts.expiry] Pokus zahrne i naklad samostatne propadle opce do zbytkoveho druhu v roce expirace.
-- MODEL: [derivatives.contracts.premium-year] Odkup vypsane opce priradime zpet k prijate premii.
-- MODEL: [derivatives.contracts.closure] Pokus soustredi platby vcetne dennich vyrovnani do roku uzavreni.
-- MODEL: [derivatives.contracts.price] Pri prevodu akcii se premie projevi jen u konkretni davky.
-- MODEL: [derivatives.contracts.all-costs] Kontrolni pokus zahrne propadlou premii do spolecneho druhu v roce expirace.
def Policy.spec (choice : Policy) : ViewSpec :=
  let (slug, title, premise) := match choice with
    | .mechanism => ("mechanism", "Podle plnění",
      "Převod práva sdílí bod 3 s kryptoaktivy. Prémie a definitivní plnění bez převodu patří do zbytkového druhu.")
    | .portfolio => ("portfolio", "Společný zdanitelný druh",
      "Kontrolní součet všech derivátů bez osvobození, odděleně od převodů kryptoaktiv a dalších zbytkových příjmů.")
    | .price => ("price", "Prémie u akcií",
      "Prémie patří pouze k dávce akcií. U nákupu mění cenu, u prodeje zvýší tržbu nebo tvoří výdaj.")
    | .premiumYear => ("premium-year", "Odkup k roku prémie",
      "Odkup vypsané opce včetně poplatku přiřazujeme k původní prémii.")
    | .closure => ("closure", "V roce uzavření",
      "Veškerá plnění a výdaje pozice soustředíme do roku uzavření, včetně definitivních denních vyrovnání futures.")
    | .allCosts => ("all-costs", "Společně i s propadlou prémií",
      "Kontrolní součet všech derivátů bez osvobození včetně výdaje na propadlou koupenou opci v roce expirace.")
    | .expiry => ("expiry", "Včetně propadlé prémie",
      "Stejně jako podle plnění, navíc s výdajem za izolovanou propadlou opci ve zbytkovém druhu v roce expirace.")
  { id := "derivatives.contracts." ++ slug
    question := "derivatives.contracts"
    title, premise, revision := if choice == .expiry then 5 else 4, years := CzLaw.Zdp.Dpfo.Params.all.map (·.year)
    support := if choice == .mechanism then "hypoteza" else "modelovyPokus"
    sources := [support choice, ⟨"doc/derivaty.md#převod-koupeného-práva", "2026-12-20",
      "Při doloženém převodu přiřazujeme pořizovací cenu a související poplatky k příjmu z převodu."⟩,
      ⟨"doc/derivaty.md#období", "2026-12-20",
      "Kontrola znění pro jednotlivé roky. Žádná větev sama nepotvrzuje přípustnost postupu."⟩]
    rules := [``DerivativeIncome.gain, ``DerivativeIncome.afterExemption, ``partial10, ``otherTaxableIncome] }

/-- Pokusy, ktere uplatni i cenu opce propadle bez prijmu. -/
def Policy.countsExpired (policy : Policy) := policy == .expiry || policy == .allCosts

def Position.expiredLong (p : Position) := !p.written && p.endsWith "expirace"

def Position.spans (p : Position) := p.events.any fun e =>
  e.year != p.opening.year || e.fees.any (·.paid.year.toInt != (p.opening.year : Int))

def Position.checkPrior (p : Position) (year : Nat) : Bool :=
  !p.future && (p.closing.any (·.year != p.opening.year) || p.opening.year != year || (!p.physical && p.spans))

def Position.buyback (p : Position) := p.written && p.endsWith "uzavreni"

def available (positions : List Position) : List Policy :=
  policies.filter fun
    | .expiry => positions.any Position.expiredLong
    | .allCosts => positions.any Position.expiredLong && positions.any (·.endsWith "prevod")
    | .premiumYear => positions.any (fun p => p.buyback && p.spans)
    | .closure => positions.any fun p => !p.physical && (p.spans || p.closing.isNone)
    | .price => positions.any Position.physical
    | _ => true

inductive Kind where
  | transfer | residual | independent | denied | stock | deferred
  deriving DecidableEq

structure Entry where
  id : String
  event : String
  contract : String
  action : String
  year : Nat
  kind : Kind
  amount : DerivativeIncome

def Position.attaches (p : Position) (policy : Policy) := p.physical && policy == .price

def Position.classify (p : Position) (policy : Policy) : Kind :=
  if p.closing.isNone && (policy == .closure || (!p.future && !p.written)) then .deferred
  else if p.attaches policy then .stock
  else if p.physical && !p.written then .denied
  else if p.expiredLong && !policy.countsExpired then .denied
  else if policy == .portfolio || policy == .allCosts then .independent
  else if p.endsWith "prevod" then .transfer
  else .residual

/-- Cena drzeneho prava ceka na vyporadani. Kdo propadlou premii uplatni, uplatni ji proto v roce expirace. -/
def Position.taxYear (p : Position) (policy : Policy) (paid : Nat) : Nat :=
  match p.closing with
  | none => paid
  | some c =>
    if c.action == "prevod" || (!p.physical && policy == .closure) || (p.expiredLong && policy.countsExpired) then c.year
    else if policy == .premiumYear && p.buyback then p.opening.year
    else paid

def Position.entries (p : Position) (policy : Policy) : List Entry :=
  p.events.flatMap fun e =>
    let k := if p.physical && e.id != p.opening.id then Kind.stock else p.classify policy
    let key := if p.divided && (e.id == p.opening.id || e.action == "denni") then
      e.id ++ "@" ++ ((p.closing.map (·.id)).getD "") else e.id
    ⟨key, e.id, e.contract, e.action, p.taxYear policy e.year, k, ⟨e.received, e.spent⟩⟩ ::
    e.fees.map fun f => ⟨key ++ "." ++ f.id, e.id, e.contract, "poplatek",
      p.taxYear policy f.paid.year.toInt.toNat, k, ⟨0, f.cost⟩⟩

structure Projection where
  policy : Policy
  year : Nat
  entries : List Entry
  saved : Option String
  positions : List Position
  lots : List Lot

def project (year : Nat) (positions : List Position) (additional : DerivativeIncome) (policy : Policy)
    (saved : Option String) : Except String Projection := do
  let mut lots := []
  for p in positions do
    if p.physical then lots := (← p.lot (p.attaches policy)) :: lots
    -- Drivejsi nabyti lze dolozit pro cenu a dobu drzby. Dan za takovy rok nepocitame.
    let outside (day : Std.Time.PlainDate) := (!p.physical && day.year.toInt < 2020) || day.year.toInt > 2027
    for e in p.events do
      if outside e.paid then throw s!"{e.id}.den: platba mimo podporované roky 2020–2027"
      if let some f := e.fees.find? (outside ·.paid) then
        throw s!"{e.id}.nakladyKontraktu.{f.id}.den: poplatek mimo podporované roky 2020–2027"
  let rows := positions.flatMap (·.entries policy)
  let other : List Entry := if additional.proceeds == 0 && additional.cost == 0 then []
    else [⟨"broker.dalsiZbytkove", "", "", "další příjmy", year, .residual, additional⟩]
  return ⟨policy, year, rows ++ other, saved, positions, lots.reverse⟩

def Projection.inKind (p : Projection) (kind : Kind) :=
  p.entries.filter fun e => e.kind == kind && e.year == p.year

def Projection.total (p : Projection) (kind : Kind) : DerivativeIncome :=
  let rows := p.inKind kind
  ⟨(rows.map (·.amount.proceeds)).sum, (rows.map (·.amount.cost)).sum⟩

def Projection.separate (p : Projection) : List DerivativeIncome :=
  [Kind.residual, .independent].filterMap fun k =>
    if (p.inKind k).isEmpty then none
    else if k == .residual then some ((p.total k).afterExemption p.year) else some (p.total k)

/-- Prevody prava se setkaji s neosvobozenou casti ostatnich prevodu tehoz bodu pred omezenim vydaju. -/
def Projection.apply (p : Projection) (t : Taxpayer) : Taxpayer :=
  { t with other := { t.other with
    derivatives := p.separate
    crypto := t.other.crypto.withTaxable (p.total .transfer) } }

theorem transfer_limit (p : Projection) (t : Taxpayer) :
    (p.apply t).other.crypto.withinLimit cryptoExemptLimit = t.other.crypto.withinLimit cryptoExemptLimit :=
  Transfers.limit_unchanged _ _ _

theorem premium_once (p : Position) (policy : Policy) :
    p.classify policy = .stock ↔ p.attaches policy = true := by
  have noStock : p.closing.isNone = true → p.attaches policy = false := by
    intro h
    simp [Position.attaches, Position.physical, Position.endsWith, Option.isNone_iff_eq_none.mp h]
  unfold Position.classify
  split <;> simp_all
  repeat' first | split | simp_all

theorem excluded_expiry (p : Position) (h : p.expiredLong = true) :
    p.classify .mechanism = .denied ∧ p.classify .portfolio = .denied := by
  have closed : p.closing.isNone = false := by
    unfold Position.expiredLong Position.endsWith at h
    cases hc : p.closing <;> simp_all
  simp [Position.classify, Position.attaches, Policy.countsExpired, h, closed]

/-- Presne castky se pri rozdeleni do libovolne rady ruznych let zapocitaji prave jednou. -/
def Entry.inYear (e : Entry) (year : Nat) (value : DerivativeIncome → Rat) : Rat :=
  if e.year == year then value e.amount else 0

private theorem entry_sum (e : Entry) (years : List Nat) (distinct : years.Nodup)
    (value : DerivativeIncome → Rat) :
    (years.map (fun y => e.inYear y value)).sum = if e.year ∈ years then value e.amount else 0 := by
  induction years with
  | nil => simp
  | cons y ys ih =>
    obtain ⟨hy, hys⟩ := List.nodup_cons.mp distinct
    rw [List.map_cons, List.sum_cons, ih hys]
    by_cases h : e.year = y
    · simp [Entry.inYear, h, hy, Rat.add_zero]
    · simp [Entry.inYear, h, Rat.zero_add]

private theorem sum_years_add (years : List Nat) (f g : Nat → Rat) :
    (years.map (fun y => f y + g y)).sum = (years.map f).sum + (years.map g).sum := by
  induction years with
  | nil => simp [Rat.add_zero]
  | cons y ys ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    ac_rfl

theorem allocation_conserved (items : List Entry) (years : List Nat) (distinct : years.Nodup)
    (value : DerivativeIncome → Rat) (covered : ∀ e ∈ items, e.year ∈ years) :
    (years.map (fun y => (items.map (·.inYear y value)).sum)).sum =
      (items.map (fun e => value e.amount)).sum := by
  induction items with
  | nil =>
    clear distinct covered
    simp only [List.map_nil, List.sum_nil]
    induction years with
    | nil => rfl
    | cons y ys ih => simp only [List.map_cons, List.sum_cons, ih, Rat.zero_add]
  | cons e tail ih =>
    have he := covered e (by simp)
    specialize ih (fun x hx => covered x (List.mem_cons_of_mem _ hx))
    simp only [List.map_cons, List.sum_cons]
    rw [sum_years_add years (fun y => e.inYear y value) (fun y => (tail.map (·.inYear y value)).sum),
        entry_sum e years distinct value, ih]
    simp [he]

/-- Kupni cena i poplatky prevodu patri prave do jednoho roku libovolne rady pokryvajici prijem. Totez plati pro cenu
propadle opce ve vykladech, ktere ji uplatni. -/
theorem settled_once (p : Position) (policy : Policy) (years : List Nat) (c : Event) (close : p.closing = some c)
    (settled : c.action = "prevod" ∨ (p.expiredLong = true ∧ policy.countsExpired = true))
    (distinct : years.Nodup) (covered : c.year ∈ years) :
    (years.map (fun y => ((p.entries policy).map (·.inYear y DerivativeIncome.cost)).sum)).sum =
      ((p.entries policy).map (·.amount.cost)).sum := by
  apply allocation_conserved _ _ distinct
  intro item h
  simp only [Position.entries, List.mem_flatMap, List.mem_cons, List.mem_map] at h
  obtain ⟨e, _, rfl | ⟨f, _, rfl⟩⟩ := h <;> rcases settled with h | ⟨h, k⟩ <;> simp [Position.taxYear, *]

theorem payments_preserved (p : Position) (a b : Policy) :
    (p.entries a).map (·.amount) = (p.entries b).map (·.amount) := by
  simp [Position.entries, List.map_flatMap, Function.comp_def]

end CzViews.Zdp.Dpfo.Contracts
