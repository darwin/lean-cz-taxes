import CzTax.Input

/-! Volba mezi zadanymi variantami vyplat. Tok v Kc pocitame presne vcetne haleru. -/

namespace CzTax.Linked
open Lean

structure PayoutGoal where
  minimum : Rat
  candidates : List String
  firms : List String
  deriving Inhabited

structure Offer where
  name : String
  flow : Option Rat
  gross : Int

structure Decision where
  goal : PayoutGoal
  base : String
  subject : String
  baseline : Option Rat
  offers : List Offer

namespace Decision

def complete (d : Decision) : Bool := d.baseline.isSome && d.offers.all (·.flow.isSome)

def increase (d : Decision) (o : Offer) : Option Rat := do return (← o.flow) - (← d.baseline)

def feasible (d : Decision) (o : Offer) : Bool :=
  (d.increase o).any (d.goal.minimum ≤ ·)

def optimal (d : Decision) (o : Offer) : Bool :=
  d.feasible o && d.offers.all fun p => !d.feasible p || decide (o.gross ≤ p.gross)

def winners (d : Decision) : List String :=
  if d.complete then (d.offers.filter d.optimal).map (·.name) else []

def common (first : Decision) (rest : List Decision) : List String :=
  first.winners.filter fun name => rest.all (·.winners.contains name)

/-- Zaruka pro konecny neprazdny vyber vetvi a dodane kandidaty. Nehodnoti spravnost vykladu. -/
theorem common_optimal {first : Decision} {rest : List Decision} {name : String}
    (h : name ∈ common first rest) (d : Decision) (hd : d ∈ first :: rest) :
    d.complete ∧ ∃ o ∈ d.offers, o.name = name ∧
      (∃ x, d.increase o = some x ∧ d.goal.minimum ≤ x) ∧
      ∀ p ∈ d.offers, d.feasible p → o.gross ≤ p.gross := by
  simp only [common, List.mem_filter, List.all_eq_true, List.contains_iff_mem] at h
  have hw : name ∈ d.winners := by
    rcases List.mem_cons.mp hd with rfl | hr
    · exact h.1
    · exact h.2 d hr
  unfold winners at hw
  split at hw
  · rename_i hc
    obtain ⟨o, ho, hn⟩ := List.mem_map.mp hw
    obtain ⟨ho, hot⟩ := List.mem_filter.mp ho
    simp only [optimal, Bool.and_eq_true, List.all_eq_true] at hot
    refine ⟨hc, o, ho, hn, ?_, ?_⟩
    · simpa [feasible, Option.any_eq_true] using hot.1
    · intro p hp hf
      simpa [hf] using hot.2 p hp
  · simp at hw

def json (d : Decision) : Json :=
  let best := d.winners
  let row (o : Offer) :=
    let why := if (d.increase o).isNone then some "Není známo, kolik zbude v základu nebo u kandidáta."
      else if !d.feasible o then some "Přírůstek nedosahuje cíle."
      else if !d.complete then some "Není známo, kolik zbude v jiné variantě."
      else if !best.contains o.name then some "Jiná možnost splní cíl s nižší výplatou."
      else none
    Json.mkObj [("nazev", toJson o.name), ("tok", toJson (o.flow.map amountJson)),
      ("prirustek", toJson ((d.increase o).map amountJson)), ("vyplaceno", toJson o.gross),
      ("splnuje", toJson ((d.increase o).map (fun _ => d.feasible o))), ("duvod", toJson why)]
  Json.mkObj [("zaklad", toJson d.base), ("subjekt", toJson d.subject), ("tokZakladu", toJson (d.baseline.map amountJson)),
    ("minimalniPrirustek", amountJson d.goal.minimum), ("firmy", toJson d.goal.firms),
    ("kandidati", toJson (d.offers.map row)), ("uplne", toJson d.complete), ("vitezove", toJson best)]

-- Poradi podle toho, kolik zbude, vcetne shod. Kandidaty parujeme podle nazvu, zaklad je zvlast.
private def sameAmounts (a b : Decision) (order : Bool) : Bool :=
  let pairs := (a.baseline, b.baseline) :: a.offers.map fun o =>
    (o.flow, (b.offers.find? (·.name == o.name)).bind (·.flow))
  let le (x y : Option Rat) := x.any fun a => y.any fun b => decide (a ≤ b)
  if order then pairs.all fun x => pairs.all fun y => le x.1 y.1 == le x.2 y.2
  else pairs.all fun x => x.1 == x.2

def summary (mode : String) (branches : List Decision) (expected : Nat) : Json := Id.run do
  let ok := branches.length == expected && !branches.isEmpty && branches.all complete
  let mut fields := [("korekce", toJson mode), ("uplne", toJson ok)]
  if let d :: ds := branches then
    if ok then
      let overlap := common d ds
      let same := ds.all fun b => b.winners.length == d.winners.length && b.winners.all d.winners.contains
      let unique := same && overlap.length == 1
      let status := if branches.any (·.winners.isEmpty) then "nesplnitelne"
        else if unique then "jediny" else if overlap.isEmpty then "rozdil" else "remiza"
      fields := fields ++ [("stav", toJson status), ("spolecni", toJson overlap),
        ("jedinySpolecny", toJson (if unique then overlap.head? else none)),
        ("shodaCastek", toJson (ds.all (sameAmounts d · false))),
        ("shodaPoradi", toJson (ds.all (sameAmounts d · true))), ("shodaVitezu", toJson same)]
  if !ok then fields := fields ++ [("stav", toJson "neuplne"), ("spolecni", .arr #[]), ("jedinySpolecny", .null)]
  return Json.mkObj fields

end Decision
end CzTax.Linked
