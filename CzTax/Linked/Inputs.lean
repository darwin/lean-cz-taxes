import CzTax.Variants

/-! Stala ID, rozsah varianty, spolecne deti a uvery. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo

abbrev Registry := List (String × String)
abbrev Fields := List (String × Json)

def ids (r : Registry) (kind : String) : List String := (r.filter (·.2 == kind)).map Prod.fst

def keys : String → List String
  | "osoba" => variantKeys.erase "nazev" ++
    ["pouzeEvidence", "prohlaseniU", "rodice", "zahranicniDividenda", "dalsiTok"]
  | "firma" => ["vysledekPredMzdou", "starsiZisk", "vyplataZisku", "ucast", "mzda", "rozhodnutoDne",
      "vyplacenoDne", "zaverkaDne", "rozhodnyDen", "vynosyZahrnuty", "primeNaklady", "prokazanaRezie"]
  | "domacnost" => ["clenove", "manzele", "deti"]
  | "hypoteka" => ["domacnost", "dluznici", "uroky", "urokyMesicu", "uplatnuje"]
  | "sverenskyFond" => ["zakladatel", "spravci", "obmysleni", "ziskKPlneni", "majetek", "plneni", "jednajiSpolecne"]
  | _ => []

def identifier (s : String) : Bool :=
  s.toList.head?.any Char.isAlpha && s.toList.all (fun c => c.isAlphanum || c == '_')

def label (o : InputObj) (k : String) : Except String String := do
  let text ← requiredText o k
  if o.field k .null != .str text || text.toList.any (fun c =>
      c.toNat < 32 || (127 ≤ c.toNat && c.toNat ≤ 159) || c.toNat == 0x2028 || c.toNat == 0x2029) then
    throw s!"{o.path}.{k} musí být jednořádkový text bez krajních mezer"
  return text

def entries (o : InputObj) (key : String) : Except String Fields := do
  let .obj obj := o.field key (Json.mkObj []) | throw s!"{o.path}.{key} musí být objekt podle ID"
  for (name, _) in obj.toList do
    unless identifier name do throw s!"{o.path}.{key}: ID musí mít tvar názvu pole"
  return obj.toList

def registry (root : InputObj) : Except String Registry := do
  let reserved := variantKeys ++ ["rok", "roky", "verze", "varianta", "pouzij", "odeber", "korekce",
    "odhad", "zaklad", "druh", "prozkoumej", "z", "prevezmi", "rovnymDilem", "subjekt", "cil",
    "seskupitPodle", "subjekty", "varianty", "udaje", "pruzkumy", "pruzkum", "zmeny"]
  let r ← (← entries root "subjekty").mapM fun (id, value) => do
    let o ← inputObj ("$.subjekty." ++ id) value ["druh", "nazev"]
    if reserved.contains id || !(keys id).isEmpty then throw s!"{o.path}: vyhrazené ID"
    let kind ← label o "druh"
    let _ ← label o "nazev"
    if (keys kind).isEmpty then throw s!"{o.path}.druh: neznámý druh subjektu"
    return (id, kind)
  if r.isEmpty then throw "$.subjekty: chybí deklarace"
  for kind in ["domacnost", "hypoteka"] do
    if (ids r kind).length > 1 then throw s!"$.subjekty: zatím podporujeme jen jednu položku druhu {kind}"
  return r

structure Plan where
  registry : Registry
  data : InputObj
  year : Nat

def Plan.list (p : Plan) (kind : String) := ids p.registry kind

def Plan.get (p : Plan) (id : String) : Except String InputObj := do
  let some kind := p.registry.lookup id | throw s!"{p.data.path}.{id}: neznámé ID"
  p.data.object id (keys kind)

def has (o : InputObj) (k : String) : Bool := o.fields.contains k

def only (o : InputObj) (ks : List String) : Json :=
  Json.mkObj (o.fields.toList.filter fun (k, _) => ks.contains k)

def references (o : InputObj) (k : String) (allowed : List String) : Except String (List String) := do
  let .arr a := o.field k .null | throw s!"{o.path}.{k} musí být seznam ID"
  let names ← a.toList.mapM fun v => do
    let .str name := v | throw s!"{o.path}.{k} musí obsahovat ID"
    unless allowed.contains name do throw s!"{o.path}.{k}: neznámý odkaz nebo nesprávný druh subjektu"
    return name
  uniqueIds (o.path ++ "." ++ k) names
  return names

def Plan.parents (p : Plan) (id : String) : Except String (List String) := do
  let o ← p.get id
  if !has o "rodice" then return []
  references o "rodice" ((p.list "osoba").erase id)

