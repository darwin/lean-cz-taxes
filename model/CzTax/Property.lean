import CzTax.Format
import CzTax.Vat.Input
import CzLaw.Dnv.Osvobozeni.Model
import CzLaw.Dnv.Priznani.Theorems

/-! Evidence nemovitosti. Rozdeli pozemky, stavby a jednotky na listy priznani a kazdy list spocita pravidly `CzLaw.Dnv`. -/

namespace CzTax.Property

open Lean (Json toJson)
open CzLaw.Dnv.Vypocet CzLaw.Dnv.Osvobozeni CzLaw.Dnv.Priznani
open CzLaw.DanovyRad.Deadlines (Deadline)
open CzTax.Vat (code given money)

/-- Katastralni uzemi a jeho koeficienty. -/
structure Area where
  id : String
  town : Option Rat
  localFactor : Option Rat
  price : Option Rat
  region : Option String

/-- Vlastnosti, podle kterych nemovitosti patri na spolecny list. -/
structure Key where
  land : Bool
  letter : String
  object : String
  area : String
  town : Rat
  terms : Terms
  storeys : Nat := 0
  protectedArea : Bool := false
  sharedLand : Bool := false
  /-- Budova jednotky do roku 2025 a stavba nebo jednotka s osvobozenim, ktera ma vzdy vlastni list. -/
  alone : String := ""
  deriving DecidableEq

inductive Kind where
  | ground (g : Ground)
  | building (u : Use)
  | unit (u : Use)

/-- Zmena nemovitosti proti poslednimu priznani. -/
inductive Change where
  | acquired
  /-- Nabyta nemovitost, jejiz vklad katastr zapsal az v tomto roce. -/
  | registered (d : Std.Time.PlainDate)
  | altered

/-- Jedna nemovitost po kontrole vstupu. -/
structure Item where
  id : String
  key : Key
  kind : Kind
  /-- Vymera nebo plocha, ze ktere se pocita dan. -/
  size : Rat
  built : Rat := 0
  exempt : Rat := 0
  business : Rat := 0
  /-- Duvod, proc nemovitost na zadny list nepatri. -/
  outside : Option String := none
  /-- Uplatnene osvobozeni pro vystup. -/
  relief : Option (List (String × Json)) := none
  /-- Casove omezene osvobozeni, ktere se letos v priznani uplatni poprve. -/
  firstClaim : Bool := false
  change : Option Change := none
  /-- Mistni koeficient nikdo nezadal, plati proto 1 podle § 12 odst. 3. -/
  unstated : Bool := false

def areaKeys := ["id", "koeficientObce", "mistniKoeficient", "cenaPudy", "kraj"]
def commonKeys := ["id", "uzemi", "druh", "podil", "koeficientObce", "mistniKoeficient", "osvobozeni", "zmena", "zapsano"]
def groundKeys := commonKeys ++ ["vyuziti", "podnikani", "vymera", "zastaveno"]
def buildingKeys := commonKeys ++ ["podnikani", "zastavenaPlocha", "dalsiPodlazi", "chraneneUzemi", "podnikaniPlocha"]
def unitKeys := commonKeys ++ ["podnikani", "podlahovaPlocha", "podilNaPozemku", "budova", "podnikaniPlocha"]
def soldKeys := ["id", "uzemi"]
def reliefKeys := ["pismeno", "vymera", "podlahovaPlocha", "celkovaPodlahovaPlocha", "rokUdalosti"]

def groundKinds := ["ornaPuda", "chmelnice", "vinice", "zahrada", "ovocnySad", "trvalyTravniPorost", "lesniPozemek",
  "zastavenaPlocha", "ostatniPlocha", "stavebniPozemek", "zpevnenaPlocha"]
def groundUses := ["neplodnaPuda", "zamokrenaPlocha", "mezStran", "zelen", "jinaPlocha", "ostatni"]
def buildingKinds := ["obytnyDum", "prislusenstviDomu", "rekreace", "prislusenstviRekreace", "garaz", "podnikani", "ostatniStavba"]
def unitKinds := ["byt", "garaz", "podnikani", "ostatniJednotka"]
def changeKinds := ["nabyti", "uprava"]
def businessKinds := ["zemedelstvi", "prumysl", "ostatni"]

