import CzTax.Linked.Inputs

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
  deriving Inhabited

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

def surveys (root : InputObj) (r : Registry) (variants : Fields) : Except String (List Survey) := do
  let .arr defs := root.field "pruzkumy" (.arr #[]) | throw "$.pruzkumy musí být seznam"
  let mut result : List Survey := []
  for (definition, index) in defs.toList.zipIdx do
    let a ← inputObj s!"$.pruzkumy[{index}]" definition ["nazev", "zaklad", "volby", "subjekt", "cil", "seskupitPodle"]
    let name ← label a "nazev"
    if result.any (·.name == name) then throw s!"{a.path}.nazev: opakovaný průzkum"
    let base ← label a "zaklad"
    let some input := variants.lookup base | throw s!"{a.path}.zaklad: neznámá varianta"
    let subject ← label a "subjekt"
    unless ["osoba", "domacnost"].contains ((r.lookup subject).getD "") do
      throw s!"{a.path}.subjekt: vyberte osobu nebo domácnost"
    let goal ← label a "cil"
    unless ["nejnizsiDan", "nejvyssiCistyPrijem"].contains goal do
      throw s!"{a.path}.cil: vyberte nejnizsiDan nebo nejvyssiCistyPrijem"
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
      let .ok sample := parts.foldlM (fun v k => v.getObjVal? k) input
        | throw s!"{c.path}.pole: pole {key} v základu chybí"
      let .arr values := c.field "hodnoty" .null | throw s!"{c.path}.hodnoty: očekávám seznam"
      if values.isEmpty || !values.all (sameKind key sample) then throw s!"{c.path}.hodnoty: ověřte typ voleb pro {key}"
      if (values.toList.map Json.compress).eraseDups.length != values.size then throw s!"{c.path}.hodnoty: opakovaná volba"
      options := (key, values.toList) :: options
    let counts := options.reverse.map (·.2.length)
    if counts.prod > 1024 then
      throw s!"{a.path}.volby: {String.intercalate " × " (counts.map toString)} překračuje 1 024 kombinací"
    let groupBy ← if has a "seskupitPodle" then references a "seskupitPodle" (options.map Prod.fst) else pure []
    result := ⟨name, base, subject, goal, groupBy, options.reverse⟩ :: result
  return result.reverse

end CzTax.Linked
