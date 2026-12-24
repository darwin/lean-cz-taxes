import CzTax.Format
import CzTax.Vat.CrossBorder
import CzLaw.Dph.Preneseni.Model

/-! Podklady pro tuzemske preneseni danove povinnosti, spolecne prodeji i nakupu. Platcovstvi vlastni strany zna
evidence, platcovstvi protistrany, zatrideni plneni a jeho pouziti doklada vstup. O rezimu rozhoduje CzLaw. -/

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph CzLaw.Dph.Tuzemsko

def reverseSubjects : List (String × Preneseni.Subject) := [
  ("zlato", .gold), ("zprostredkovaniZlata", .goldAgency), ("nemovitaVec", .property), ("stavebniPrace", .construction),
  ("pracovnici", .workers), ("odpad", .scrap), ("zaruka", .collateral), ("vyhradaVlastnictvi", .retention),
  ("povolenky", .allowances), ("plodiny", .crops), ("kovy", .metals), ("mobilniTelefony", .phones),
  ("integrovaneObvody", .circuits), ("prenosnePocitace", .computers), ("herniKonzole", .consoles),
  ("certifikaty", .certificates), ("elektrina", .electricity), ("plyn", .gas), ("telekomunikace", .telecom)]

/-- Hranice pro hlasky, vzdy podle konstanty z narizeni. -/
def limitText : String := s!"{fmt Preneseni.selectedLimit} Kč"

def limitKeys := ["dohodaPreneseni", "zdanenyZaklad"]
def reverseKeys := ["preneseni", "ekonomickaCinnost", "nucenyProdej"] ++ limitKeys

structure Reverse where
  /-- Druh plneni, jak ho uvedl vstup. -/
  name : String
  /-- Protistrana je platce. -/
  partner : Bool
  /-- Ve `total` je nejdriv jen zaklad zdaneny uz driv, `settle` doplni cely doklad a platcovstvi vlastni strany. -/
  supply : Preneseni.Supply

def reverse (a : InputObj) (partnerKey : String) : Except String (Option Reverse) := do
  if !given a "preneseni" then
    forbid a (partnerKey :: reverseKeys) "pole patří jen k dokladu s polem preneseni"
    return none
  let name ← code a "preneseni" (reverseSubjects.map (·.1))
  let some subject := reverseSubjects.lookup name | throw s!"{a.path}.preneseni: neznámý druh plnění"
  let partner ← requiredFlag a partnerKey
  let acting ← if partner then requiredFlag a "ekonomickaCinnost" else flag a "ekonomickaCinnost"
  if !Preneseni.selected subject then
    forbid a limitKeys s!"hranice {limitText} se týká jen vybraného zboží"
  return some ⟨name, partner, {
    subject, payers := partner, acting, forced := ← flag a "nucenyProdej", agreed := ← flag a "dohodaPreneseni"
    total := ← centAmount a "zdanenyZaklad" }⟩

/-- Polozka dokladu, ktera se muze pocitat do hranice. -/
structure Offered where
  key : String
  reverse : Reverse
  base : Rat

/-- Vybrane zbozi na celem dokladu vcetne zakladu, ktery uz byl zdaneny driv. -/
def wholeGoods (items : List Offered) (key : String) : Rat :=
  ((items.filter fun x => x.key == key && Preneseni.selected x.reverse.supply.subject).map
    fun x => x.reverse.supply.total + x.base).sum

def Reverse.settle (r : Reverse) (own : Bool) (items : List Offered) (key : String) : Reverse :=
  { r with supply := { r.supply with payers := r.partner && own, total := wholeGoods items key } }

def Reverse.applies (r : Reverse) (d : PlainDate) : Bool := (Preneseni.obstacle d r.supply).isNone

/-- Zaklad vybraneho zbozi, ktery do preneseni nepatri jen kvuli hranici. -/
def Reverse.under (r : Reverse) (d : PlainDate) : Option Rat :=
  if Preneseni.obstacle d r.supply == some .limit then some r.supply.total else none

private def basis : Preneseni.Subject → String
  | .gold => "§ 92b odst. 2"
  | .goldAgency => "§ 92b odst. 3"
  | .scrap => "§ 92c"
  | .property => "§ 92d"
  | .construction => "§ 92e odst. 1"
  | .workers => "§ 92e odst. 2"
  | .collateral => "§ 92ea písm. a)"
  | .retention => "§ 92ea písm. b)"
  | _ => "§ 92f a § 2 nařízení vlády č. 361/2014 Sb."

def Reverse.reason (r : Reverse) (d : PlainDate) : String :=
  match Preneseni.obstacle d r.supply with
  | none => s!"Daň přiznává odběratel ({basis r.supply.subject})"
  | some .status => s!"Dodavatel i odběratel musí být ke dni plnění plátci (§ 92a odst. 1 a {if d.year.toInt < 2025 then 5 else 6})"
  | some .capacity => "Odběratel plnění nepoužije pro ekonomickou činnost (§ 92a odst. 2 a 3)"
  | some .forced => "Jde o nucený prodej obchodního majetku (§ 92a odst. 4)"
  | some .limit => s!"Vybrané zboží nepřesahuje {limitText} bez daně a strany se na přenesení písemně nedohodly " ++
      "(§ 2 odst. 2 a 5 nařízení vlády č. 361/2014 Sb.)"

def reverseJson (r : Option Reverse) (d : PlainDate) : List (String × Json) :=
  r.toList.map fun r => ("preneseni", Json.mkObj [("druh", toJson r.name), ("pouzito", toJson (r.applies d)),
    ("kod", toJson (if r.applies d then some (Preneseni.code r.supply) else none)), ("duvod", toJson (r.reason d))])

end CzTax.Vat
