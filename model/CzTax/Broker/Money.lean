import CzTax.Input

/-! Spolecna kontrola plateb, kurzu a haleru ve vypisu. -/

namespace CzTax.Broker
open Lean

/-- Platby, srazky, obraty a zustatky v puvodni mene maji stejnou presnost. -/
def statementPlaces : Nat := 20

def statementAmount (a : InputObj) (key : String) (signed := false) : Except String Rat :=
  preciseAmount a key statementPlaces signed

structure Payment where
  day : Std.Time.PlainDate
  rate : Rat
  original : Rat
  czk : Rat

structure Rates where
  methods : Std.TreeMap Int String := {}
  quotes : Std.TreeMap String Rat := {}

def checkMethod (path method : String) : Except String Unit := do
  unless ["denni", "jednotny"].contains method do throw s!"{path}.metodaKurzu: zvolte denni nebo jednotny"

def checkId (path id : String) : Except String Unit := do
  unless identifier id do
    throw s!"{path}: neplatné ID"

/-- U haleroveho zbytku musi sousedni haler dolozit uzivatel. -/
def convert (a : InputObj) (key : String) (value rate : Rat) : Except String Rat := do
  let cents := value * rate * 100
  let field := key ++ "Kc"
  unless a.fields.contains field do
    if cents.den != 1 then throw s!"{a.path}.{field}: potvrďte částku na haléře"
    return value * rate
  let confirmed ← centAmount a field
  checkConversion (a.path ++ "." ++ field) cents (confirmed * 100).floor
  return confirmed

/-- Poplatky dolozi polozky, nebo potvrzeni, ze zadne nejsou. Oboji zaroven si odporuje. -/
def checkFees (a : InputObj) (key : String) (missing : Bool) : Except String Unit := do
  let confirmed ← flag a "bezPoplatku"
  if missing && !confirmed then
    throw s!"{a.path}.{key}: přiřaďte všechny poplatky, nebo potvrďte bezPoplatku = ano"
  if !missing && confirmed then
    throw s!"{a.path}.bezPoplatku: poplatky už jsou uvedené, pole vynechte nebo zadejte ne"

def account (a : InputObj) (fallback : String := "hlavni") : Except String String := do
  unless a.fields.contains "ucet" do return fallback
  let id ← label a "ucet"
  checkId (a.path ++ ".ucet") id
  return id

def currencyCode (a : InputObj) : Except String String := do
  let currency ← requiredText a "mena"
  unless currency.length == 3 && currency.toList.all Char.isUpper do
    throw s!"{a.path}.mena: očekávám třípísmenný kód měny"
  return currency

def payment (a : InputObj) (method : String) (rates : Rates) : Except String (Payment × Rates) := do
  let day ← requiredDate a "den"
  let method ← if a.fields.contains "metodaKurzu" then requiredText a "metodaKurzu" else pure method
  checkMethod a.path method
  if (rates.methods.get? day.year.toInt).any (· != method) then
    throw s!"{a.path}.metodaKurzu: různé metody pro stejný rok"
  let _ ← account a
  let currency ← currencyCode a
  let rate ← exchangeRate a currency (← requiredAmount a "jednotek")
  let key := currency ++ (if method == "denni" then toString day else toString day.year.toInt)
  if (rates.quotes.get? key).any (· != rate) then
    throw s!"{a.path}.kurz: různý kurz téže měny pro stejné období"
  let original ← statementAmount a "castka"
  let czk ← convert a "castka" original rate
  return (⟨day, rate, original, czk⟩,
    ⟨rates.methods.insert day.year.toInt method, rates.quotes.insert key rate⟩)

def paymentKeys := ["den", "mena", "kurz", "jednotek", "castka", "castkaKc", "ucet"]
def costKeys := "metodaKurzu" :: paymentKeys

end CzTax.Broker
