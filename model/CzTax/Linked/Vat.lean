import CzTax.Linked.Inputs
import CzTax.Vat

/-! Jedina evidence pro daneho platce, vzajemny obchod ma dve strany a jedinou uhradu. -/

namespace CzTax.Linked
open Lean

structure Ledger where
  id : String
  vat : Json
  included : Bool
  annual : InputObj
  links : List (String × String)

private def Ledger.find (l : Ledger) (kind id : String) : Option Json := do
  let .arr records ← (l.vat.getObjVal? kind).toOption | none
  records.find? fun r => (r.getObjVal? "id").toOption == some (.str id)

private def verify (ledgers : List Ledger) (l : Ledger) (id other : String) : Except String Unit := do
  let path := s!"{l.id}.dph.vazby.{id}"
  let some r := ledgers.find? (·.id == other) | throw s!"{path}: chybí evidence protistrany {other}"
  unless other != l.id && r.links.lookup id == some l.id do throw s!"{path}: chybí vzájemný odkaz stejného dokladu"
  let some sale := l.find "prodeje" id | do
    unless (l.find "nakupy" id).isSome && (r.find "prodeje" id).isSome do throw s!"{path}: chybí prodej nebo nákup"
    return
  let some purchase := r.find "nakupy" id | throw s!"{path}: chybí nákup protistrany"
  let read (v : Json) (key : String) := (v.getObjVal? key).toOption.getD .null
  if !(read purchase "dodavatel").isNull then
    throw s!"{path}: službu od dodavatele neusazeného v tuzemsku nelze propojit s tuzemským prodejem"
  if (read sale "odberatel").getStr?.toOption.getD "tuzemsky" != "tuzemsky" then
    throw s!"{path}: prodej zahraničnímu odběrateli nelze propojit s tuzemským nákupem"
  let transfer (v : Json) := (v.getObjVal? "preneseni").toOption.map fun x => (read x "druh", read x "pouzito")
  let reversed := (transfer sale).any (·.2 == .bool true)
  if transfer sale != transfer purchase then
    throw s!"{path}: druh plnění a podklady o režimu přenesení musí vést u obou stran ke stejnému výsledku"
  -- V preneseni dodavatel dan neuctuje a doplni ji az odberatel.
  if read sale "uskutecneni" != read purchase "datum" ||
      (if reversed then ["sazba", "zaklad"] else ["sazba", "zaklad", "dan"]).any (fun k => read sale k != read purchase k) then
    throw s!"{path}: datum plnění, sazba, základ a daň musí souhlasit"
  let number := read sale "cisloDokladu"
  if !number.isNull && !(read purchase "cisloDokladu").isNull && number != read purchase "cisloDokladu" then
    throw s!"{path}: číslo dokladu musí u obou stran souhlasit, kontrolní hlášení se podle něj párují"
  let paid := read purchase "zaplaceno"
  let ok := match read sale "platby" with
    | .arr #[] => paid.isNull
    | .arr #[x] => read x "datum" == paid && read x "castka" == read sale "celkem"
    | _ => false
  if !ok then throw s!"{path}: doložte stejnou jedinou plnou úhradu na obou stranách"
  -- § 46 odst. 4: u spojenych a blizkych osob ma zakon za to, ze dodavatel o nezaplaceni predem vedel.
  let changed (v : Json) (key : String) := ((read (read v key) "zmeny").getArr?.toOption.getD #[])
  if !(changed sale "nedobytnost").isEmpty || (changed purchase "neuhrazeno").any fun x => read x "podleDodavatele" == .bool true then
    throw (s!"{path}: opravu daně z nezaplaceného prodeje mezi propojenými doklady nepočítáme. U spojených a blízkých osob ji " ++
      "zákon zpravidla nedovolí (§ 46 odst. 3 písm. c) a odst. 4), u ostatních vazbu vynechte")

def ledgers (p : Plan) (adults : List String) : Except String (List Ledger) := do
  let mut result := []
  let companies := p.list "firma"
  for id in adults ++ companies do
    let o ← p.get id
    unless has o "dph" do continue
    -- Pravni formu platce zna plan z druhu subjektu.
    let supported := (Vat.keys.erase "rok").erase "pravnickaOsoba"
    let d ← o.object "dph" (supported ++ ["vazby", "zahrnuto", "potvrzenaNula"])
    let zero ← flag d "potvrzenaNula"
    if zero && ["nakupy", "prodeje", "opravy", "vyporadani", "vazby"].any (has d) then
      throw s!"{d.path}: potvrzená nula nemůže obsahovat doklady nebo platby"
    unless zero || ["nakupy", "prodeje", "opravy", "vyporadani"].any (has d) do
      throw s!"{d.path}: doložte evidenci DPH nebo potvrzenaNula"
    let included ← if zero then pure true else requiredFlag d "zahrnuto"
    let links ← (← entries d "vazby").mapM fun (key, value) => do
      let .str other := value | throw s!"{d.path}.vazby.{key}: uveďte ID protistrany"
      return (key, other)
    let data := ((only d supported).setObjVal! "rok" (toJson p.year)).setObjVal! "pravnickaOsoba" (toJson (companies.contains id))
    let vat ← (Vat.compute data).mapError fun e => s!"{d.path}: {e}"
    let annual ← (vat.getObjVal? "penize" >>= (·.getObjVal? "proRocniModel"))
    let values ← inputObj d.path annual ["prijmy", "vydaje", "vynosy", "naklady"]
    result := (⟨id, vat, included, values, links⟩ : Ledger) :: result
  for l in result do
    for (key, other) in l.links do verify result l key other
  return result

def ledgerFields (ledgers : List Ledger) (id : String) : Fields :=
  match ledgers.find? (·.id == id) with
  | none => [("dph", .null), ("tokDph", .null)]
  | some l =>
    [("dph", l.vat), ("dphZahrnuto", toJson l.included),
     ("tokDph", (l.vat.getObjVal? "penize" >>= (·.getObjVal? "tok")).toOption.getD .null)]

def vatAdjustment (ledgers : List Ledger) (id : String) : Except String Int := do
  let some l := ledgers.find? (·.id == id) | return 0
  if l.included then return 0
  return (← signedAmount l.annual "vynosy") - (← signedAmount l.annual "naklady")

def vatBusiness (ledgers : List Ledger) (id : String) (data : Json) : Except String Json := do
  let some l := ledgers.find? (·.id == id) | return data
  if l.included then return data
  let .ok (.obj fields) := data.getObjVal? "osvc" | throw s!"{id}.dph: pro přenos doložte osvc.zivnost"
  let o : InputObj := ⟨id ++ ".osvc", fields⟩
  let gross := (← requiredAmount o "zivnost") + (← signedAmount l.annual "prijmy")
  let mut entry := Json.mkObj [("zivnost", toJson gross)]
  if (← expMode o "vydaje") == .actual then
    let cost := (← requiredAmount o "skutecneVydaje") + (← signedAmount l.annual "vydaje")
    entry := entry.setObjVal! "skutecneVydaje" (toJson cost)
  return mergePatch data (Json.mkObj [("osvc", entry)])

end CzTax.Linked