private def square (a : InputObj) (key : String) : Except String Rat := preciseAmount a key 2

private def positiveSquare (a : InputObj) (key : String) : Except String Rat := do
  let value ← square a key
  if value ≤ 0 then throw s!"{a.path}.{key} musí být větší než nula"
  return value

private def townFactor (a : InputObj) : Except String (Option Rat) := do
  if !given a "koeficientObce" then return none
  let value ← preciseAmount a "koeficientObce" 1
  if !townFactors.contains value then
    throw s!"{a.path}.koeficientObce: očekávám {String.intercalate "; " (townFactors.map fmtAmount)}"
  return some value

private def localValue (a : InputObj) (maximum : Rat := localMaximum) : Except String (Option Rat) := do
  if !given a "mistniKoeficient" then return none
  let value ← preciseAmount a "mistniKoeficient" 1
  if value < localMinimum || maximum < value then
    throw s!"{a.path}.mistniKoeficient: očekávám {fmtAmount localMinimum} až {fmtAmount maximum}"
  return some value

private def area (a : InputObj) : Except String Area := do
  let price ← if given a "cenaPudy" then some <$> preciseAmount a "cenaPudy" 2 else pure none
  if price.any (· ≤ 0) then throw s!"{a.path}.cenaPudy musí být větší než nula"
  return { id := ← label a "id", town := ← townFactor a, localFactor := ← localValue a, price
           region := ← if given a "kraj" then some <$> requiredText a "kraj" else pure none }

private def share (a : InputObj) : Except String Rat := do
  if !given a "podil" then return 1
  let f ← a.object "podil" ["citatel", "jmenovatel"]
  let numerator ← requiredAmount f "citatel"
  let denominator ← requiredAmount f "jmenovatel"
  if numerator = 0 || denominator < numerator then throw s!"{f.path}: očekávám kladný podíl nejvýše 1"
  return (numerator : Rat) / denominator

/-- Osvobozeni plati pro zadany rok. Skoncene nebo jeste nezacate se vynecha s duvodem. -/
private def reliefTerm (a : InputObj) (year : Nat) (years : Option Nat) (claimed : Bool) :
    Except String (Bool × Bool × List (String × Json)) := do
  let some years := years | do
    if given a "rokUdalosti" then throw s!"{a.path}.rokUdalosti patří jen k časově omezenému osvobození"
    return (true, false, [])
  let event := (← requiredAmount a "rokUdalosti").toNat
  if event < 1900 || year < event then throw s!"{a.path}.rokUdalosti: očekávám rok nejpozději {year}"
  return (inForce year event years, claimsRelief year event claimed, [("posledniRok", toJson (lastYear event years))])

private def refuseBusiness (a : InputObj) : Except String Unit := do
  if given a "podnikani" then throw s!"{a.path}.podnikani patří jen k ploše nebo stavbě pro podnikání"

private def businessUse (a : InputObj) : Except String (String × Use) := do
  match ← code a "podnikani" businessKinds with
  | "zemedelstvi" => return ("zemedelstvi", .farming)
  | "prumysl" => return ("prumysl", .industry)
  | other => return (other, .business)

/-- Pismeno priznani, skupina a popis pozemku. -/
private def groundKind (a : InputObj) : Except String (String × Ground × String) := do
  let kind ← code a "druh" groundKinds
  if kind != "zpevnenaPlocha" then refuseBusiness a
  if kind != "ostatniPlocha" && given a "vyuziti" then throw s!"{a.path}.vyuziti patří jen k druhu ostatniPlocha"
  match kind with
  | "trvalyTravniPorost" => return ("B", .grassland, "trvalý travní porost")
  | "lesniPozemek" => return ("C", .forest, "lesní pozemek")
  | "zastavenaPlocha" => return ("E", .courtyard, "zastavěná plocha a nádvoří")
  | "stavebniPozemek" => return ("F", .buildingPlot, "stavební pozemek")
  | "zpevnenaPlocha" =>
    match (← businessUse a).2 with
    | .farming => return ("X", .farmPaving, "zpevněná plocha pro zemědělství")
    | _ => return ("Y", .otherPaving, "zpevněná plocha pro ostatní podnikání")
  | "ostatniPlocha" =>
    match ← code a "vyuziti" groundUses with
    | "ostatni" => return ("G", .otherArea, "ostatní plocha")
    | "jinaPlocha" => return ("Q", .miscellaneous, "jiná plocha")
    | _ => return ("W", .unusable, "nevyužitelná ostatní plocha")
  | _ => return ("A", .farmland, "orná půda, chmelnice, vinice, zahrada a ovocný sad")

