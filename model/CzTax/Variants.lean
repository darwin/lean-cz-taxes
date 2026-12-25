import CzTax.Profile
import CzTax.Broker

/-! Odvozeni variant, spoluprace, korekce a volba roku. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzFixes.Formulare.Zdp.Dpfo

def variantKeys : List String := ["zapocetZahranicniDane", "samostatnyZaklad", "nazev", "tok", "zamestnani", "povinnePojistne", "vybranoSrazkou", "osvc", "kapital", "najem", "ostatni", "odpocty", "osobni", "pojistne", "pausalniRezim", "platbyDane", "rocniZuctovani", "mzdyPoMesicich", "prace", "dpp", "zahrnoutSrazkuDpp", "priznani", "drivejsiZtraty", "obzp"]

/-- U prepoctu z cizi meny nema model potvrzeny smer zaokrouhleni na cele Kc. -/
private def creditAmount (a : InputObj) (key : String) (required := true) : Except String Int :=
  (if required then requiredAmount a key else num a key).mapError fun error =>
    match a.fields.get? key with
    | some (.num n) => if (wholeValue n.mantissa n.exponent).isNone then
        error ++ ". Přepočet potvrďte podle doc/vstup/prijmy.md#částky-po-přepočtu-měny." ++
          (if key == "prijem" || key == "dan" then s!" Pro vyklady použijte místo {key} pole {key}Presne." else "")
      else error
    | _ => error

/-- § 38f odst. 8 a 10: jedna polozka za stat a zaklad dane, do ktereho prijem patri. -/
def parseForeign (j : InputObj) : Except String (List CreditSource × List CreditSource) := do
  let some data := j.fields.get? "zapocetZahranicniDane" | return ([], [])
  let .arr entries := data | throw s!"{j.path}.zapocetZahranicniDane musí být seznam"
  let mut general := []
  let mut separate := []
  let mut seen : List (String × String) := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.zapocetZahranicniDane[{i}]" value ["stat", "zaklad", "prijem", "dan", "sazbaSmlouvy", "prijem10", "dan10",
      "hrubyPrijem", "hrubyPrijem10"]
    let .str state := a.field "stat" .null | throw s!"{a.path}.stat musí být text"
    let .str base := a.field "zaklad" (.str "obecny") | throw s!"{a.path}.zaklad musí být obecny nebo samostatny"
    let state := state.trimAscii.toString
    if state.isEmpty then throw s!"{a.path}.stat musí být neprázdný"
    if seen.contains (state, base) then throw s!"{a.path}: stát {state} je v základu {base} uveden dvakrát"
    seen := (state, base) :: seen
    let rate ← percentage a "sazbaSmlouvy"
    if (a.fields.get? "sazbaSmlouvy").isNone then throw s!"{a.path}.sazbaSmlouvy: chybí procento"
    let gross ← if a.fields.contains "hrubyPrijem" then some <$> creditAmount a "hrubyPrijem" else pure none
    let f : CreditSource := {
      gross, state, index := i, income := ← creditAmount a "prijem",
      taxPaid := ← creditAmount a "dan", treatyRatePct := rate
      income10 := ← creditAmount a "prijem10" false, tax10 := ← creditAmount a "dan10" false
      gross10 := ← creditAmount a "hrubyPrijem10" false }
    if (a.fields.get? "prijem10").isSome || (a.fields.get? "dan10").isSome then
      if base != "obecny" || (a.fields.get? "prijem10").isNone || (a.fields.get? "dan10").isNone ||
          f.income10 > f.income || f.tax10 > f.taxPaid || (f.income10 == 0 && f.tax10 > 0) ||
          (f.income10 == f.income && f.tax10 != f.taxPaid) then
        throw s!"{a.path}: prijem10 a dan10 musí společně vymezit část obecného základu a daně"
    if gross.isSome && (base != "obecny" || f.treatyBase < f.income) then
      throw s!"{a.path}.hrubyPrijem: v obecném základu zadejte příjem před výdaji, který není nižší než prijem"
    if a.fields.contains "hrubyPrijem10" != (gross.isSome && a.fields.contains "prijem10") ||
        f.gross10 < (if gross.isSome then f.income10 else 0) || f.treatyBase - f.gross10 < f.income - f.income10 then
      throw s!"{a.path}: prijem10 a hrubyPrijem10 musí společně vymezit část hrubyPrijem podle § 10"
    match base with
    | "obecny" => general := general ++ [f]
    | "samostatny" => separate := separate ++ [f]
    | _ => throw s!"{a.path}.zaklad musí být obecny nebo samostatny"
  return (general, separate)

