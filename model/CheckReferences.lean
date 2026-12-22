import Lean

/-!
# CheckReferences — ma odkaz v predpisu svuj cil?

`tools/check_references.py` precte z textu odkazy a z cest uzlu osnovu kazdeho zneni.
Tady se rozhodne, ve kterych znenich cil odkazu chybi. Vety nize rikaji, ze vypis nic nevynecha ani neprida.
-/

open Lean

/-- Ustanoveni v jednom zneni: poradi zneni a adresa, napr. `§ 34 odst. 5`. -/
abbrev Provision := Nat × String

/-- Cil odkazu a zneni, ve kterych text s odkazem plati. -/
structure Reference where
  target : String
  versions : List Nat
  deriving DecidableEq

/-- Dvojice odkazu a zneni, ve kterem osnova jeho cil neobsahuje. -/
def orphans (outline : List Provision) (references : List Reference) : List (Reference × Nat) :=
  let known := Std.HashSet.ofList outline
  references.flatMap fun r => (r.versions.filter fun v => !known.contains (v, r.target)).map (r, ·)

theorem mem_orphans (outline : List Provision) (references : List Reference) (r : Reference) (v : Nat) :
    (r, v) ∈ orphans outline references ↔ r ∈ references ∧ v ∈ r.versions ∧ (v, r.target) ∉ outline := by
  simp only [orphans, List.mem_flatMap, List.mem_map, List.mem_filter, Std.HashSet.contains_ofList,
    Prod.mk.injEq]
  constructor
  · rintro ⟨s, hs, w, ⟨hw, hm⟩, rfl, rfl⟩
    exact ⟨hs, hw, by simpa using hm⟩
  · rintro ⟨hr, hv, hm⟩
    exact ⟨r, hr, v, ⟨hv, by simpa using hm⟩, rfl, rfl⟩

/-- Prazdny vypis znamena, ze kazdy odkaz ma cil v osnove kazdeho zneni, ve kterem plati. -/
theorem orphans_eq_nil (outline : List Provision) (references : List Reference) :
    orphans outline references = [] ↔ ∀ r ∈ references, ∀ v ∈ r.versions, (v, r.target) ∈ outline := by
  simp only [List.eq_nil_iff_forall_not_mem, Prod.forall, mem_orphans]
  constructor
  · intro h r hr v hv
    exact Decidable.byContradiction fun hm => h r v ⟨hr, hv, hm⟩
  · intro h r v ⟨hr, hv, hm⟩
    exact hm (h r hr v hv)

/-- Vstup zapisuje souvisla zneni jako `[adresa, prvni, posledni]`. -/
def span (entry : Json) : Except String (String × List Nat) := do
  let .arr #[target, first, last] := entry | throw s!"Neplatny zapis zneni {entry.compress}"
  let first ← first.getNat?
  return (← target.getStr?, List.range' first ((← last.getNat?) + 1 - first))

def check (act : Json) : Except String Json := do
  let outline ← (← act.getObjValAs? (List Json) "outline").mapM span
  let references ← (← act.getObjValAs? (List Json) "references").mapM span
  let found := orphans (outline.flatMap fun (target, versions) => versions.map (·, target))
    (references.map fun (target, versions) => { target, versions })
  return toJson (found.map fun (r, v) => (r.target, v)).eraseDups

/-- Pro kazdy predpis na vstupu vrati adresy a poradi zneni, kde cil chybi. -/
def main : IO Unit := do
  let input ← (← IO.getStdin).readToEnd
  let result : Except String (List (String × Json)) := do
    let acts ← (← Json.parse input).getObj?
    acts.toList.mapM fun (name, act) => return (name, ← check act)
  match result with
  | .ok found => IO.println (Json.mkObj found).compress
  | .error message => throw (IO.userError message)