private def buildingKind (a : InputObj) : Except String (String × Use × String) := do
  let kind ← code a "druh" buildingKinds
  if kind != "podnikani" then refuseBusiness a
  match kind with
  | "obytnyDum" => return ("H", .house, "budova obytného domu")
  | "prislusenstviDomu" => return ("I", .outbuilding, "příslušenství obytného domu")
  | "rekreace" => return ("J", .cottage, "budova pro rodinnou rekreaci")
  | "prislusenstviRekreace" => return ("K", .cottageOutbuilding, "doplňková budova k rekreaci")
  | "garaz" => return ("L", .garage, "garáž")
  | "podnikani" =>
    match ← businessUse a with
    | (_, .farming) => return ("M", .farming, "stavba pro zemědělské podnikání")
    | (_, .industry) => return ("N", .industry, "stavba pro průmysl")
    | (_, u) => return ("O", u, "stavba pro ostatní podnikání")
  | _ => return ("P", .otherBuilding, "ostatní zdanitelná stavba")

private def unitKind (a : InputObj) : Except String (String × Use × String) := do
  let kind ← code a "druh" unitKinds
  if kind != "podnikani" then refuseBusiness a
  match kind with
  | "byt" => return ("R", .otherUnit, "byt")
  | "garaz" => return ("V", .garage, "garáž v domě s jednotkami")
  | "podnikani" =>
    match ← businessUse a with
    | (_, .farming) => return ("S", .farming, "jednotka pro zemědělské podnikání")
    | (_, .industry) => return ("T", .industry, "jednotka pro průmysl")
    | (_, u) => return ("U", u, "jednotka pro ostatní podnikání")
  | _ => return ("Z", .otherUnit, "ostatní zdanitelná jednotka")

private def findArea (a : InputObj) (areas : List Area) : Except String Area := do
  let id ← requiredText a "uzemi"
  let some found := areas.find? (·.id == id) | throw s!"{a.path}.uzemi: území {id} v evidenci chybí"
  return found

/-- Koeficient obce potrebuje jen cast nemovitosti. U ostatnich ho neprijmeme, aby zadani neslibovalo ucinek. -/
private def chosenTown (a : InputObj) (place : Area) (needed : Bool) : Except String Rat := do
  let own ← townFactor a
  if !needed then
    if own.isSome then throw s!"{a.path}.koeficientObce se u tohoto druhu nepoužije"
    return 1
  let some value := own.or place.town
    | throw s!"{a.path}: doplňte koeficientObce u území {place.id} nebo přímo u nemovitosti"
  return value

private def reliefJson (letter : String) (claimed active : Bool) (term : List (String × Json)) : List (String × Json) :=
  [("pismeno", toJson letter), ("uplatnitVPriznani", toJson claimed), ("trva", toJson active)] ++ term