def parseVariant (p : Params) (j : InputObj) (fallback : String) (mode : ViewInput.Mode := .disabled) :
    Except String Variant := do
  let .str name := j.field "nazev" (.str fallback)
    | throw s!"{j.path}.nazev musí být text"
  if name.trimAscii.isEmpty || name.toList.any (fun c =>
      c.toNat < 32 || (127 ≤ c.toNat && c.toNat ≤ 159) || c.toNat == 0x2028 || c.toNat == 0x2029) then
    throw s!"{j.path}.nazev musí být neprázdný jednořádkový text"
  let flow ← if (j.fields.get? "tok").isSome then do
    let f ← j.object "tok" ["prijato", "zaplaceno"]
    for key in ["prijato", "zaplaceno"] do
      unless (f.fields.get? key).isSome do throw s!"{f.path}.{key} je povinné"
    pure (some (⟨← num f "prijato", ← num f "zaplaceno"⟩ : CashFlow))
  else pure none
  let flat ← parseFlatRegime p j
  let payments ← if (j.fields.get? "platbyDane").isSome then do
    if flat.isSome then throw s!"{j.path}.platbyDane: u paušálního režimu patří platby do zaplaceneZalohy"
    let a ← j.object "platbyDane" ["srazeneZalohy", "vracenyPreplatek", "ostatniDanoveZalohy", "vyplaceneBonusy"]
    let _ ← requiredAmount a "srazeneZalohy"
    some <$> parseTaxPayments a
  else pure none
  if p.superGross && (j.fields.get? "samostatnyZaklad").isSome then
    throw s!"{j.path}.samostatnyZaklad je dostupný od roku 2021"
  let work := (← parseEmployment p j).withPremium p
  let wages := work.wages
  let (foreignGeneral, foreignSeparate) ← parseForeign j
  if p.superGross && !foreignSeparate.isEmpty then throw s!"{j.path}.zapocetZahranicniDane: samostatný základ je dostupný od roku 2021"
  let separateIncome ← num (← j.object "samostatnyZaklad" ["zahranicniDividendy"]) "zahranicniDividendy"
  if (foreignSeparate.map (·.income)).sum > separateIncome then
    throw s!"{j.path}.zapocetZahranicniDane: příjmy v samostatném základu přesahují samostatnyZaklad.zahranicniDividendy"
  let view ← ViewInput.read p.year j mode
  let raw ← parseTaxpayer p j view.isSome
  let t := view.elim raw (·.apply raw)
  let filing ← j.object "priznani" ["soubezniPlatci", "prohlaseniUVsech"]
  let fact (key : String) : Except String (Option Bool) :=
    if (filing.fields.get? key).isSome then some <$> flag filing key else pure none
  let includeWithholding ← flag j "zahrnoutSrazkuDpp"
  let given ← optionalAmount j "povinnePojistne"
  if given.isSome && (!p.superGross || (j.fields.get? "zamestnani").isNone || (t.employment == 0 && given != some 0)) then
    throw s!"{j.path}.povinnePojistne patří k ročnímu zaměstnání za rok 2020"
  -- MODEL: [salary.annual-premium] bez potvrzeni predpokladame jeden pojisteny pomer a zaokrouhleni z rocniho uhrnu.
  let annual := (CzLaw.SocialniPojistne.Zamestnanec.month p t.employment (CzLaw.SocialniPojistne.Osvc.maximumBase p)).1 +
    (CzLaw.ZdravotniPojistne.Zamestnanec.month t.employment).1
  let settlement ← parseSettlement j
  let late := (settlement.map (·.late)).getD []
  let employerPremium := if !p.superGross then 0 else given.getD annual +
    ((wages.filter fun w => includeWithholding || !w.separate p || w.payer.any late.contains).map (·.employerPremium)).sum +
    ((work.agreements.filter fun g => includeWithholding || !g.finalWithholding p || late.contains g.payer).map (·.employerPremium)).sum
  let taxpayer := { t with employerPremium, employment := t.employment + (wages.map fun w => wageForReturn p w.gross w.signed false).sum }
  let premiums ← parsePremiums p j work.base.toNat (work.jobMonths p)
  let detailed := work.person.isSome
  if detailed && premiums.employeeBase != work.base.toNat then
    throw s!"{j.path}.pojistne.zakladyZeZamestnani nesouhlasí s výpočtem {work.base} Kč"
  let groups := work.insurance.map (·.toGroup)
  if let some s := settlement then
    let path := s!"{j.path}.rocniZuctovani"
    if flat.isSome then throw s!"{path}: v paušálním režimu se daň ze mzdy zúčtováním nevypořádá"
    if t.employment > 0 && payments.isNone then
      throw s!"{path}: k ročnímu zamestnani doplňte platbyDane.srazeneZalohy a případně vyplaceneBonusy"
    if payments.any (·.refunded > 0) then
      throw s!"{path}: vracenyPreplatek dopočítá model, skutečnou vratku zadejte v platbyDane bez rocniZuctovani"
    if includeWithholding && s.filing == .none then
      throw s!"{path}: zahrnoutSrazkuDpp je volba pro přiznání, doplňte priznani misto nebo pozdeji"
    for id in s.late do
      unless groups.any (fun g => g.payer == some id && !g.signed) do
        throw s!"{path}.dodatecneProhlaseni: plátce {id} nemá měsíc bez prohlášení"
    unless s.late.isEmpty || CzLaw.Zdp.Mzdy.declaredOnce (groups.map (·.signedLater s.late)) do
      throw s!"{path}.dodatecneProhlaseni: ve stejném období platí prohlášení u jiného plátce"
  let overlap := CzLaw.Zdp.Mzdy.concurrent p (groups.map (·.signedLater late))
  let concurrent ← fact "soubezniPlatci"
  let signed ← fact "prohlaseniUVsech"
  let declared := !work.wages.any (fun w => !w.signed && !w.separate p && w.gross > 0 && !w.payer.any late.contains) &&
    !work.agreements.any (fun g => !g.signed && !g.finalWithholding p && !late.contains g.payer)
  -- § 38k odst. 7: prohlaseni lze doplnit do 15. unora, mesicni zaloha se tim nemeni.
  if detailed && (concurrent.any (· != overlap) || (signed == some false && declared)) then
    throw s!"{filing.path}: nesouhlasí s pracovními vztahy"
  return {
    name, path := j.path, input := .obj j.fields, view := view.map (·.record), separateIncome, foreignGeneral, foreignSeparate, properties := ← parsePropertySales p j, taxpayer, flow,
    premiums, flat, payments, settlement, employment := work
    includeWithholding
    concurrent := if detailed then some overlap else concurrent
    signed := if detailed then some (declared || signed == some true) else signed
    obzp := ← parseObzp p j work }

