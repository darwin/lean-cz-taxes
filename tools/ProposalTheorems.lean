import RuleChanges

/-! Ktere vety modelu by prestaly platit po zmene hodnot v navrhu zakona? Upravi vsechny hodnoty najednou. Vetu, jejiz
vyrok na nich stoji, nejdriv znovu dokaze v jadre a pak k ni hleda na vzorcich protipriklad. Spousti ho `tools/proposals.py`
volbou `--vety`. -/

namespace ProposalTheorems
open Lean Meta RuleChanges

unsafe def run (config : Json) : MetaM Unit := do
  let env ← getEnv
  let year ← ofExcept (config.getObjValAs? Nat "rok")
  let samples ← ofExcept (config.getObjValAs? Nat "vzorku")
  let part ← ofExcept (config.getObjValAs? Nat "cast")
  let parts ← ofExcept (config.getObjValAs? Nat "casti")
  let entries ← ofExcept (config.getObjValAs? (List Json) "zmeny")
  let space := `Navrh
  let mut names : Names := {}
  for entry in entries do
    let n := (← ofExcept (entry.getObjValAs? String "deklarace")).toName
    unless CzLaw.lawRule.hasTag env n do throwError "Nezname pravidlo {n}"
    let .defnInfo d ← getConstInfo n | throwError "Chybi definice {n}"
    let value ← replaceValue n year d.type (← ofExcept (entry.getObjValAs? Int "citatel")) (← ofExcept (entry.getObjValAs? Nat "jmenovatel"))
    let name := space ++ n
    addAndCompile (.defnDecl { d with name, value, all := [name] })
    names := names.insert n name
  let inside := (CzTax.Proofs.selection? env · |>.isSome)
  let ctx ← context inside
  let mut proofs : Replay := { names }
  let mut copies := names
  let theorems := (← statements names.contains).qsort fun a b => a.name.toString < b.name.toString
  for (t, index) in theorems.zipIdx do
    unless index % parts == part do continue
    let (proved, next) ← (stillProved (space ++ `Dukaz) t).run proofs
    proofs := next
    let mut state := "plati"
    let mut reason := Json.null
    unless proved do
      let (t, _) ← prepare ctx samples t
      let (hit, known) ← refuted space t samples copies
      copies := known
      state := if hit then "neplati" else "nevime"
      if let .error e := t.test then reason := toJson e
    let doc := (← findDocString? env t.name).getD ""
    let lib := (CzTax.Proofs.selection? env t.name).map (·.2)
    IO.println (Json.mkObj [("veta", toJson t.name), ("modul", toJson lib), ("popis", toJson doc.trimAscii.toString),
      ("priklad", toJson t.closed), ("stav", toJson state), ("duvod", reason)]).compress

unsafe def main : MetaM Unit := do
  let some text ← IO.getEnv "CZLAW_PROPOSAL" | throwError "chybi CZLAW_PROPOSAL"
  run (← ofExcept (Json.parse text))

-- Soubezna kontrola by chybu jadra ohlasila az po skonceni, misto aby dukaz oznacila za neuspesny.
set_option Elab.async false in
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
run_meta main

end ProposalTheorems