private def ground (year : Nat) (areas : List Area) (a : InputObj) : Except String Item := do
  let id ← label a "id"
  let (letter, g, object) ← groundKind a
  let place ← findArea a areas
  let whole ← positiveSquare a "vymera"
  let built ← if given a "zastaveno" then square a "zastaveno" else pure 0
  if 0 < built && (g == .buildingPlot || g == .farmPaving || g == .otherPaving) then
    throw s!"{a.path}.zastaveno: u tohoto druhu zadejte rovnou zdaňovanou výměru"
  if whole < built then throw s!"{a.path}.zastaveno převyšuje výměru pozemku"
  if g.priced && place.price.isNone then throw s!"{a.path}: doplňte cenaPudy u území {place.id}"
  let size := taxableArea whole built
  let town ← chosenTown a place (g == .buildingPlot)
  let own ← localValue a (if g.limitedLocal then farmLocalMaximum else localMaximum)
  let key : Key := { land := true, letter, object, area := place.id, town
                     terms := { share := ← share a, localFactor := localFactor g.limitedLocal place.localFactor own } }
  let unstated := own.isNone && (g.limitedLocal || place.localFactor.isNone)
  let item : Item := { id, key, kind := .ground g, size, built, unstated }
  if size = 0 then return { item with outside := some "Celý pozemek je zastavěný zdanitelnou stavbou." }
  if !given a "osvobozeni" then return item
  let r ← a.object "osvobozeni" reliefKeys
  for field in ["podlahovaPlocha", "celkovaPodlahovaPlocha"] do
    if given r field then throw s!"{r.path}.{field} patří ke stavbě nebo jednotce"
  let reason ← code r "pismeno" landLetters
  if !landAllows g reason then throw s!"{r.path}.pismeno: důvod {reason} se tohoto druhu pozemku netýká"
  let exempt ← if given r "vymera" then positiveSquare r "vymera" else pure size
  if size < exempt then throw s!"{r.path}.vymera převyšuje zdaňovanou výměru {fmtAmount size} m²"
  let (active, firstClaim, term) ← reliefTerm r year (landYears g reason) (landClaimed reason)
  let relief := some (reliefJson reason (landClaimed reason) active term)
  if active && exempt = size && !landClaimed reason then
    return { item with relief, outside := some "Celý pozemek je osvobozený a do přiznání nepatří." }
  return { item with relief, firstClaim, exempt := if active then exempt else 0 }

/-- Podil osvobozene podlahove plochy. Bez vymery jde o osvobozeni cele stavby nebo jednotky. -/
private def reliefRatio (r : InputObj) : Except String Rat := do
  if given r "vymera" then throw s!"{r.path}.vymera patří k pozemku"
  if !given r "podlahovaPlocha" && !given r "celkovaPodlahovaPlocha" then return 1
  let part ← positiveSquare r "podlahovaPlocha"
  let whole ← positiveSquare r "celkovaPodlahovaPlocha"
  if whole < part then throw s!"{r.path}.podlahovaPlocha převyšuje celkovou podlahovou plochu"
  return part / whole

private def withRelief (year : Nat) (a : InputObj) (item : Item) (u : Use) (unit : Bool) : Except String Item := do
  if !given a "osvobozeni" then return item
  let r ← a.object "osvobozeni" reliefKeys
  let reason ← code r "pismeno" buildingLetters
  if !buildingAllows u unit reason then throw s!"{r.path}.pismeno: důvod {reason} se tohoto druhu netýká"
  let ratio ← reliefRatio r
  if ratio < 1 && ["i", "j"].contains reason then throw s!"{r.path}: podle písmene {reason} je osvobozená celá stavba"
  if ratio < 1 && reason == "n" && item.key.terms.share < 1 then
    throw s!"{r.path}: částečné osvobození podle písmene n) u spoluvlastníka nepočítáme"
  let (active, firstClaim, term) ← reliefTerm r year (buildingYears reason) (buildingClaimed reason)
  let relief := some (reliefJson reason (buildingClaimed reason) active term)
  if !active then return { item with relief }
  if ratio = 1 && 0 < item.business then
    throw s!"{a.path}.podnikaniPlocha: u celé osvobozené nemovitosti plochu pro podnikání neuvádějte"
  if ratio = 1 && !buildingClaimed reason then
    return { item with relief, outside := some "Celá nemovitost je osvobozená a do přiznání nepatří." }
  return { item with relief, firstClaim, exempt := ratio, key := { item.key with alone := item.id } }

private def businessArea (a : InputObj) (allowed : Bool) : Except String Rat := do
  if !given a "podnikaniPlocha" then return 0
  if !allowed then throw s!"{a.path}.podnikaniPlocha patří jen k obytnému domu, bytu, garáži a ostatní jednotce"
  positiveSquare a "podnikaniPlocha"