def Variant.hasFlatTax (v : Variant) (p : Params) : Bool :=
  v.flat.any fun f =>
    let t := { v.forIncomeTests with employment := v.baseEmployment p }
    (CzLaw.Zdp.PausalniRezim.flatTaxBand t f.chosen f.notified p).isSome

/-- Pausalni dan bez priznani formulare nepouziva. -/
def Variant.prepareForms (v : Variant) (p : Params) (forms : Bool) : Variant :=
  if !forms || v.hasFlatTax p then { v with forms } else
    let (taxpayer, changes) := prepare v.taxpayer
    { v with forms, taxpayer, changes }

def expandCooperation (p : Params) (j : InputObj) (owner : Variant) : Except String (List Variant) := do
  let some data := j.fields.get? "spoluprace" | return [owner]
  let a ← inputObj (j.path ++ ".spoluprace") data ["podilProcent", "jmenovatelPodilu", "mesicu", "umrti", "manzel"]
  let partner ← parseVariant p (← a.object "manzel" variantKeys) (owner.name ++ " (manzel)")
  let partner := partner.prepareForms p owner.forms
  let numerator ← requiredAmount a "podilProcent"
  let denominator := (← optionalAmount a "jmenovatelPodilu").getD 1
  if denominator = 0 then throw s!"{a.path}.jmenovatelPodilu musí být kladný"
  let result := cooperate owner.taxpayer partner.taxpayer ((numerator : Rat) / denominator)
    (← requiredAmount a "mesicu").toNat (← flag a "umrti") (owner.hasFlatTax p || partner.hasFlatTax p)
  let (fromActivity, toActivity) ← result.mapError fun e => s!"{a.path}: {e}"
  let first := { owner with
    cooperation := true
    ownIncome := some owner.taxpayer.selfEmployed.income
    taxpayer := { owner.taxpayer with selfEmployed := fromActivity } }
  let transferred := if numerator == 0 then [] else
    (owner.changes.filter (·.rule.id == businessRule.id)).map fun c => { c with row := "pred rozdelenim / " ++ c.row }
  let second := { partner with
    cooperation := true
    ownIncome := some partner.taxpayer.selfEmployed.income
    changes := partner.changes ++ transferred
    taxpayer := { partner.taxpayer with selfEmployed := toActivity } }
  if first.hasFlatTax p || second.hasFlatTax p then throw s!"{a.path}: § 13/4: daň rovná paušální dani"
  return [first, second]

