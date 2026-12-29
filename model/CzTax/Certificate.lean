import CzTax.Views

/-! Dukaz vypoctu varianty. Sestavi zdrojovy soubor Leanu, ve kterem je vstup, volani funkce modelu a vysledek z tabulky.
Rovnost obou stran pak znovu spocita jadro, takze potvrzena castka nestoji na prelozenem programu. -/

namespace CzTax.Certificate

open Lean CzLaw.Zdp.Dpfo

/-- Jedna rovnost: volani funkce modelu a jeji vysledek z tabulky. -/
structure Claim where
  key : String
  title : String
  /-- Hlavni castka vysledku pro prehled. -/
  amount : Option Int
  type : String
  call : String
  value : String
  /-- Funkce vraci `Option`. -/
  optional : Bool := false

/-- Zlomek v `some` vypisuje Lean bez vnejsich zavorek a sam by ho pak precetl jako deleni typu `Option`. -/
private def wrapFractions (text : String) : String :=
  match text.splitOn "some (" with
  | [] => text
  | first :: rest => rest.foldl (init := first) fun out part =>
    match part.splitOn " : Rat)/" with
    | number :: denominator :: tail =>
      if number.all (fun c => c.isDigit || c == '-') then
        let digits := (denominator.takeWhile Char.isDigit).toString
        out ++ s!"some (({number} : Rat)/{digits})" ++
          " : Rat)/".intercalate ((denominator.drop digits.length).toString :: tail)
      else out ++ "some (" ++ part
    | _ => out ++ "some (" ++ part

/-- Hodnota na jednom radku, zapsana tak, aby ji Lean precetl jako argument. -/
private def lit {α} [Repr α] (a : α) : String := wrapFractions ((reprPrec a max_prec).pretty 1000000)

/-- Struktura s kazdym polem na vlastnim radku. Vlastni zalomeni Leanu posouva pole za `some` a neslo by precist. -/
private def block {α} [Repr α] (a : α) : String :=
  let step (state : String × Nat) (c : Char) :=
    let (out, depth) := state
    if c == ',' && depth == 1 then (out ++ ",\n ", depth)
    else (out.push c, if "{[(".contains c then depth + 1 else if "}])".contains c then depth - 1 else depth)
  ((wrapFractions ((repr a).pretty 1000000)).foldl step ("", 0)).1

/-- Parametry vyhlaseneho roku maji v modelu jmeno, predpoklad se vypise cely. -/
private def paramsName (p : Params) : String := if p.assumed.isSome then "obdobi" else s!"p{p.period.year}"

/-- Rocni dan. Vstup sklada stejne jako `Variant.assess`, vysledek bere z tabulky. Kdyby se cesty rozesly, jadro rovnost odmitne. -/
private def taxClaim (r : Assessment) (p : Params) (input : String) : Option Claim := do
  let v := r.variant
  let tax ← r.tax
  let paid := match v.flat with
    | some f => f.paid.any (·.withheldTax > 0)
    | none => (v.paid p).any (·.withheld > 0)
  let withheld := v.taxpayer.withheld || paid || (v.includeWithholding && (v.separatePay p false).tax > 0)
  let taxpayer := s!"\{ {input} with employment := {lit (v.annualEmployment p)}, withheld := {withheld} }"
  let arguments := s!"{paramsName p} {taxpayer} {lit (some v.separateIncome)}"
  match r.credit with
  | some (generalCredit, separateCredit, unclaimed) =>
    let caps := if !v.forms then "" else " CzFixes.Formulare.Zdp.Dpfo.creditCap" ++ if v.foreignSeparate.isEmpty then "" else
      s!" (CzFixes.Formulare.Zdp.Dpfo.separateCap {p.period.year} {lit v.separateIncome})"
    let sources (list : List CreditSource) := lit (list.map (·.toForeignIncome))
    some {
      key := "dan", title := "daň z příjmů po slevách, bonusu a zápočtu", amount := some tax.annualNet, type := "CreditedResult"
      call := s!"computeCredited {arguments} {sources v.foreignGeneral} {sources v.foreignSeparate}{caps}"
      value := block ({ result := tax, generalCredit, separateCredit, unclaimed } : CreditedResult) }
  | none =>
    let call := s!"compute {arguments}"
    let surcharge : Int := match v.flat with
      | some f => if f.surcharge then CzLaw.Zdp.PausalniRezim.surchargeTotal f.months else 0
      | none => 0
    some {
      key := "dan", title := "daň z příjmů po slevách a bonusu", amount := some tax.annualNet, type := "Result", value := block tax
      call := if surcharge == 0 then call else s!"CzLaw.Zdp.PausalniRezim.withSurcharge {arguments} ({call}) {surcharge}" }

private def flatClaim (r : Assessment) (p : Params) (input : String) : Option Claim := do
  let v := r.variant
  let f ← v.flat
  let result ← r.flat
  let taxpayer := s!"\{ {input} with employment := {lit (v.baseEmployment p)}, capital := {lit v.forIncomeTests.capital} }"
  some {
    key := "pausal", title := "paušální režim", amount := result.amounts.map (·.total)
    type := "CzLaw.Zdp.PausalniRezim.Result", value := block result
    call := s!"CzLaw.Zdp.PausalniRezim.compute {paramsName p} {lit f.chosen} {f.months} {taxpayer} {lit f.notified} {f.surcharge}" }

private def healthClaim (r : Assessment) (p : Params) (input : String) : Option Claim := do
  let (months, result) ← r.health
  some {
    key := "zdravotni", title := "zdravotní pojistné OSVČ", amount := some result.premium
    type := "CzLaw.ZdravotniPojistne.Osvc.Result", value := block result
    call := s!"CzLaw.ZdravotniPojistne.Osvc.compute {paramsName p} {months} {input}" }