private def building (year : Nat) (areas : List Area) (a : InputObj) : Except String Item := do
  let id ← label a "id"
  let (letter, u, object) ← buildingKind a
  let place ← findArea a areas
  let whole ← positiveSquare a "zastavenaPlocha"
  let protectedArea ← flag a "chraneneUzemi"
  if protectedArea && u != .cottage && u != .cottageOutbuilding then
    throw s!"{a.path}.chraneneUzemi patří jen k rekreační budově"
  let storeys ← if given a "dalsiPodlazi" then requiredAmount a "dalsiPodlazi" else pure 0
  let own ← localValue a
  let key : Key := { land := false, letter, object, area := place.id, town := ← chosenTown a place u.scaled
                     terms := { share := ← share a, localFactor := localFactor false place.localFactor own }
                     storeys := storeys.toNat, protectedArea }
  let item : Item := { id, key, kind := .building u, size := buildingArea u whole
                       business := ← businessArea a (u == .house), unstated := (own.or place.localFactor).isNone }
  if item.size = 0 then
    return { item with outside := some s!"Příslušenství domu do {fmtAmount outbuildingFree} m² dani nepodléhá." }
  withRelief year a item u false

private def unit (year : Nat) (areas : List Area) (a : InputObj) : Except String Item := do
  let id ← label a "id"
  let (letter, u, object) ← unitKind a
  let place ← findArea a areas
  let size ← positiveSquare a "podlahovaPlocha"
  let business ← businessArea a (u == .garage || u == .otherUnit)
  if size < business then throw s!"{a.path}.podnikaniPlocha převyšuje podlahovou plochu jednotky"
  let house ← if given a "budova" then requiredText a "budova" else pure ""
  let own ← localValue a
  let key : Key := { land := false, letter, object, area := place.id, town := ← chosenTown a place u.scaled
                     terms := { share := ← share a, localFactor := localFactor false place.localFactor own }
                     sharedLand := ← requiredFlag a "podilNaPozemku"
                     -- Do roku 2025 tiskopis vyzadoval pro kazdou budovu samostatny list.
                     alone := if year ≤ 2025 then "budova " ++ house else "" }
  withRelief year a { id, key, kind := .unit u, size, business, unstated := (own.or place.localFactor).isNone } u true

/-- Doplni k nemovitosti zmenu proti poslednimu priznani. -/
private def withChange (year : Nat) (a : InputObj) (item : Item) : Except String Item := do
  if !given a "zmena" then
    if given a "zapsano" then throw s!"{a.path}.zapsano patří jen k nemovitosti se zmena nabyti"
    return item
  match ← code a "zmena" changeKinds with
  | "uprava" =>
    if given a "zapsano" then throw s!"{a.path}.zapsano patří jen k nemovitosti se zmena nabyti"
    return { item with change := some .altered }
  | _ =>
    let some day ← optionalDate a "zapsano" | return { item with change := some .acquired }
    if day.year.toInt != year then
      throw s!"{a.path}.zapsano: očekávám den v roce {year}. Vklad zapsaný do konce minulého roku neuvádějte"
    return { item with change := some (.registered day) }

/-- Nemovitosti se shodnym klicem patri na jeden list v poradi, ve kterem se klice objevily. -/
def sheets (items : List Item) : List (Key × List Item) :=
  let listed := items.filter (·.outside.isNone)
  (listed.map (·.key)).eraseDups.map fun key => (key, listed.filter (·.key == key))

private def listTotal (f : Item → Rat) (items : List Item) : Rat := (items.map f).foldl (· + ·) 0