/-- RFC 7396: objekty se slucuji do hloubky, klic s hodnotou null se odstrani, jina hodnota vcetne seznamu nahradi puvodni. -/
partial def mergePatch (base patch : Json) : Json :=
  match patch with
  | .obj fields =>
    let start := match base with
      | .obj b => b.toList
      | _ => []
    Json.mkObj <| fields.toList.foldl (init := start) fun acc (key, value) =>
      let rest := acc.filter (·.1 != key)
      if value.isNull then rest else rest ++ [(key, mergePatch ((acc.lookup key).getD .null) value)]
  | other => other

/-- Varianta s klicem `zaklad` prevezme vstup drivejsi varianty a zmeni jen uvedena pole. -/
def expandBase (path : String) (value : Json) (earlier : List (String × Json × Nat × Nat)) :
    Except String (Json × Option (Nat × Nat)) := do
  let .ok fields := value.getObj? | return (value, none)
  let some ref := fields.get? "zaklad" | return (value, none)
  let .str name := ref | throw s!"{path}.zaklad musí být název dřívější varianty"
  match earlier.filter (·.1 == name) with
  | [(_, base, first, count)] =>
    let patch := Json.mkObj (fields.toList.filter (·.1 != "zaklad"))
    let inherited := match base with
      | .obj b => Json.mkObj (b.toList.filter (·.1 != "nazev"))
      | other => other
    return (mergePatch inherited patch, some (first, count))
  | [] => throw s!"{path}.zaklad: dřívější varianta {name} neexistuje"
  | _ => throw s!"{path}.zaklad: název {name} má více dřívějších variant"

