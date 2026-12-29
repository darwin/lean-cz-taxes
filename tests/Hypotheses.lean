import CzTax

/-! Priklady k vetam se tremi a vice predpoklady. Kdyby si predpoklady odporovaly, veta by prosla a nic by nerikala.
Kazdy priklad proto dosazuje konkretni hodnoty, ktere vsechny predpoklady splni. -/

open Lean Meta Elab Command
open Std.Time (PlainDate)
open CzLaw CzLaw.Zdp CzLaw.Zdp.Dpfo
open CzLaw.DanovyRad.Deadlines (dayOf)

namespace Examples
set_option linter.defProp false

/-! ## Spolecne porovnani -/

def lower_sound := CzLaw.lower_sound (f := id) (g := (· + 1)) (n := 1) (a := 0) (b := 1) (x := 1)
  id (fun h => Int.add_le_add_right h 1) (by decide) (by decide) (by decide)
def lower_iff := CzLaw.lower_iff (f := id) (g := (· + 1)) (n := 1) (a := 0) (b := 1)
  id (fun h => Int.add_le_add_right h 1) (by decide) (by decide)

/-! ## Odpisy -/

private def bought (method : Odpisy.Method) : Odpisy.Card := Odpisy.bought ⟨5, 11, 22.25, 20⟩ method false false 1000000 0
private def machine (method : Odpisy.Method) : Odpisy.Card := { bought method with years := 1, depreciated := 200000 }

def linear_improved := Odpisy.linear_improved { machine .linear with improvement := 200000 }
  rfl rfl rfl rfl rfl (by decide +kernel) (by decide) (by decide) (by decide) (by decide) (by decide) 3
def accelerated_overdue := Odpisy.accelerated_overdue { machine .accelerated with opening := true, years := 5 }
  rfl rfl rfl rfl rfl rfl (by decide +kernel) (by decide) (by decide)
def accelerated_later := Odpisy.accelerated_later (machine .accelerated)
  rfl rfl rfl rfl rfl rfl rfl (by decide) (by decide) (by decide)
def accelerated_improved := Odpisy.accelerated_improved { machine .accelerated with improvement := 200000 }
  rfl rfl rfl rfl rfl (by decide +kernel) (by decide) (by decide) (by decide)
def half_year := Odpisy.half_year { machine .linear with opening := true, sale := true } rfl rfl rfl (.inl rfl) (.inr rfl)
def first_year_improvement := Odpisy.first_year_improvement { bought .linear with improvement := 200000 } rfl (by decide) rfl rfl
def no_charge_without_opening := Odpisy.no_charge_without_opening { machine .linear with sale := true } rfl (.inl rfl) (.inr rfl)
def linear_total := Odpisy.linear_total ⟨5, 11, 22.25, 20⟩ (by decide +kernel) false false 1000000 0 2 (by decide) (.inr (by decide))

/-! ## Dan z prijmu osob -/

private def dividend (wage : Int) : DividendChoice.Case := { wage, dividend := ⟨1000, 150, 15, none⟩ }

def high := DividendChoice.high p2026 (dividend 2000000) ⟨by decide +kernel, by decide +kernel⟩ rfl (n := 10)
  (by decide) (by decide) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
def low := DividendChoice.low p2026 (dividend 1000000) ⟨by decide +kernel, by decide +kernel⟩ rfl (n := 10)
  (by decide) (by decide) (by decide +kernel) (by decide +kernel)
def simpleCredit_bounds := Dpfo.simpleCredit_bounds 15000 100000 ⟨10000, 1500, 15, some 20000⟩
  (by decide +kernel) (by decide) (by decide) (by decide) (by decide +kernel)
