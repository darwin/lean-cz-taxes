import RuleChanges

/-! Odmitnou verejne vety pokazenou definici? Nastroj zmeni v definici jedno misto a pro kazdou vetu, jejiz
vyrok na definici stoji, hleda na vzorcich protipriklad. Kdyz ho nenajde, prehraje puvodni dukaz v jadre.
Spousti ho `tools/mutate_rules.py`. -/

namespace Mutants
open Lean Meta RuleChanges

def emit (fields : List (String × Json)) : IO Unit := do
  IO.println (Json.mkObj fields).compress
  (← IO.getStdout).flush

unsafe def run (modules : List Name) (selected : List String) (part parts samples : Nat) : MetaM Unit := do
  let env ← getEnv
  let inside (n : Name) : Bool := match env.getModuleIdxFor? n with
    | some i => modules.any (·.isPrefixOf env.header.moduleNames[i.toNat]!)
    | none => false
  let mut targets := #[]
  for (n, ci) in env.constants.toList do
    let .defnInfo d := ci | continue
    unless inside n && CzLaw.lawRule.hasTag env n do continue
    -- Hodnotu ciselne konstanty hlida kontrola citaci.
    let wanted := selected.isEmpty || selected.any fun s => n.toString == s || n.toString.endsWith ("." ++ s)
    if wanted && !(← constant d.type) then targets := targets.push (n, d)
  targets := targets.qsort fun a b => a.1.toString < b.1.toString
  let ctx ← context inside
  let theorems ← (← statements fun n => targets.any (·.1 == n)).mapM fun t => do
    let (t, used) ← prepare ctx samples t
    if part == 0 then
      match t.test with
      | .ok _ => emit [("veta", toJson t.name), ("vzorku", toJson used)]
      | .error reason => emit [("veta", toJson t.name), ("duvod", toJson reason)]
    return t
  let theorems := theorems.qsort fun a b => a.cost < b.cost
  let mut index := 0
  for (n, d) in targets do
    for change in (← constantResult d.type) ++ (← changes d.value) do
      index := index + 1
      unless index % parts == part do continue
      setEnv env
      let space := `Zmena
      let new := space ++ n
      let report (rest : List (String × Json)) := emit <|
        [("poradi", toJson index), ("deklarace", toJson n), ("pred", toJson change.before), ("po", toJson change.after)] ++ rest
      try addAndCompile (.defnDecl { d with name := new, value := change.value, all := [new] })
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
          pure (toJson bad)
        catch _ => pure Json.null
      let mut passed := #[]
      let mut open_ := #[]
      let mut s : Replay := { names := ({} : Names).insert n new }
      for t in relevant do
        let (proved, next) ← (stillProved (space ++ `Dukaz) t).run s
        s := next
        if proved then passed := passed.push t.name else open_ := open_.push t.name
      report [("lisiSe", differs), ("prosly", toJson passed), ("nejasne", toJson open_)]

unsafe def main : MetaM Unit := do
  let some text ← IO.getEnv "CZLAW_MUTANTS" | throwError "chybi CZLAW_MUTANTS"
  let config ← ofExcept (Json.parse text)
  let get (α : Type) [FromJson α] (key : String) : MetaM α := ofExcept (config.getObjValAs? α key)
  run ((← get (List String) "moduly").map String.toName) (← get (List String) "deklarace") (← get Nat "cast")
    (← get Nat "casti") (← get Nat "vzorku")

-- Soubezna kontrola by chybu jadra ohlasila az po skonceni, misto aby zmenu oznacila za nesestavenou.
set_option Elab.async false in
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
run_meta main

end Mutants