/-- Vypocet listu a jeho radky v tiskopisu 25 5450. -/
def sheet (areas : List Area) (key : Key) (items : List Item) : Sheet × List (String × Json) := Id.run do
  let size := listTotal (·.size) items
  let business := listTotal (·.business) items
  let exempt := listTotal (·.exempt) items
  let some first := items.head? | return (settle 0 0 0 0 key.terms, [])
  let common (s : Sheet) (start : Nat) (relief : Bool) : List (String × Json) :=
    let row (n : Nat) (v : Json) := (toString (start + n), v)
    (if relief then [row 0 (money s.relief)] else []) ++ [row 1 (toJson s.net), row 2 (money inflation), row 3 (toJson s.inflated)]
      ++ (if key.terms.share < 1 then [row 4 (exactNumber key.terms.share)] else [])
      ++ [row 5 (toJson s.shared), row 6 (money key.terms.localFactor), row 7 (toJson s.tax)]
  match first.kind with
  | .ground g =>
    let price := ((areas.find? (·.id == key.area)).bind (·.price)).getD 0
    let s := landSheet g price key.town size exempt key.terms
    let base := if g.valued then [("211", money (g.unit price)), ("212", toJson s.base), ("213", money g.rate)]
      else [("214", toJson s.base), ("215", money g.rate)] ++ (if g == .buildingPlot then [("216", money key.town)] else [])
    return (s, [("210", money size)] ++ base ++ [("217", toJson s.gross)]
      ++ (if 0 < exempt then [("218", money exempt)] else []) ++ common s 219 (0 < exempt))
  | .building u =>
    let s := buildingSheet u size key.storeys key.town key.protectedArea business exempt key.terms
    return (s, [("307", money size), ("311", toJson s.base), ("312", money u.rate)]
      ++ (if 0 < key.storeys then [("313", toJson key.storeys), ("314", money (key.storeys * storeyRate))] else [])
      ++ (if u.scaled then [("315", money key.town)] else if key.protectedArea then [("315", money protectedFactor)] else [])
      ++ [("316", money s.rate), ("317", toJson s.gross)]
      ++ (if 0 < business then [("318", money business), ("319", money s.surcharge)] else [])
      ++ (if 0 < exempt && exempt < 1 then [("320", money (roundCents exempt))] else []) ++ common s 321 (0 < exempt))
  | .unit u =>
    let s := unitSheet u size key.sharedLand key.town business exempt key.terms
    return (s, [("307", money size), ("309", money size), ("310", money (unitFactor key.sharedLand)), ("311", toJson s.base),
        ("312", money u.rate)]
      ++ (if u.scaled then [("315", money key.town)] else []) ++ [("316", money s.rate), ("317", toJson s.gross)]
      ++ (if 0 < business then [("318", money (roundCents (business * unitFactor key.sharedLand))), ("319", money s.surcharge)] else [])
      ++ (if 0 < exempt && exempt < 1 then [("320", money (roundCents exempt))] else []) ++ common s 321 (0 < exempt))

/-- Priznani nebo oznameni s lhutou a nemovitostmi, kterych se tyka. -/
structure Submission where
  filing : Filing
  day : Deadline
  ids : List String

/-- Dan u jednoho financniho uradu, radky 401 az 403, podani a platby. -/
structure Office where
  region : Option String
  land : Int
  buildings : Int
  /-- Kde se dan za podil zvysila na nejnizsi dan. -/
  raised : List String
  submissions : List Submission
  payments : List (Deadline × Int)
  /-- Proc platby chybi. -/
  unpaid : Option String

/-- Cela nemovitost osvobozena ve vymere nebo plose, ktera by se jinak zdanila. -/
def Item.whollyExempt (i : Item) : Bool :=
  match i.kind with
  | .ground _ => i.size ≤ i.exempt
  | _ => 1 ≤ i.exempt

private def Item.late (i : Item) : Option Deadline :=
  match i.change with
  | some (.registered d) => some (lateFilingDay d)
  | _ => none

private def Item.changed (i : Item) : Bool := !i.late.isSome && (i.change matches some .altered || (i.change.isNone && i.firstClaim))

private def Item.acquired (i : Item) : Bool := !i.late.isSome && i.outside.isNone && i.change matches some .acquired

private def sameDay (a b : Deadline) : Bool := toString a.last == toString b.last