/-- Samotne dedeni pro vyber varianty z rozepsaneho dokumentu. Teprve vybrane
vstupy projdou kontrolou a vypoctem, podklad muze jeste obsahovat otaznik. -/
def expandedValues (value : Json) (allowUnnamed := false) : Except String (List Json) := do
  let root ← inputObj "$" (← InputNames.normalize value .draft) ["varianty"]
  let .arr vs := root.field "varianty" .null | throw "$.varianty musí být seznam"
  let mut earlier : List (String × Json × Nat × Nat) := []
  for (v, i) in vs.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let fallback := if allowUnnamed then Json.str s!"varianta {i + 1}" else Json.null
    let .str name := (v.getObjVal? "nazev").toOption.getD fallback | throw s!"{path}.nazev musí být text"
    if earlier.any (·.1 == name) then throw s!"{path}.nazev se opakuje, zvolte jedinečné názvy variant"
    let (expanded, _) ← expandBase path v earlier
    earlier := earlier ++ [(name, expanded, i, 1)]
  return earlier.map (·.2.1)

def expandNamed (value : Json) : Except String String := do
  return (toJson (← expandedValues value)).compress

/-- Vypis rozbalime az po dedeni. Do vypoctu vstupuji rocni polozky, do dokladu i puvodni radky. -/
def expandBroker (year : Nat) (path : String) (input : Json) (mode : ViewInput.Mode) :
    Except String (Json × Option Broker.Prepared) := do
  let .obj fields := input | return (input, none)
  unless fields.contains "broker" do return (input, none)
  let r ← Broker.prepare year path input mode
  if let some item := r.missing.head? then
    let key := (item.getObjValAs? String "pole").toOption.getD "broker"
    throw s!"{path}.{key}: potvrďte roční součet v celých Kč nebo použijte vyklady"
  let fields := if r.projection.isSome then fields.erase "volbaVykladu" else fields
  return (mergePatch (.obj (fields.erase "broker")) r.patch, some r)

private def missingFor (year : Nat) (path : String) (v : Json) (linked : Bool) : Except String (List Json) := do
  let entries ← if linked then do
      let .ok (.obj people) := v.getObjVal? "udaje" | throw s!"{path}.udaje: chybí vstup"
      pure people.toList
    else pure [("", v)]
  let mut missing := #[]
  for (id, data) in entries do
    let whereAt := if linked then s!"{path}.udaje.{id}" else path
    let .obj fields := data | continue
    let rows ← CreditInput.manual ⟨whereAt, fields⟩
    let broker ← if fields.contains "broker" then do
        let result ← Broker.prepare year whereAt data (pending := true)
        pure result.missing
      else pure []
    for item in broker ++ CreditInput.pending rows do
      let key := (item.getObjValAs? String "pole").toOption.getD "broker"
      missing := missing.push (if linked then item.setObjVal! "pole" (.str s!"{id}.{key}") else item)
  return missing.toList

/-- Pred vyberem uplnych variant zjistime, ktere uhrny jeste vyzaduji potvrzeni.
Neuplnost ci chybu jedne varianty nesmime prenaset na ostatni. -/
def brokerPending (value : Json) : Except String String := do
  let root ← inputObj "$" value ["rok", "varianty", "druh"]
  let linked := root.field "druh" .null == .str "propojeny"
  let year := (← requiredAmount root "rok").toNat
  let vs ← expandedValues (Json.mkObj [("varianty", root.field "varianty" .null)])
  return (toJson (vs.zipIdx.map fun (v, i) =>
    match missingFor year s!"$.varianty[{i}]" v linked with
    | .ok items => toJson items
    | .error msg => .str msg)).compress

def annualParams (root : InputObj) : Except String (Params × Bool) := do
  let forms ← match root.field "korekce" (.str "formulare") with
    | .str "formulare" => pure true
    | .str "zadne" => pure false
    | _ => throw "$.korekce musí být formulare nebo zadne"
  let year := ((← optionalAmount root "rok").getD p2026.year).toNat
  let p ← match root.fields.get? "odhad", Params.ofYear? year with
    | some estimate, _ => parseEstimate estimate year
    | none, some p => pure p
    | none, none => throw s!"nepodporované období {year} pro roční DPFO"
  return (p, forms)