private def pensionClaim (r : Assessment) (p : Params) (input : String) : Option Claim := do
  let (year, result) ← r.pension
  let i := r.variant.premiums
  let choices := if i.choices == {} then none else some i.choices
  let call := s!"CzLaw.SocialniPojistne.Osvc.computeYear {paramsName p} {lit year} {input} {lit i.startHistory} " ++
    s!"{i.employeeBase} {i.retirementMonths.getD 0} {lit choices}"
  -- Prominutou cast pojistneho za rok 2020 odecita az rocni vypocet varianty.
  let relief := s!"CzLaw.SocialniPojistne.Osvc.pandemicReduction {paramsName p} {i.reliefMain} {i.reliefSecondary} r.premium"
  some {
    key := "duchodove", title := "důchodové pojistné OSVČ", amount := some result.premium
    type := "CzLaw.SocialniPojistne.Osvc.Result", value := block result, optional := true
    call := if result.relief == 0 then call else
      s!"({call}).map (fun r => \{ r with relief := {relief}, premium := r.premium - {relief} })" }

private def claims (r : Assessment) (p : Params) (input : String) : List Claim :=
  [taxClaim r p input, flatClaim r p input, healthClaim r p input, pensionClaim r p input].filterMap id

/-- Pouzite casti rocniho vypoctu, ktere dukaz neobsahuje. Prvni dve predchazeji vstupu, ostatni navazuji na vysledky. -/
def outside (r : Assessment) : List String :=
  let v := r.variant
  [(v.broker.isSome, "převod výpisu brokera na roční částky"), (v.view.isSome, "dosazení zvoleného výkladu"),
   (!v.wages.isEmpty || !v.agreements.isEmpty || !v.insurance.isEmpty, "měsíční mzdy a dohody"),
   (r.settlement.isSome, "roční zúčtování u plátce"), (v.obzp.isSome, "zdravotní pojistné OBZP"),
   (r.health.isSome && v.premiums.healthCredit != 0, "odečet prominutých záloh na zdravotní pojistné"),
   (v.premiums.healthSchedule.isSome || v.premiums.pensionSchedule.isSome, "rozpis záloh na pojistné"),
   (r.advances.any (!·.2.isEmpty), "zálohy na další období"),
   (r.taxBalance.isSome || r.balances.isSome, "doplatek nebo přeplatek"),
   (v.flow.isSome, "peněžní tok")].filterMap fun (used, title) => if used then some title else none

private def header (p : Params) : String :=
  s!"import CzLaw\nimport CzFixes\n\n/-!\n# Důkaz výpočtu za rok {p.year}\n\n" ++
  "U každého výsledku stojí vstup, volání funkce modelu a hodnota z tabulky. Rovnost obou stran spočítá jádro Leanu znovu,\n" ++
  "potvrzená částka proto nestojí na přeloženém programu `alenka-model`. Důkaz začíná u vstupu zapsaného v Leanu.\n" ++
  "Neříká, že vstup odpovídá skutečnosti ani že model čte zákon správně.\n\n" ++
  "Soubor obsahuje částky ze scénáře. Ověříte ho v adresáři `model/` příkazem `lake env lean SOUBOR.lean`.\n-/\n\n" ++
  "open CzLaw.Zdp.Dpfo\n" ++
  (if p.assumed.isSome then s!"\n-- Rok zatím nemá vyhlášené parametry, výpočet stojí na předpokladu.\ndef obdobi : Params :=\n{block p}\n" else "")

/-- Zdrojovy soubor pro vsechny varianty a prehled, ktera veta potvrzuje ktery vysledek. -/
def build (p : Params) (rows : List Assessment) : Json := Id.run do
  let mut source := header p
  let mut variants := []
  for (r, i) in rows.zipIdx 1 do
    let input := s!"vstup{i}"
    let corrections := (r.variant.changes.map (·.rule.id)).eraseDups
    -- Nazev varianty je volny jednoradkovy text. Komentar nesmi ukoncit ani otevrit dalsi, Lean je vnoruje.
    let name := (r.variant.name.replace "-/" "- /").replace "/-" "/ -"
    source := source ++ s!"\n/-! ## {i}. {name} -/\n\n" ++
      (if corrections.isEmpty then "" else s!"-- Uplatněné korekce {", ".intercalate corrections}\n") ++
      s!"def {input} : Taxpayer :=\n{block r.variant.taxpayer}\n"
    let mut results := []
    for c in claims r p input do
      let value := s!"{c.key}{i}"
      let theoremName := value ++ "_overeno"
      let expected := if c.optional then "some " ++ value else value
      source := source ++ s!"\n-- {c.title}\ndef {value} : {c.type} :=\n{c.value}\n\n" ++
        s!"theorem {theoremName} :\n    {c.call} =\n      {expected} := by\n  decide +kernel\n\n#print axioms {theoremName}\n"
      results := results ++ [Json.mkObj [("veta", toJson theoremName), ("vysledek", toJson c.title), ("castka", toJson c.amount)]]
    variants := variants ++ [Json.mkObj [("nazev", toJson r.variant.name), ("korekce", toJson corrections),
      ("potvrzeno", toJson results), ("mimoDukaz", toJson (outside r))]]
  return Json.mkObj [("rok", toJson p.year), ("odhad", toJson p.assumed.isSome), ("varianty", toJson variants), ("zdroj", toJson source)]

/-- Prikaz `dukaz` nad stejnym vstupem jako rocni vypocet. -/
def command (value : Json) : Except String String := do
  let (p, rows, _) ← assessAnnual value
  return (build p rows).compress

end CzTax.Certificate
