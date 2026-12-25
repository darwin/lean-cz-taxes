import CzTax

open Lean

-- Kazdy odkaz vede na verejnou vetu v prostredi a prave na citovane konstanty v jejim vyroku.
run_cmd do
  let env ← getEnv
  let .ok data := Json.parse CzTax.Proofs.catalogue | throwError "Neplatny katalog vet"
  let .ok entries := data.getObj? | throwError "Chybi seznam vet"
  let cited := (CzLaw.allQuotes.flatMap (·.ids)).foldl (·.insert ·) ({} : NameSet)
  for (key, entry) in entries.toList do
    let name := key.toName
    let some (.thmInfo info) := env.find? name | throwError "Neznama veta {key}"
    let some loc ← findDeclarationRanges? name | throwError "Veta bez polohy {key}"
    let pos := loc.selectionRange.pos
    unless (entry.getObjVal? "radek").toOption == some (toJson pos.line) &&
        (entry.getObjVal? "sloupec").toOption == some (toJson (pos.column + 1)) do
      throwError "Nespravna poloha vety {key}"
    let .ok refs := entry.getObjValAs? (List String) "deklarace" | throwError "Chybi vazby {key}"
    let actual := info.type.getUsedConstants
    for ref in refs do
      unless cited.contains ref.toName && actual.contains ref.toName do
        throwError "Chybna vazba {key} na {ref}"
    for ref in actual do
      if cited.contains ref && !refs.contains ref.toString then
        throwError "Chybi vazba {key} na {ref}"

-- Definici s komentarem od paragrafu kontrola citaci pozna, zminku uvnitr komentare a vetu necha byt.
/-- § 16 odst. 1: sazba dane. -/
def claimed : Nat := 15
/-- Pomocna hodnota k § 16 odst. 1. -/
def helper : Nat := claimed
/-- § 16 odst. 1: pomocna hodnota je sazba. -/
theorem helper_eq : helper = claimed := rfl

run_cmd Lean.Elab.Command.liftCoreM do
  for (name, expected) in [(``claimed, true), (``helper, false), (``helper_eq, false)] do
    unless (← CzLaw.claimsProvision name) == expected do throwError "Kontrola citaci chybne zaradila {name}"

-- Kontrola axiomu musi odmitnout dukaz, ktery jadro samo neoverilo, i kdyz je skryty v pomocnem kroku.
axiom assumed : 1 + 1 = 3
private theorem compiled : 2 + 2 = 4 := by native_decide
theorem viaAssumed : 3 = 1 + 1 := assumed.symm
def viaCompiled : { n : Nat // n = 4 } := ⟨2 + 2, compiled⟩
theorem viaKernel : 2 + 2 = 4 := by decide +kernel
theorem viaStandard (p q : Prop) (h : p ↔ q) : p = q ∨ ¬ p := .inl (propext h)

run_cmd Lean.Elab.Command.liftCoreM do
  for name in [``assumed, ``viaAssumed, ``compiled, ``viaCompiled] do
    if (← CzTax.Proofs.extraAxioms name).isEmpty then throwError "Kontrola axiomu propustila {name}"
  for name in [``viaKernel, ``viaStandard, ``CzLaw.Zdp.Dpfo.tax16_marginal] do
    let extra ← CzTax.Proofs.extraAxioms name
    unless extra.isEmpty do throwError "Kontrola axiomu odmitla {name}: {extra}"