def parseColumns (p : Params) (forms : Bool) (j : InputObj) (fallback : String) (mode : ViewInput.Mode)
    (broker : Option Broker.Prepared) : Except String (List Variant) := do
  let (annual, manual) ← CreditInput.project j mode
  let v ← parseVariant p annual fallback mode
  let v ← if let some branch := mode.credit? then do
      if j.fields.contains "spoluprace" then throw s!"{j.path}: výklady zatím nelze spojit se spoluprací manželů"
      if v.view.isSome || (broker.bind (·.projection)).isSome then
        throw s!"{j.path}: nelze spojit různé otázky v jednom porovnání"
      let rows := (broker.map (·.rows)).getD []
      pure { v with view := some (CreditInput.record branch (rows ++ manual) (!rows.isEmpty)) }
    else pure v
  let v ← match broker.bind (·.projection) with
    | some a => pure { v with taxpayer := a.apply v.taxpayer, view := some (Broker.describeProjection a v.taxpayer) }
    | none =>
      if mode.policy.isSome then throw s!"{j.path}.broker.kontrakty: chybí podklady k porovnání"
      else pure v
  let columns ← expandCooperation p j (v.prepareForms p forms)
  -- Horni mez po rozdeleni spoluprace, pred vydaji a ztratami. Tuzemske mzdy ani
  -- samostatny zaklad nemohou pokryt zahranicni prijmy obecneho zakladu.
  for (v, k) in columns.zipIdx do
    let available := v.taxpayer.selfEmployed.income + otherTaxableIncome v.taxpayer p
    let excluded := otherTaxableIncome { other := v.taxpayer.other } p
    let assigned := (v.foreignGeneral.map fun f => if f.gross.isSome then f.gross10 else f.income10).sum
    if assigned > excluded || (v.foreignGeneral.map (·.treatyBase)).sum - assigned > available - excluded then
      let source := if k == 0 then j.path else j.path ++ ".spoluprace.manzel"
      throw s!"{source}.zapocetZahranicniDane: příjmy v obecném základu přesahují zdanitelné příjmy § 7 až 10 (ověřte prijem10 a dan10)"
  return columns

/-- Po chybe v klici dohledame dalsi preklepy podle katalogu. O platnosti vstupu
rozhoduje vzdy parser, katalog neslouzi k vypoctu ani k doplneni hodnot. -/
private partial def collectKeyErrors (groups : Json) (path : String) (kind value : Json) : List String := Id.run do
  if let .arr kinds := kind then
    return kinds.toList.flatMap fun k => collectKeyErrors groups path k value
  if let .arr items := value then
    let .ok elem := kind.getObjVal? "seznam" | return []
    return items.toList.zipIdx.flatMap fun (v, i) => collectKeyErrors groups s!"{path}[{i}]" elem v
  let .obj fields := value | return []
  let .str group := kind | return []
  let .ok spec := groups.getObjVal? group | return []
  let .ok (.obj own) := spec.getObjVal? "pole" | return []
  let parent := (do
    let base ← spec.getObjValAs? String "rozsiruje"
    (← (← groups.getObjVal? base).getObjVal? "pole").getObj?).toOption
  let members := own.toList ++ (parent.map (·.toList)).getD []
  let keys := members.map Prod.fst
  let keys := if group == "varianta" then "nazev" :: keys else keys
  let here := match inputObj path value keys (if group == "varianta" then InputNames.annualKeys else []) with
    | .error msg => [msg]
    | .ok _ => []
  return here ++ fields.toList.flatMap fun (key, v) => Id.run do
    let some field := members.lookup key | return []
    let .ok child := field.getObjVal? "typ" | return []
    return collectKeyErrors groups (path ++ "." ++ key) child v

def annualKeys := ["popis", "varianty", "rok", "odhad", "korekce"]

-- V propojenych planech muze byt volbaVykladu platnym ID osoby.
def annualVariantKeys := "volbaVykladu" :: "spoluprace" :: variantKeys

