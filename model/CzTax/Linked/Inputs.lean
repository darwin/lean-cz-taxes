import CzTax.Variants

/-! Stala ID, rozsah varianty, spolecne deti a uvery. -/

namespace CzTax.Linked
open Lean CzLaw.Zdp.Dpfo

abbrev Registry := List (String × String)
abbrev Fields := List (String × Json)

/-- Pred zavedenim samostatneho zakladu vstupuje zahranicni podil do obecneho zakladu § 8. -/
def dividendPatch (year : Nat) (data : Json) (income : Int) (sources : List Json) : Except String Json := do
  let base := if year == 2020 then "obecny" else "samostatny"
  let credits := sources.map fun s => s.setObjVal! "zaklad" (.str base)
  let mut dest := ("samostatnyZaklad", Json.mkObj [("zahranicniDividendy", toJson income)])
  if year == 2020 then
    let .obj fields := (data.getObjVal? "kapital").toOption.getD (Json.mkObj [])
      | throw "kapital musí být objekt"
    let existing ← num ⟨"kapital", fields⟩ "ostatni"
    dest := ("kapital", Json.mkObj [("ostatni", toJson (existing + income))])
  return Json.mkObj [dest, ("zapocetZahranicniDane", toJson credits)]

def ids (r : Registry) (kind : String) : List String := (r.filter (·.2 == kind)).map Prod.fst

def keys : String → List String
  | "osoba" => variantKeys.erase "nazev" ++
    ["volbaVykladu", "dph", "pouzeEvidence", "prohlaseniU", "slevyPojistneho", "prispevekNaSporeni", "pojistovna", "detiUPlatce", "rodice", "zahranicniDividenda", "dalsiTok", "broker", "tokBrokera"]
  | "firma" => ["dph", "vysledekPredMzdou", "starsiZisk", "vyplataZisku", "ucast", "rozhodnuti", "kontrolyDrzby", "dppo", "mzda", "zauctovaneMzdy", "rozhodnutoDne",
      "vyplacenoDne", "zaverkaDne", "rozhodnyDen", "vynosyZahrnuty", "primeNaklady", "prokazanaRezie",
      "rozpisOdvodu", "uhrazeneOdvody", "urazovePojisteni"]
  | "zahranicniSubjekt" => ["rezidence", "forma", "role", "klasifikace", "platby"]
  | "domacnost" => ["clenove", "clenstvi", "manzele", "deti", "spoluprace"]
  | "hypoteka" => ["domacnost", "dluznici", "uroky", "urokyMesicu", "uplatnuje", "obstaranoDne", "poradi", "mesice"]
  | "sverenskyFond" => ["zakladatel", "spravci", "obmysleni", "ziskKPlneni", "majetek", "plneni", "jednajiSpolecne",
      "platnost", "vynosyZahrnuty", "primeNaklady", "prokazanaRezie", "dppo", "vynosy", "naklady", "ceskyFond"]
  | _ => []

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
  return r

structure Plan where
  registry : Registry
  data : InputObj
  year : Nat

def Plan.list (p : Plan) (kind : String) := ids p.registry kind

def Plan.get (p : Plan) (id : String) : Except String InputObj := do
  let some kind := p.registry.lookup id | throw s!"{p.data.path}.{id}: neznámé ID"
  p.data.object id (keys kind) (if kind == "osoba" then InputNames.personKeys else [])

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

def interestCommand (data : Json) : Except String String := do
  let d ← inputObj "$" data ["rok", "uroky", "urokyMesicu", "urokyStare", "urokyStareMesicu", "urokyDomacnostMesicu"]
  let some params := Params.ofYear? ((← optionalAmount d "rok").getD p2026.year).toNat
    | throw "nepodporovaný rok úroků"
  return toString (← parseInterest params d).interest

end CzTax.Linked