def employee_more_pays := Dpfo.employee_more_pays {} rfl (e := 500010) (e' := 500150) (by decide) (by decide)
def employee_more_pays_hundreds := Dpfo.employee_more_pays_hundreds {} rfl (n := 5000) (n' := 5001) (by decide) (by decide)
def employee_cash_same_hundred := Dpfo.employee_cash_same_hundred {} rfl (e := 500010) (e' := 500020)
  (by decide) (by decide) (by decide)
def exempt_split := Mzdy.exempt_split p2026 .leisure rfl (a := 20000) (b := 10000) (used := 0) (by decide) (by decide)

/-! ## Dan firmy -/

private def year (y : Int) : Dppo.Term := ⟨dayOf y 1 1, dayOf y 12 31⟩

def assess_tax := Dppo.assess_tax 500000 12 345 { separate := 12345 } .tax2026 (by decide) (by decide) (by decide)
def dividend_base_floor := Dppo.dividend_base_floor 100 0.5 (by decide) (by decide +kernel) (by decide +kernel)
def temporary_moves := Dppo.temporary_moves (year 2025) (year 2026) (year 2027)
  { id := "pojistne", reason := .insurance, amount := 1000, origin := dayOf 2025 12 31, paid := some (dayOf 2026 3 10) }
  (dayOf 2026 3 10) (by decide) rfl (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  (by decide +kernel) (by decide +kernel)
def parentRelief_settled := Dppo.parentRelief_settled (capital := some 10) (since := some (dayOf 2024 1 1))
  (recordDay := some (dayOf 2026 6 1)) (eligible := some true) (completed := none) (completed' := some true) false
  (.inr rfl) (.inr rfl) (.inr rfl) (.inr rfl) (.inl rfl) (by decide +kernel) (by decide +kernel)

/-! ## Pausalni rezim a pojistne -/

def withinBand_mono := PausalniRezim.withinBand_mono (s := { trade := 900000 }) (by decide) (b := .first) (b' := .second)
  (by decide) (by decide +kernel)
def tradeLevy_mono := PausalniRezim.tradeLevy_mono p2026 rfl (a := 100000) (b := 200000) (by decide) (by decide) (by decide)
def trade_flat_cheaper_iff := PausalniRezim.trade_flat_cheaper_iff p2026 rfl 900000 (by decide) (by decide)
def premiumFor_const_below_minimum := SocialniPojistne.Osvc.premiumFor_const_below_minimum (p := p2026)
  (a := .main) (m := 12) (d := 12) (b := 1000) (b' := 2000) rfl rfl (by decide +kernel) (by decide +kernel)
def premium_per_thousand := SocialniPojistne.Osvc.premium_per_thousand (p := p2026) (a := .main) (d := 12) (b := 500000)
  (b' := 500900) (by decide +kernel) (by decide +kernel) rfl

/-! ## Dan z nemovitych veci -/

def merged_le := Dnv.Vypocet.merged_le 100 200 299 0.35 {} (by decide) (by decide) (by decide) (by decide +kernel)
  (by decide +kernel) (by decide +kernel)
def relief_antitone := Dnv.Vypocet.relief_antitone 100 0.35 0 (less := 0) (more := 0.5) {} (by decide +kernel)
  (by decide +kernel) (by decide +kernel)

/-! ## DPH -/

private def abroad : Dph.PrijateSluzby.Service := { date := dayOf 2026 3 10, value := 1000 }

def always_liable := Dph.PrijateSluzby.always_liable none none [abroad.date] (· == abroad.date) abroad (by decide +kernel)
  (by simp only [beq_iff_eq, forall_eq]; decide +kernel) _ (List.mem_append_right _ List.mem_cons_self)
def reduced_once := Dph.Pohledavky.reduced_once { lapsed := 500, overdue := 500 } (.loss 300) 1000
  (by unfold Dph.Pohledavky.Withheld.Sound; decide +kernel) (by unfold Dph.Pohledavky.Cause.valid; decide +kernel)
  (by decide +kernel)
def nothing_left := Dph.Pohledavky.nothing_left {} (by unfold Dph.Pohledavky.Withheld.Sound; decide +kernel) rfl rfl
def crossing_supply := Dph.JednoSpravniMisto.crossing_supply none { year := 2026, total := 9000 } (dayOf 2026 3 10, 1500) []
  (by decide +kernel) (by decide +kernel) (by decide +kernel)
def below_limit := Dph.JednoSpravniMisto.below_limit 2026 [(dayOf 2026 3 10, 1500)] (by decide +kernel) (by decide +kernel)
  false (by decide +kernel)

/-! ## Radky formularu -/

private def report : CzForms.ZdravotniPojistne.PrehledOsvc.Entries :=
  { base := 50000, active := 12, insured := 12, minimum := 12, paid := 0 }

def printed_advance := CzForms.ZdravotniPojistne.PrehledOsvc.printed_advance p2024 p2025 rfl rfl rfl
def row16_law := CzForms.ZdravotniPojistne.PrehledOsvc.row16_law p2024 rfl report (by decide) (by decide) rfl
def row43_law := CzForms.ZdravotniPojistne.PrehledOsvc.row43_law p2024 rfl report (by decide) (by decide) rfl
def two_insurers := CzForms.ZdravotniPojistne.PrehledOsvc.two_insurers p2024 rfl report (by decide) (by decide)
  (first := 5) (second := 7) rfl
def newAdvance_law := CzForms.ZdravotniPojistne.PrehledOsvc.newAdvance_law p2024 p2025 rfl rfl rfl report
  (by decide) (by decide) (by decide)
def newAdvance_without_minimum := CzForms.ZdravotniPojistne.PrehledOsvc.newAdvance_without_minimum p2024 p2025 rfl rfl
  (by decide) report (by decide) (by decide +kernel)

/-! ## Korekce podle formularu -/

def separateCap_nonneg := CzFixes.Formulare.Zdp.Dpfo.separateCap_nonneg 2022 100050 15000 (1/2)
  (by decide) (by decide +kernel) (by decide +kernel)

/-! ## Vyklady -/

def simpleCredit_gap := CzViews.Zdp.Dpfo.ForeignCredit.simpleCredit_gap ⟨.up, false⟩ ⟨.down, false⟩ ⟨100.5, 20, 15.5⟩ 15
  (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
  15000 15000 100000 100000 (· * ·) (· * ·)
def both_enough := CzViews.SporeniNaStari.PovinnyPrispevek.both_enough ⟨[⟨8, 8, 3⟩], 10010⟩ ⟨[⟨8, 8, 3⟩], 10010⟩
  (by decide) (by decide) (by decide +kernel) (by decide +kernel)

private def event (action direction : String) (date : PlainDate) (amount : Rat) : CzViews.Zdp.Dpfo.Contracts.Event :=
  { id := action, contract := "opce", instrument := "call", role := "dlouha", action, trade := date, claim := date,
    paid := date, settled := date, quantity := 1, direction, amount, final := true, terms := "", fees := [],
    stock := none, strategy := none, prior := none, futureTransfer := none, shares := none, proportional := false }

def settled_once :=
  let sold := event "prevod" "prijem" (dayOf 2026 2 1) 1500
  CzViews.Zdp.Dpfo.Contracts.settled_once
    { opening := event "otevreni" "vydaj" (dayOf 2025 12 1) 1000, closing := some sold, underlying := none, events := [sold],
      divided := false }
    .mechanism [2025, 2026] sold rfl (.inl rfl) (by decide) (by decide +kernel)

end Examples

/-- Pocet predpokladu vety. Vlastnosti parametru roku, ktere Lean dosadi sam, mezi ne nepatri. -/
private def assumptions (type : Expr) : MetaM Nat := forallTelescope type fun xs _ =>
  return (← xs.filterM fun x => return !(← x.fvarId!.getBinderInfo).isInstImplicit && (← isProof x)).size

-- Veta je splnitelna, kdyz ji nektery priklad pouzije a sam uz zadny vstup ani predpoklad nema.
run_cmd liftTermElabM do
  let env ← getEnv
  let mut used : NameSet := {}
  for (name, info) in env.constants.map₂.toList do
    if (`Examples).isPrefixOf name && !(← whnf info.type).isForall then
      used := (info.value?.map (·.getUsedConstants)).getD #[] |>.foldl (·.insert ·) used
  let .ok data := Json.parse CzTax.Proofs.catalogue | throwError "Neplatny katalog vet"
  let .ok theorems := data.getObj? | throwError "Chybi seznam vet"
  for (key, _) in theorems.toList do
    let some info := env.find? key.toName | throwError "Neznama veta {key}"
    if (← assumptions info.type) ≥ 3 && !used.contains key.toName then
      throwError "Veta {key} nema priklad, ktery splni vsechny jeji predpoklady"

/-- Podminky, ktere Lean dosazuje sam a ktere nepouzije vyrok ani dukaz. Linter nepouzitych promennych je nehlasi. -/
private def needless (info : TheoremVal) : MetaM (Array Expr) := forallTelescope info.type fun xs goal => do
  let types ← xs.mapM inferType
  let places := types.push goal |>.push (info.value.beta xs)
  (xs.zip types).filterMapM fun (x, type) => do
    let implied := (← x.fvarId!.getBinderInfo).isInstImplicit && (← isProp type)
    return if implied && !places.any (·.containsFVar x.fvarId!) then some type else none

private theorem narrowed (p : Params) [p.Enacted] : 0 ≤ p.averageWage := p.averageWage_nonneg
private theorem enacted (p : Params) [p.Enacted] : p ∈ Params.all := p.mem_all

-- Podminka navic vetu zuzi. S `[p.Enacted]` by neplatila pro odhad roku, i kdyz jeji dukaz na cislech let nezavisi.
run_cmd liftTermElabM do
  let env ← getEnv
  let check (name : Name) := do
    let some (.thmInfo info) := env.find? name | return #[]
    needless info
  unless (← check ``narrowed).size == 1 && (← check ``enacted).isEmpty do throwError "Kontrola nepozna zbytecnou podminku"
  for (name, _) in env.constants.map₁.toList do
    let some idx := env.getModuleIdxFor? name | continue
    unless CzTax.Proofs.libraries.any (·.isPrefixOf env.header.moduleNames[idx.toNat]!) do continue
    let unused ← check name
    unless unused.isEmpty do throwError "Veta {privateToUserName name} nepotrebuje podminku {unused}"