/-- Bezne zmeny patri do priznani na zacatku roku, pozdeji zapsane vklady maji kazdy vlastni lhutu. -/
private def submissions (year : Nat) (items : List Item) (sold : List String) : List Submission :=
  let listed := items.filter (·.outside.isNone)
  let kept (ids : List String) := listed.any fun i => !ids.contains i.id
  let now := items.filter fun i => i.changed || i.acquired
  let ids := now.map (·.id)
  let start : Submission := { ids := ids ++ sold, day := filingDay year
                              filing := filing { acquired := now.any (·.acquired), altered := now.any (·.changed)
                                                 lost := !sold.isEmpty, kept := kept ids } }
  let late := listed.filterMap fun i => i.late.map fun d => (i.id, d)
  let days := late.foldl (init := []) fun seen (_, d) => if seen.any (sameDay d) then seen else seen ++ [d]
  (if start.filing == .nothing then [] else [start]) ++ days.map fun d =>
    let ids := (late.filter fun e => sameDay e.2 d).map (·.1)
    { ids, day := d, filing := filing { acquired := true, kept := kept ids, lost := !sold.isEmpty } }

/-- Pozdejsi lhuta pro priznani posune i splatnost. Kdyz se tyka jen casti nemovitosti, na ostatni dan nema vliv a jeden
rozpis plateb sestavit nelze. -/
private def paymentsFor (year : Nat) (farming : Bool) (tax : Int) (items : List Item) : List (Deadline × Int) × Option String :=
  let listed := items.filter (·.outside.isNone)
  if 0 < tax && tax < collectedFrom then ([], some s!"Daň nižší než {fmtAmount collectedFrom} Kč se nepředepíše a neplatí.") else
  let usual := payments year tax farming (filingDay year)
  let shifted (d : Deadline) := payments year tax farming d
  let same (a b : List (Deadline × Int)) := a.length = b.length && (a.zip b).all fun (x, y) => sameDay x.1 y.1
  match listed.filterMap fun i => i.late.bind fun d => if same (shifted d) usual then none else some (i.id, d) with
  | [] => (usual, none)
  | (id, d) :: rest =>
    if rest.length + 1 = listed.length && rest.all (fun e => sameDay e.2 d) then (shifted d, none)
    else
      let parts := ((id, d) :: rest).map fun e => s!"za {e.1} nejdříve {toString e.2.last}"
      ([], some s!"Platby se dělí: {String.intercalate ", " parts}, za ostatní nemovitosti v běžných termínech.")

private def office (year : Nat) (farming : Bool) (region : Option String) (items : List Item) (sold : List String) (part : List (Key × List Item × Sheet × List (String × Json))) : Office :=
  let tax (land : Bool) : Int × Bool :=
    let own := part.filter (·.1.land == land)
    let sheets := own.map (·.2.2.1.tax)
    let settled := officeTax sheets (own.any fun d => d.1.terms.share < 1 && d.2.1.any (!·.whollyExempt))
    (settled, settled != sheets.sum)
  let (land, landRaised) := tax true
  let (buildings, buildingsRaised) := tax false
  let (payments, unpaid) := paymentsFor year farming (land + buildings) items
  { region, land, buildings, raised := (if landRaised then ["pozemky"] else []) ++ (if buildingsRaised then ["stavby"] else [])
    submissions := submissions year items sold, payments, unpaid }

private def filingName : Filing → String
  | .first => "prvniPriznani"
  | .notice => "oznameni"
  | _ => "priznaniSeZmenami"

private def officeJson (o : Office) : List (String × Json) :=
  [("kraj", toJson o.region), ("nejnizsiDan", toJson o.raised),
    ("podani", toJson (o.submissions.map fun (s : Submission) => Json.mkObj [
      ("druh", toJson (filingName s.filing)), ("lhuta", toJson (toString s.day.last)), ("nemovitosti", toJson s.ids)])),
    ("platby", toJson (o.payments.map fun ((d, amount) : Deadline × Int) => Json.mkObj [
      ("splatnost", toJson (toString d.last)), ("castka", toJson amount)])),
    ("bezPlateb", toJson o.unpaid)]

private def amounts (offices : List Office) : List (String × Json) :=
  let land := (offices.map (·.land)).sum
  let buildings := (offices.map (·.buildings)).sum
  [("pozemky", toJson land), ("stavby", toJson buildings), ("celkem", toJson (land + buildings))]

