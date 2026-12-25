import RuleChanges

/-! Prepocet se zmenenymi pravidly v docasnem prostredi Leanu. Zmeny jsou data: nova hodnota ciselneho pravidla, nebo
poradi zmeny jednoho mista ve vypoctu. Prepocitat lze profily poplatniku (dopad navrhu) nebo vnejsi pripady vsech prikazu
(ktera pravidla pripady hlidaji). -/

namespace Proposal

open Lean Meta RuleChanges

def setting (var : String) : MetaM Json := do
  let some path ← IO.getEnv var | throwError "chybi {var}"
  ofExcept (Json.parse (← IO.FS.readFile path))

/-- Vypocet, ve kterem vsechna pravidla kroku plati zmenena. -/
unsafe def changed (space target : Name) (year : Nat) (step : List Json) : MetaM (Json → Except String Json) := do
  let env ← getEnv
  let mut names : Names := {}
  for entry in step do
    let n := (← ofExcept (entry.getObjValAs? String "deklarace")).toName
    unless CzLaw.lawRule.hasTag env n do throwError "Nezname pravidlo {n}"
    let .defnInfo d ← getConstInfo n | throwError "Chybi definice {n}"
    let value ← match entry.getObjValAs? Nat "zmena" with
      | .ok index =>
        let some change := (← ruleChanges n d)[index]? | throwError "Pravidlo {n} nema zmenu {index}"
        pure change.value
      | .error _ =>
        -- Krok muze menit hodnotu jineho roku nez ostatni kroky.
        replaceValue n ((entry.getObjValAs? Nat "rok").toOption.getD year) d.type
          (← ofExcept (entry.getObjValAs? Int "citatel")) (← ofExcept (entry.getObjValAs? Nat "jmenovatel"))
    names := names.insert n (← addChanged space n d value)
  let ((), copies) ← (runCopy space target : StateRefT Names MetaM Unit).run names
  evalConst _ (copies.getD target target)

unsafe def main : MetaM Unit := do
  let config ← setting "CZLAW_PROPOSAL"
  let inputs ← setting "CZLAW_SCENARIOS"
  let year ← ofExcept (config.getObjValAs? Nat "rok")
  let target := if (config.getObjValAs? String "vypocet").toOption == some "pripady" then ``evaluateCases else ``evaluateProfiles
  -- Krok, ktery nejde sestavit, se pri prepoctu pripadu jen zaznamena. Dopad navrhu musi sestavit vsechny.
  let keepFailed := (← IO.getEnv "CZLAW_KEEP_FAILED").isSome
  let env ← getEnv
  let mut results := #[]
  for (step, index) in (← ofExcept (config.getObjValAs? (List (List Json)) "kroky")).zipIdx do
    setEnv env
    let result ← try pure ((← changed (.num `Zmena index) target year step) inputs)
      catch e => pure (.error (← message e))
    match result with
    | .ok output => results := results.push output
    | .error e =>
      unless keepFailed do throwError e
      results := results.push (Json.mkObj [("nesestaveno", toJson e)])
  IO.println (toJson results).compress

-- Soubezna kontrola by chybu jadra ohlasila az po skonceni, misto aby krok oznacila za nesestaveny.
set_option Elab.async false in
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
run_meta main

end Proposal
