import RuleChanges

/-! Odmitnou verejne vety pokazenou definici? Nastroj zmeni v definici jedno misto a pro kazdou vetu, jejiz
vyrok na definici stoji, hleda na vzorcich protipriklad. Kdyz ho nenajde, prehraje puvodni dukaz v jadre.
Spousti ho `tools/mutate_rules.py`. -/

namespace Mutants
open Lean Meta RuleChanges

def emit (fields : List (String × Json)) : IO Unit := do
  IO.println (Json.mkObj fields).compress
  (← IO.getStdout).flush

/-- Vyber podle celeho jmena nebo jeho konce. Prazdny vyber znamena vse. -/
def chosen (names : List String) (n : Name) : Bool :=
  names.isEmpty || names.any fun s => n.toString == s || n.toString.endsWith ("." ++ s)

unsafe def run (modules : List Name) (selected skipped proofs : List String) (part parts samples : Nat) : MetaM Unit := do
  let env ← getEnv
  for name in skipped do
    unless env.contains name.toName do throwError "vynechana tabulka {name} v modelu neni"
  let inside (n : Name) : Bool := match env.getModuleIdxFor? n with
    | some i => modules.any (·.isPrefixOf env.header.moduleNames[i.toNat]!)
    | none => false
  let mut targets := #[]
  for (n, ci) in env.constants.toList do
    let .defnInfo d := ci | continue
    unless inside n && CzLaw.lawRule.hasTag env n do continue
    -- Hodnotu ciselne konstanty hlida kontrola citaci.
    if chosen selected n && !skipped.contains n.toString && !(← constant d.type) then targets := targets.push (n, d)
  targets := targets.qsort fun a b => a.1.toString < b.1.toString
  let ctx ← context inside
  let theorems ← ((← statements fun n => targets.any (·.1 == n)).filter (chosen proofs ·.name)).mapM fun t => do
    let (t, used) ← prepare ctx samples t
    if part == 0 then
      match t.test with
      | .ok _ => emit [("veta", toJson t.name), ("vzorku", toJson used)]
      | .error reason => emit [("veta", toJson t.name), ("duvod", toJson reason)]
    return t
  let theorems := theorems.qsort fun a b => a.cost < b.cost
  let mut index := 0
  for (n, d) in targets do
    for (change, place) in (← ruleChanges n d).zipIdx do
      index := index + 1
      unless index % parts == part do continue
      setEnv env
      let space := `Zmena
      let report (rest : List (String × Json)) := emit <|
        [("poradi", toJson index), ("deklarace", toJson n), ("zmena", toJson place), ("pred", toJson change.before), ("po", toJson change.after)] ++ rest
      let new ← try addChanged space n d change.value
        catch e => report [("nesestaveno", toJson (← message e))]; continue
      let relevant := theorems.filter (·.reach.contains n)
      let mut rejected : Option Name := none
      let mut copies := ({} : Names).insert n new
      -- Druhe kolo hleda dukladneji a dostanou se do nej jen zmeny, ktere prvni prezily.
      for round in [samples, 20 * samples] do
        for t in relevant do
          let (hit, known) ← refuted space t round copies
          copies := known
          if hit then rejected := some t.name; break
        if rejected.isSome then break
      if let some name := rejected then report [("odmitla", toJson name)]; continue
      let differs ← try
          let (_, bad) ← evalSearch (space ++ `porovnani) ((← comparison ctx n d.type (mkConst new)) (20 * samples))
          pure (some bad)
        catch _ => pure none
      if differs == some false then report [("lisiSe", toJson false)]; continue
      let mut passed := #[]
      let mut unclear : Option Name := none
      let mut s : Replay := { names := ({} : Names).insert n new }
      -- Prvni nejasny dukaz uz o stavu zmeny rozhodne, dalsi neni treba prehravat.
      for t in relevant do
        let (proved, next) ← (stillProved (space ++ `Dukaz) t).run s
        s := next
        unless proved do unclear := some t.name; break
        passed := passed.push t.name
      report [("lisiSe", toJson differs), ("prosly", toJson passed), ("nejasna", toJson unclear)]

unsafe def main : MetaM Unit := do
  let some text ← IO.getEnv "CZLAW_MUTANTS" | throwError "chybi CZLAW_MUTANTS"
  let config ← ofExcept (Json.parse text)
  let get (α : Type) [FromJson α] (key : String) : MetaM α := ofExcept (config.getObjValAs? α key)
  run ((← get (List String) "moduly").map String.toName) (← get (List String) "deklarace") (← get (List String) "tabulky")
    (← get (List String) "vety") (← get Nat "cast") (← get Nat "casti") (← get Nat "vzorku")

-- Soubezna kontrola by chybu jadra ohlasila az po skonceni, misto aby zmenu oznacila za nesestavenou.
set_option Elab.async false in
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
run_meta main

end Mutants
