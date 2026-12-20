import CzTax.Linked.Inputs
import CzTax.Linked.Decision

/-! Konecny vyber hodnot nad jedinou variantou. -/

namespace CzTax.Linked
open Lean

structure Survey where
  name : String
  base : String
  subject : String
  goal : String
  groupBy : List String
  options : List (String × List Json)
  payout : Option PayoutGoal := none
  deriving Inhabited

def Survey.counts (s : Survey) : List Nat :=
  match s.payout with
  | some g => [1 + g.candidates.length]
  | none => s.options.map (·.2.length)

def checkCount (path : String) (counts : List Nat) : Except String Unit := do
  if counts.prod > 1024 then
    throw s!"{path}: {String.intercalate " × " (counts.map toString)} = {counts.prod} překračuje 1 024 kombinací. Zužte výběr."

private def investments := ["ostatni", "volbaVykladu", "broker", "tokBrokera", "tok", "dalsiTok",
  "kapital", "samostatnyZaklad", "zapocetZahranicniDane", "zahranicniDividenda"]

def grouped (input : Json) (id : String) : Bool :=
  (input.getObjVal? id >>= (·.getObjVal? "broker") >>= (·.getObjVal? "kontrakty")).isOk ||
  (input.getObjVal? id >>= (·.getObjVal? "ostatni") >>= (·.getObjVal? "skupinyDerivatu")).isOk

private def portfolio (input : Json) (id : String) : Fields :=
  match input.getObjVal? id with
  | .ok (.obj fields) => fields.toList.filter fun (k, _) => investments.contains k
  | _ => []

def Survey.combinations (s : Survey) : List Fields :=
  s.options.foldl (init := [[]]) fun acc (key, values) =>
    acc.flatMap fun pairs => values.map fun v => (key, v) :: pairs

def choose (input : Json) (pairs : Fields) : Json :=
  pairs.foldl (init := input) fun acc (path, value) =>
    let patch := (path.splitOn ".").foldr (fun k v => Json.mkObj [(k, v)]) value
    mergePatch acc patch

private def sameKind (key : String) (sample v : Json) : Bool :=
  if key.contains ".mzda." then
    match v with
    | .arr #[a, b] => (natValue a).isSome && (natValue b).isSome
    | _ => (natValue v).isSome
  else match sample, v with
    | .str _, .str _ | .num _, .num _ | .bool _, .bool _ | .arr _, .arr _ => true
    | _, _ => false

def surveys (root : InputObj) (r : Registry) (variants : Fields) (creditInvestor : Option String := none) :
    Except String (List Survey) := do
  let .arr defs := root.field "pruzkumy" (.arr #[]) | throw "$.pruzkumy musí být seznam"
  let mut result : List Survey := []
  for (definition, index) in defs.toList.zipIdx do
    let a ← inputObj s!"$.pruzkumy[{index}]" definition
      ["nazev", "zaklad", "volby", "subjekt", "cil", "seskupitPodle", "kandidati", "firmy", "minimalniPrirustek"]
    let name ← label a "nazev"
    if result.any (·.name == name) then throw s!"{a.path}.nazev: opakovaný průzkum"
    let base ← label a "zaklad"
    let some input := variants.lookup base | throw s!"{a.path}.zaklad: neznámá varianta"
    let subject ← label a "subjekt"
    unless ["osoba", "domacnost"].contains ((r.lookup subject).getD "") do
      throw s!"{a.path}.subjekt: vyberte osobu nebo domácnost"
    let goal ← label a "cil"
    unless ["nejnizsiDan", "nejvyssiCistyPrijem", "nejnizsiVyplata"].contains goal do
      throw s!"{a.path}.cil: vyberte nejnizsiDan, nejvyssiCistyPrijem nebo nejnizsiVyplata"
    if goal == "nejnizsiVyplata" then
      unless r.lookup subject == some "osoba" do throw s!"{a.path}.subjekt: vyberte osobu"
      if has a "seskupitPodle" || a.field "volby" (.arr #[]) != .arr #[] then
        throw s!"{a.path}: k cíli nejnizsiVyplata zadejte jen pojmenované kandidáty bez dalších voleb"
      unless has a "minimalniPrirustek" do throw s!"{a.path}.minimalniPrirustek: zadejte hranici cíle"
      let minimum ← centAmount a "minimalniPrirustek"
      let candidates ← references a "kandidati" ((variants.map Prod.fst).erase base)
      let firms ← references a "firmy" (ids r "firma")
      if candidates.isEmpty then throw s!"{a.path}.kandidati: vyjmenujte kandidáty"
      if firms.isEmpty then throw s!"{a.path}.firmy: vyjmenujte firmy"
      for title in candidates do
        let some data := variants.lookup title | throw s!"{a.path}.kandidati: chybí {title}"
        if portfolio data subject != portfolio input subject then
          throw s!"{a.path}.kandidati: {title} mění soukromé investice, tok nebo výklad. Opravte je v samostatném porovnání."
      result := ⟨name, base, subject, goal, [], [], some ⟨minimum, candidates, firms⟩⟩ :: result
      continue
    if ["kandidati", "firmy", "minimalniPrirustek"].any (has a) then
      throw s!"{a.path}: výčet kandidátů, firem a minimální přírůstek patří k cíli nejnizsiVyplata"
    let .arr choices := a.field "volby" .null | throw s!"{a.path}.volby: očekávám seznam"
    if choices.isEmpty then throw s!"{a.path}.volby nesmí být prázdné"
    let mut options : List (String × List Json) := []
    for (choice, i) in choices.toList.zipIdx do
      let c ← inputObj s!"{a.path}.volby[{i}]" choice ["pole", "hodnoty"]
      let key ← label c "pole"
      let parts := key.splitOn "."
      if !parts.all identifier || parts.length < 2 || options.any (fun (k, _) =>
          k == key || k.startsWith (key ++ ".") || key.startsWith (k ++ ".")) then
        throw s!"{c.path}.pole: neplatné nebo překrývající se cesty"
      if let id :: field :: tail := parts then
        if r.lookup id == some "osoba" && (field == "volbaVykladu" ||
            (field == "ostatni" && (tail.isEmpty || tail.head? == some "skupinyDerivatu")) ||
            ((grouped input id || creditInvestor == some id) && investments.contains field)) then
          throw s!"{c.path}.pole: {key} nelze měnit v průzkumu. Zachovejte stejný výklad a investice."
      let .ok sample := parts.foldlM (fun v k => v.getObjVal? k) input
        | throw s!"{c.path}.pole: pole {key} v základu chybí"
      let .arr values := c.field "hodnoty" .null | throw s!"{c.path}.hodnoty: očekávám seznam"
      if values.isEmpty || !values.all (sameKind key sample) then throw s!"{c.path}.hodnoty: ověřte typ voleb pro {key}"
      if (values.toList.map Json.compress).eraseDups.length != values.size then throw s!"{c.path}.hodnoty: opakovaná volba"
      options := (key, values.toList) :: options
    let groupBy ← if has a "seskupitPodle" then references a "seskupitPodle" (options.map Prod.fst) else pure []
    result := ⟨name, base, subject, goal, groupBy, options.reverse, none⟩ :: result
  return result.reverse

end CzTax.Linked