/-- Zdanene nemovitosti uzemi, u kterych mistni koeficient nikdo nezadal. Koeficient uzemi se na pudu, travni porosty
a nevyuzitelne plochy nevztahuje, proto maji vlastni zaznam. -/
private def unstatedLocal (items : List Item) (place : Area) : List Json :=
  [false, true].filterMap fun limited =>
    let ids := (items.filter fun i => i.unstated && i.key.area == place.id && i.outside.isNone && !i.whollyExempt &&
      (match i.kind with | .ground g => g.limitedLocal | _ => false) == limited).map (·.id)
    ids.head?.map fun first => Json.mkObj ([("uzemi", toJson place.id), ("nemovitosti", toJson ids)] ++
      if limited then supposed s!"pozemky.{first}.mistniKoeficient"
        "Počítáme s místním koeficientem 1. Ověřte, že obec pro tento druh pozemků nevyhlásila jiný."
      else supposed s!"uzemi.{place.id}.mistniKoeficient" "Počítáme s místním koeficientem 1. Ověřte, že obec nevyhlásila jiný.")

def years : List Nat := [2025, 2026, 2027]

def keys := ["rok", "uzemi", "pozemky", "stavby", "jednotky", "prodane", "zemedelskaVyroba"]

def run (data : Json) : Except String Json := do
  let root ← inputObj "$" data keys
  let year := (← requiredAmount root "rok").toNat
  if !years.contains year then throw s!"nepodporované období {year} pro daň z nemovitých věcí"
  let areas ← (← root.entries "uzemi" areaKeys).mapM area
  uniqueIds "$.uzemi" (areas.map (·.id))
  if areas.any (·.region.isSome) then
    if let some missing := areas.find? (·.region.isNone) then throw s!"$.uzemi: u území {missing.id} doplňte kraj"
  let read (table : String) (keys : List String) (parse : InputObj → Except String Item) : Except String (List Item) := do
    (← root.entries table keys).mapM fun a => do withChange year a (← parse a)
  let items := (← read "pozemky" groundKeys (ground year areas)) ++ (← read "stavby" buildingKeys (building year areas))
    ++ (← read "jednotky" unitKeys (unit year areas))
  let sold ← (← root.entries "prodane" soldKeys).mapM fun a => return (← label a "id", (← findArea a areas).id)
  if items.isEmpty && sold.isEmpty then throw "$: zadejte alespoň jeden pozemek, stavbu nebo jednotku"
  uniqueIds "$" (items.map (·.id) ++ sold.map (·.1))
  let farming ← flag root "zemedelskaVyroba"
  let done := (sheets items).map fun (key, group) => (key, group, sheet areas key group)
  let region (id : String) := (areas.find? (·.id == id)).bind (·.region)
  let regions := (areas.map (·.region)).eraseDups.filter fun r =>
    items.any (fun i => region i.key.area == r) || sold.any fun s => region s.2 == r
  let taxed := regions.map fun r => office year farming r (items.filter fun i => region i.key.area == r)
    ((sold.filter fun s => region s.2 == r).map (·.1)) (done.filter fun d => region d.1.area == r)
  return Json.mkObj ([("rok", toJson year),
    ("listy", toJson (done.map fun ((key, group, s, rows) : Key × List Item × Sheet × List (String × Json)) => Json.mkObj ([
      ("pismeno", toJson key.letter), ("predmet", toJson key.object), ("uzemi", toJson key.area),
      ("nemovitosti", toJson (group.map fun (i : Item) => i.id)), ("radky", Json.mkObj rows), ("dan", toJson s.tax)]))),
    ("osvobozeni", toJson (items.filterMap fun (i : Item) => i.relief.map fun r => Json.mkObj (("id", toJson i.id) :: r))),
    ("mimoListy", toJson (items.filterMap fun (i : Item) => i.outside.map fun why => Json.mkObj [("id", toJson i.id), ("duvod", toJson why)])),
    ("predpoklady", toJson (areas.flatMap (unstatedLocal items))),
    ("kraje", toJson (taxed.map fun (o : Office) => Json.mkObj (officeJson o ++ amounts [o])))] ++ amounts taxed)

def command (data : Json) : Except String String := return (← run data).compress

end CzTax.Property