private def annualKeyErrors (value : Json) (error : String) : String := Id.run do
  unless error.contains ": neznámý klíč" do return error
  let .ok catalog := InputNames.catalog | return error
  let .ok groups := catalog.getObjVal? "skupiny" | return error
  let mut errors := #[]
  if let .error msg := inputObj "$" value annualKeys then errors := errors.push msg
  if let .ok estimate := value.getObjVal? "odhad" then
    errors := errors ++ (collectKeyErrors groups "$.odhad" (.str "odhad") estimate).toArray
  if let .ok (.arr vs) := value.getObjVal? "varianty" then
    for (v, i) in vs.toList.zipIdx do
      -- U odvozene varianty kontrolujeme jen jeji vlastni zmeny bez smazanych poli.
      let patch := if let .obj fields := v then
          if fields.contains "zaklad" then mergePatch .null (.obj (fields.erase "zaklad")) else v
        else v
      errors := errors ++ (collectKeyErrors groups s!"$.varianty[{i}]" (.str "varianta") patch).toArray
  return if errors.contains error then String.intercalate "\n" errors.toList else error

def parseAnnualColumns (p : Params) (forms : Bool) (j : InputObj) (name : String)
    (broker : Option Broker.Prepared) (mode : ViewInput.Mode := .disabled) : Except String (List Variant) :=
  (parseColumns p forms j name mode broker).mapError fun msg =>
    match broker with
    | some r => r.sourceError j.path msg
    | none => msg

private def parseAnnual (value : Json) (mode : ViewInput.Mode) : Except String (Params × List Variant × Json) := do
  let root ← inputObj "$" value annualKeys
  let (p, forms) ← annualParams root
  if let some v := root.fields.get? "popis" then
    unless v.getStr?.isOk do throw "$.popis musí být text"
  let some (.arr vs) := root.fields.get? "varianty" | throw "$.varianty musí být seznam"
  if vs.isEmpty then throw "$.varianty musí obsahovat alespoň jednu variantu"
  let mut variants : List Variant := []
  let mut earlier : List (String × Json × Nat × Nat) := []
  let mut expanded : List Json := []
  for (value, i) in vs.toList.zipIdx do
    let path := s!"$.varianty[{i}]"
    let (input, base) ← expandBase path value earlier
    let (annual, prepared) ← expandBroker p.year path input mode
    let j ← inputObj path annual annualVariantKeys InputNames.annualKeys
    -- Samostatnou rocni variantu bez kontraktu muzeme ukazat jako zaklad srovnani.
    let baseline := mode.policy.isSome && (prepared.bind (·.projection)).isNone
    if baseline then
      let other := j.field "ostatni" .null
      if j.fields.contains "spoluprace" || (other.getObjVal? "skupinyDerivatu").isOk ||
          (other.getObjVal? "derivaty").isOk then
        let name := (j.field "nazev" .null).getStr?.toOption.getD path
        throw s!"{name}: vedle kontraktů lze porovnat jen jednu osobu bez dalších derivátů. Vyberte --varianta."
    let columns ← parseAnnualColumns p forms j s!"varianta {i + 1}" prepared (if baseline then .single else mode)
    if mode.comparing then
      if earlier.any (fun e => some e.1 == columns.head?.map (·.name)) then
        throw s!"{path}.nazev: porovnání vyžaduje jedinečné názvy variant"
    let linked := columns.zipIdx.map fun (v, k) =>
      { v with broker := prepared.map (·.audit), base := base.bind fun (first, count) => if k < count then some (first + k) else none }
    earlier := earlier ++ [((columns.head?.map (·.name)).getD "", input, variants.length, columns.length)]
    expanded := expanded ++ [input]
    variants := variants ++ linked
  return (p, variants, Json.mkObj ([("rok", toJson p.year), ("varianty", toJson expanded),
    ("korekce", toJson (if forms then "formulare" else "zadne"))]
    ++ (root.fields.get? "odhad").toList.map (("odhad", ·))))

def parseWithViews (value : Json) (mode : ViewInput.Mode) : Except String (Params × List Variant × Json) := do
  let value ← InputNames.normalize value
  (parseAnnual value mode).mapError (annualKeyErrors value)

def parseVariants (value : Json) : Except String (Params × List Variant × Json) :=
  parseWithViews value .single

end CzTax
