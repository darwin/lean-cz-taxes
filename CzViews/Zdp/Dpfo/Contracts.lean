import CzViews.Zdp.Dpfo.Events
import CzLaw.Zdp.Dpfo.Model

/-! Hypotezy nad tytmiz dolozenymi platbami. Penize na uctu urcuje vzdy Event.cash. -/

namespace CzViews.Zdp.Dpfo.Contracts
open CzLaw.Zdp.Dpfo

inductive Policy where
  | mechanism | portfolio | expiry
  deriving DecidableEq

def policies : List Policy := [.mechanism, .portfolio, .expiry]

-- MODEL: [derivatives.contracts.mechanism] Prevod prava patri do bodu 3, ostatni penezni vyporadani do zbytkoveho druhu.
-- MODEL: [derivatives.contracts.portfolio] Kontrolni pokus pocita jeden zdanitelny druh mimo kryptoaktiva.
-- MODEL: [derivatives.contracts.expiry] Pokus zahrne i naklad samostatne propadle opce do zbytkoveho druhu.
def Policy.spec (choice : Policy) : ViewSpec :=
  let (slug, title, premise) := match choice with
    | .mechanism => ("mechanism", "Podle plnění",
      "Převod práva sdílí bod 3 s kryptoaktivy. Prémie a definitivní plnění bez převodu patří do zbytkového druhu.")
    | .portfolio => ("portfolio", "Společný zdanitelný druh",
      "Kontrolní součet všech derivátů bez osvobození, odděleně od převodů kryptoaktiv a dalších zbytkových příjmů.")
    | .expiry => ("expiry", "Včetně propadlé prémie",
      "Stejně jako podle plnění, navíc s výdajem za izolovanou propadlou opci ve zbytkovém druhu.")
  { id := "derivatives.contracts." ++ slug
    question := "derivatives.contracts"
    title, premise, revision := 1, years := [2025, 2026, 2027]
    support := if choice == .mechanism then "hypoteza" else "modelovyPokus"
    sources := [⟨"doc/otazky.md#17-deriváty-v--10", "2026-12-20",
      "Otázka 17. Ani historické stanovisko k zápočtu, ani pokyn GFŘ D-59 nerozhodují celý případ."⟩]
    rules := [``DerivativeIncome.gain, ``DerivativeIncome.afterExemption, ``partial10, ``otherTaxableIncome] }

def Position.expiredLong (p : Position) := !p.written && p.closing.action == "expirace"

def available (positions : List Position) : List Policy :=
  policies.filter fun c => c != .expiry || positions.any Position.expiredLong

inductive Kind where
  | transfer | residual | independent | denied
  deriving DecidableEq

structure Entry where
  id : String
  event : String
  contract : String
  action : String
  year : Nat
  kind : Kind
  amount : DerivativeIncome

def Position.classify (p : Position) (policy : Policy) : Kind :=
  if p.expiredLong && policy != .expiry then .denied
  else if policy == .portfolio then .independent
  else if p.closing.action == "prevod" then .transfer
  else .residual

def Position.entries (p : Position) (policy : Policy) : List Entry :=
  let k := p.classify policy
  p.events.flatMap fun e =>
    ⟨e.id, e.id, e.contract, e.action, e.year, k, ⟨e.received, e.spent⟩⟩ ::
    e.fees.map fun f => ⟨e.id ++ "." ++ f.id, e.id, e.contract, "poplatek",
      f.paid.year.toInt.toNat, k, ⟨0, f.cost⟩⟩

structure Projection where
  policy : Policy
  year : Nat
  entries : List Entry
  saved : Option String

def project (year : Nat) (positions : List Position) (additional : DerivativeIncome) (policy : Policy)
    (saved : Option String) : Except String Projection := do
  for p in positions do
    if p.physical then throw s!"{p.opening.contract}: převod akcií vyžaduje samostatné posouzení."
    if p.events.any (fun e => e.year != year || e.fees.any (·.paid.year.toInt != (year : Int))) then
      throw s!"{p.opening.contract}: doložte historii ostatních období."
  let rows := positions.flatMap (·.entries policy)
  let other : List Entry := if additional.proceeds == 0 && additional.cost == 0 then []
    else [⟨"broker.dalsiZbytkove", "", "", "další příjmy", year, .residual, additional⟩]
  return ⟨policy, year, rows ++ other, saved⟩

def Projection.inKind (p : Projection) (kind : Kind) :=
  p.entries.filter fun e => e.kind == kind && e.year == p.year

def Projection.total (p : Projection) (kind : Kind) : DerivativeIncome :=
  let rows := p.inKind kind
  ⟨(rows.map (·.amount.proceeds)).sum, (rows.map (·.amount.cost)).sum⟩

def Projection.separate (p : Projection) : List DerivativeIncome :=
  [Kind.residual, .independent].filterMap fun k =>
    if (p.inKind k).isEmpty then none
    else if k == .residual then some (p.total k).afterExemption else some (p.total k)

/-- Prevody prava se setkaji s neosvobozenou casti ostatnich prevodu tehoz bodu pred omezenim vydaju. -/
def Projection.apply (p : Projection) (t : Taxpayer) : Taxpayer :=
  { t with other := { t.other with
    derivatives := p.separate
    crypto := t.other.crypto.withTaxable (p.total .transfer) } }

theorem transfer_limit (p : Projection) (t : Taxpayer) :
    (p.apply t).other.crypto.withinLimit cryptoExemptLimit = t.other.crypto.withinLimit cryptoExemptLimit :=
  Transfers.limit_unchanged _ _ _

theorem excluded_expiry (p : Position) (h : p.expiredLong = true) :
    p.classify .mechanism = .denied ∧ p.classify .portfolio = .denied := by
  simp [Position.classify, h]

end CzViews.Zdp.Dpfo.Contracts
