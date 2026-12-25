import CzTax.Linked.Payments

/-! Skutecne preshranicni platby. Rezidenci, klasifikaci a smlouvu doklada uzivatel. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dppo

private def exchange (a : InputObj) (field : String) (rate : Rat) : Except String Int := do
  unless has a field do throw s!"{a.path}.{field}: chybí částka"
  let value := (← centAmount a field) * rate
  let key := field ++ "Kc"
  let confirmed ← optionalAmount a key
  if let some czk := confirmed then
    checkConversion s!"{a.path}.{key}" value czk
    return czk
  if value.den != 1 then throw s!"{a.path}.{key}: potvrďte přepočet na celé Kč"
  return value.floor

def international (p : Plan) (adults : List String) : Except String (List Transfer) := do
  let mut result := []
  for id in p.list "zahranicniSubjekt" do
    let o ← p.get id
    let state ← label o "rezidence"
    if state == "CZ" then throw s!"{o.path}.rezidence: očekávám zahraniční stát"
    let form ← label o "forma"
    let role ← label o "role"
    unless ["matka", "dcera", "fond"].contains role do throw s!"{o.path}.role: očekávám matka, dcera nebo fond"
    let outgoing := role == "matka"
    let classified := role != "fond" || o.field "klasifikace" .null == .str "podilNaZisku"
    for (key, data) in ← entries o "platby" do
      let a ← inputObj (o.path ++ ".platby." ++ key) data
        ["protistrana", "skutecnyPrijemce", "statZdroje", "mena", "kurz", "castka", "srazka", "castkaKc",
         "srazkaKc", "smlouva", "sazbaSmlouvy", "osvobozeno", "den"]
      let who ← label a "protistrana"
      unless (p.list "firma").contains who || (!outgoing && adults.contains who) do
        throw s!"{a.path}: očekávám českou firmu nebo příjemce s vlastním výpočtem"
      let (src, dst) := if outgoing then (who, id) else (id, who)
      let some d ← dateInYear a "den" p.year | throw s!"{a.path}.den: chybí datum platby"
      let source ← label a "statZdroje"
      if source != (if outgoing then "CZ" else state) then throw s!"{a.path}: ověřte stát zdroje a směr platby"
      let currency ← label a "mena"
      let rate ← exchangeRate a currency
      let gross ← exchange a "castka" rate
      let tax ← if has a "srazka" then some <$> exchange a "srazka" rate else pure none
      if tax.any (· > gross) then throw s!"{a.path}: srážka převyšuje příjem"
      let pct ← percentage a "sazbaSmlouvy"
      let exempt ← flag a "osvobozeno"
      let treaty ← if has a "smlouva" then label a "smlouva" else pure ""
      let owner := a.field "skutecnyPrijemce" .null
      let documented := owner == .str dst && classified && tax.isSome && !treaty.isEmpty &&
        has a "sazbaSmlouvy" && (if adults.contains dst then !exempt else has a "osvobozeno")
      -- Smlouva sazbu § 36 jen omezuje. Korunu ponechavame na zaokrouhleni pri prepoctu meny.
      let limit := (gross * pct / 100).floor
      let charged := tax.any fun t => if exempt then t == 0 else min (dividendWithholding gross) limit ≤ t + 1 && t ≤ limit
      let complete := documented && (!outgoing || charged)
      let mode := if !complete then "chybiPodklady" else if outgoing then "zahranicniMatka"
        else if exempt then "zahranicniOsvobozeni" else "zahranicniPodil"
      let detail := [("statZdroje", toJson source), ("zahranicniSubjekt", toJson id), ("forma", toJson form),
        ("role", toJson role), ("rezidence", toJson state), ("skutecnyPrijemce", owner), ("mena", toJson currency),
        ("kurz", a.field "kurz" .null), ("smlouva", toJson treaty), ("sazbaSmlouvy", a.field "sazbaSmlouvy" .null),
        ("vyplacenoDne", toJson (toString d)), ("osvobozeno", toJson exempt)]
      let missing := (if treaty.isEmpty then ["smlouva"] else []) ++
        (if has a "sazbaSmlouvy" then [] else ["sazbaSmlouvy"])
      let message := if documented then "Srážka neodpovídá osvobození ani sazbě podle zákona a smlouvy. Ověřte ji."
        else if missing.isEmpty then "Doložte klasifikaci, příjemce, srážku a smluvní režim."
        else "Doplňte smluvní podklady (" ++ String.intercalate ", " missing ++ ") a znovu ověřte převod."
      let extra := if complete then [] else [("postup", .str message)]
      let credit := if mode == "zahranicniPodil" then
        some (source, (⟨gross, tax.getD 0, pct, none⟩ : CzLaw.Zdp.Dpfo.ForeignIncome)) else none
      result := ({ payer := src, recipient := dst, event := key, gross, withheld := tax, mode,
                   details := detail ++ extra, unresolved := !complete, foreign := credit } : Transfer) :: result
  return result.reverse

def personalForeign (year : Nat) (id : String) (data : Json) (income : List Transfer) : Except String Json := do
  let totals ← foreignTotals (receipts income id)
  if totals.isEmpty then return data
  if (data.getObjVal? "samostatnyZaklad").isOk || (data.getObjVal? "zapocetZahranicniDane").isOk then
    throw s!"{id}: zahraniční podíly uveďte pouze v převodech"
  let sources := totals.map fun (state, f) => Json.mkObj [("stat", .str state), ("prijem", toJson f.income),
    ("dan", toJson f.taxPaid), ("sazbaSmlouvy", .num ⟨(100 * f.treatyRatePct).floor, 2⟩)]
  let amount := (totals.map (·.2.income)).sum
  return mergePatch data (← dividendPatch year data amount sources)

end CzTax.Linked