def Plan.adults (p : Plan) : Except String (List String) := do
  (p.list "osoba").filterM fun id => do
    let o ← p.get id
    let _ ← p.parents id
    if ← flag o "pouzeEvidence" then
      let _ ← inputObj o.path (.obj o.fields) ["pouzeEvidence", "rodice"]
      return false
    return true

structure Family where
  id : String := ""
  members : List String := []
  children : List (String × Json) := []
  shared : Bool := false
  mortgage : String := ""
  deductions : Fields := []
  allocation : Json := .null
  deriving Inhabited

def family (p : Plan) (adults : List String) : Except String Family := do
  let some id := (p.list "domacnost").head? | do
    unless (p.list "hypoteka").isEmpty do throw s!"{p.data.path}: hypotéka vyžaduje domácnost"
    return {}
  let h ← p.get id
  let all ← references h "clenove" (p.list "osoba")
  let members := adults.filter all.contains
  unless members.length == 2 do throw s!"{h.path}.clenove: očekávám dvě osoby s vlastním výpočtem"
  if has h "manzele" then
    unless (← references h "manzele" members).length == 2 do throw s!"{h.path}.manzele: uveďte oba manžele"
  let mut children := []
  let mut seen := []
  for (child, data) in ← entries h "deti" do
    let c ← inputObj (h.path ++ ".deti." ++ child) data ["rodice", "poradi", "mesice", "ztpp", "uplatnuje"]
    unless all.contains child && !members.contains child do
      throw s!"{c.path}: dítě musí být členem domácnosti pouze v evidenci"
    let parents ← references c "rodice" members
    let claims ← label c "uplatnuje"
    unless parents.contains claims do throw s!"{c.path}.uplatnuje: vyberte oprávněného rodiče"
    let order ← requiredAmount c "poradi"
    if order == 0 then throw s!"{c.path}.poradi musí být kladné"
    let _ ← flag c "ztpp"
    for m in (← claimMonths c "mesice" false).getD (List.finRange 12) do
      if seen.contains (order, m) then throw s!"{c.path}.poradi: stejné pořadí už má jiné dítě v měsíci {m.val + 1}"
      seen := (order, m) :: seen
    children := (claims, only c ["poradi", "mesice", "ztpp"]) :: children
  let f : Family := { id, members, children := children.reverse, shared := has h "deti" }
  let some mortgage := (p.list "hypoteka").head? | return f
  let m ← p.get mortgage
  unless (← label m "domacnost") == id do throw s!"{m.path}.domacnost: neznámá domácnost"
  let borrowers ← references m "dluznici" members
  if borrowers.length != 2 then throw s!"{m.path}.dluznici: očekávám oba účastníky smlouvy"
  let choice ← label m "uplatnuje"
  let split := choice == "rovnymDilem"
  unless split || borrowers.contains choice do throw s!"{m.path}.uplatnuje: vyberte dlužníka nebo rovnymDilem"
  let _ ← requiredAmount m "uroky"
  let amount := (← parseInterest m).interest
  let share := if split then amount / 2 else amount
  let recipients := if split then borrowers else [choice]
  let deduction := (only m ["uroky", "urokyMesicu"]).setObjVal! "urokyPodilPoLimitu" (toJson share)
  let allocation := Json.mkObj [("poLimitu", toJson amount), ("neuplatneno", toJson (amount - share * recipients.length)),
    ("podily", Json.mkObj (recipients.map (·, toJson share)))]
  return { f with mortgage, allocation, deductions := recipients.map (·, deduction) }

def Family.apply (family : Family) (id : String) (o : InputObj) (data : Json) : Except String Json := do
  unless family.members.contains id do return data
  let mut result := data
  if family.shared then
    let personal ← entries o "osobni"
    if (personal.lookup "deti").isSome then
      throw s!"{o.path}.osobni.deti: děti už zadává domácnost"
    let mine := (family.children.filter (·.1 == id)).map Prod.snd
    unless mine.isEmpty do
      result := mergePatch result (Json.mkObj [("osobni", Json.mkObj [("deti", toJson mine)])])
  if !family.mortgage.isEmpty then
    for (key, _) in ← entries o "odpocty" do
      if key.startsWith "uroky" then throw s!"{o.path}.odpocty.{key}: úroky už zadává domácnost"
    if let some d := family.deductions.lookup id then
      result := mergePatch result (Json.mkObj [("odpocty", d)])
  return result

def interestCommand (data : Json) : Except String String := do
  let d ← inputObj "$" data ["uroky", "urokyMesicu", "urokyStare", "urokyStareMesicu", "urokyDomacnostMesicu"]
  return toString (← parseInterest d).interest

end CzTax.Linked
