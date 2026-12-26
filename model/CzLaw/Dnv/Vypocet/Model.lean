import CzLaw.Basic
import CzLaw.Quote

/-!
# CzLaw.Dnv.Vypocet — dan z nemovitych veci za jeden vypoctovy list

Zakon c. 338/1992 Sb. pocita dan zvlast za kazdy vypoctovy list (§ 11b az § 11e). Na list patri nemovitosti
se srovnatelnymi vlastnostmi. Kazdy krok listu se zaokrouhluje na cele koruny nahoru, takze vysledek zavisi i na tom,
co je na listu spolecne.
-/

namespace CzLaw.Dnv.Vypocet

/-! ### Dan z pozemku (§ 5, § 5a a § 6) -/

/-- § 5a odst. 1: skupiny pozemku. -/
inductive Ground where
  /-- Orna puda, chmelnice, vinice, zahrada a ovocny sad. -/
  | farmland
  /-- Trvaly travni porost. -/
  | grassland
  /-- Lesni pozemek v rozsahu, ve kterem je na nem hospodarsky les. -/
  | forest
  | farmPaving
  | otherPaving
  | buildingPlot
  /-- Neplodna puda, zamokrena plocha, mez, stran a zelen. -/
  | unusable
  /-- Ostatni plocha se zpusobem vyuziti jina plocha. -/
  | miscellaneous
  /-- Ostatni plocha s jinym vyuzitim. -/
  | otherArea
  /-- Zastavena plocha a nadvori. -/
  | courtyard
  deriving DecidableEq, Repr

/-- § 6 odst. 1: sazby v procentech z ceny pozemku. -/
def farmlandRate : Rat := 1.35
def grasslandRate : Rat := 0.45
def forestRate : Rat := 0.45
/-- § 5 odst. 2: cena lesniho pozemku za 1 m2. -/
def forestPrice : Rat := 3.8
def farmPavingRate : Rat := 1.8
def otherPavingRate : Rat := 9
def buildingPlotRate : Rat := 3.5
def unusableRate : Rat := 0.08
def miscellaneousRate : Rat := 0.35
def otherAreaRate : Rat := 0.35
def courtyardRate : Rat := 0.35

/-- § 6 odst. 1 a 2: sazba skupiny. U pudy a lesa v procentech z ceny pozemku, jinde v korunach za 1 m2. -/
def Ground.rate : Ground → Rat
  | .farmland => farmlandRate
  | .grassland => grasslandRate
  | .forest => forestRate
  | .farmPaving => farmPavingRate
  | .otherPaving => otherPavingRate
  | .buildingPlot => buildingPlotRate
  | .unusable => unusableRate
  | .miscellaneous => miscellaneousRate
  | .otherArea => otherAreaRate
  | .courtyard => courtyardRate

/-- § 5 odst. 1: zemedelsky pozemek se ocenuje prumernou cenou pudy v katastralnim uzemi. -/
def Ground.priced (g : Ground) : Bool := g == .farmland || g == .grassland

/-- § 5 odst. 1 a 2: zakladem dane je cena pozemku, ne jeho vymera. -/
def Ground.valued (g : Ground) : Bool := g.priced || g == .forest

/-- § 5 odst. 1 az 3: zaklad dane za 1 m2. U pudy a lesa je to cena, jinde sama vymera.
-- MODEL: [property.landPrice] prumernou cenu pudy v katastralnim uzemi podle vyhlasky c. 298/2014 Sb. zadava uzivatel. -/
def Ground.unit (g : Ground) (price : Rat) : Rat :=
  if g.priced then price else if g == .forest then forestPrice else 1

/-! ### Koeficienty (§ 6 odst. 3 a 4, § 11 odst. 4 az 6, § 11f a § 12) -/

/-- § 6 odst. 3 a § 11 odst. 4: velikostni skupina obce. -/
inductive Town where
  | upTo1000 | upTo6000 | upTo10000 | upTo25000 | upTo50000
  /-- Nad 50 000 obyvatel, statutarni mesto a ctyri lazenska mesta. -/
  | over50000
  | prague
  deriving DecidableEq, Repr

def smallestTown : Rat := 1
def townTo6000 : Rat := 1.4
def townTo10000 : Rat := 1.6
def townTo25000 : Rat := 2
def townTo50000 : Rat := 2.5
def largeTown : Rat := 3.5
def pragueFactor : Rat := 4.5
/-- § 6 odst. 4 a § 11 odst. 5: nejvyssi koeficient, na ktery muze Praha zvysit 4,5. -/
def raisedPrague : Rat := 5

/-- § 6 odst. 3 a § 11 odst. 4: koeficient podle velikosti obce. -/
def Town.factor : Town → Rat
  | .upTo1000 => smallestTown
  | .upTo6000 => townTo6000
  | .upTo10000 => townTo10000
  | .upTo25000 => townTo25000
  | .upTo50000 => townTo50000
  | .over50000 => largeTown
  | .prague => pragueFactor

/-- § 6 odst. 4 a § 11 odst. 5: obec smi koeficient zvysit o jednu kategorii. -/
def Town.raised : Town → Rat
  | .upTo1000 => townTo6000
  | .upTo6000 => townTo10000
  | .upTo10000 => townTo25000
  | .upTo25000 => townTo50000
  | .upTo50000 => largeTown
  | .over50000 => pragueFactor
  | .prague => raisedPrague

/-- Vsechny pripustne koeficienty obce.
-- MODEL: [property.town] konkretni koeficient obce zadava uzivatel podle vyhledavace Financni spravy. -/
def townFactors : List Rat :=
  let towns : List Town := [.upTo1000, .upTo6000, .upTo10000, .upTo25000, .upTo50000, .over50000, .prague]
  towns.map Town.factor ++ [Town.prague.raised]

/-- § 12 odst. 1 a 2: meze mistniho koeficientu. -/
def localMinimum : Rat := 0.5
def localMaximum : Rat := 5
def farmLocalMaximum : Rat := 1.5

/-- § 12 odst. 2: skupiny pozemku s mistnim koeficientem nejvyse 1,5. -/
def Ground.limitedLocal (g : Ground) : Bool := g == .farmland || g == .grassland || g == .unusable

/-- § 12 odst. 3: mistni koeficient, ktery obec nestanovila. -/
def localDefault : Rat := 1

/-- § 12 odst. 3 a § 12ab odst. 6: koeficient cele obce, katastralniho uzemi nebo mestske casti se nevztahuje na pudu,
travni porosty a nevyuzitelne plochy. Pro ne plati jen koeficient jejich skupiny.
-- MODEL: [property.local] prednost mezi koeficienty podle § 12 odst. 4 az 8 model neresi. Koeficient skupiny nebo
-- jednotlive nemovitosti zadava uzivatel primo u nemovitosti a ten ma prednost pred koeficientem uzemi. -/
def localFactor (limited : Bool) (area own : Option Rat) : Rat :=
  own.getD (if limited then localDefault else area.getD localDefault)

/-- § 11f: inflacni koeficient. Pro rok 2024 ho zakon stanovil na 1,0 a pozdejsi zvyseni by vyhlasilo sdeleni
Ministerstva financi.
-- MODEL: [property.inflation] do roku 2027 zadne zvyseni vyhlaseno nebylo a z rustu cen podle CSU ani nevychazi
-- (`inflation_unchanged`), pouzivame proto dal 1,0. -/
def inflation : Rat := 1

/-- § 11f odst. 2: za jedno obdobi se koeficient zvysi nejvyse o tento dil. -/
def inflationPart : Rat := 5

/-- § 11f odst. 1 az 3: koeficient z predchoziho koeficientu a z indexu spotrebitelskych cen za kveten predchoziho roku, kde
kveten 2023 ma hodnotu 100. Vysledek se zaokrouhli na jedno desetinne misto dolu. -/
def nextInflation (previous index : Rat) : Rat :=
  (10 * min (max previous (index / 100)) (previous + previous / inflationPart)).floor / 10

/-! ### Dan ze staveb a jednotek (§ 10 az § 11a) -/

/-- § 10a a § 11 odst. 1: skupiny staveb a jednotek. -/
inductive Use where
  /-- Budova obytneho domu. -/
  | house
  /-- Jina budova, ktera tvori prislusenstvi obytneho domu. -/
  | outbuilding
  /-- Budova pro rodinnou rekreaci. -/
  | cottage
  /-- Jina budova s doplnkovou funkci k rekreacni budove. -/
  | cottageOutbuilding
  | garage
  /-- Podnikani v zemedelske prvovyrobe, lesnim nebo vodnim hospodarstvi. -/
  | farming
  /-- Podnikani v prumyslu, stavebnictvi, doprave, energetice nebo ostatni zemedelske vyrobe. -/
  | industry
  | business
  /-- Ostatni zdanitelna stavba. -/
  | otherBuilding
  /-- Ostatni zdanitelna jednotka, treba byt. -/
  | otherUnit
  deriving DecidableEq, Repr

def houseRate : Rat := 3.5
def outbuildingRate : Rat := 3.5
def cottageRate : Rat := 11
def cottageOutbuildingRate : Rat := 3.5
def garageRate : Rat := 14.5
def farmingRate : Rat := 3.5
def industryRate : Rat := 18
def businessRate : Rat := 18
def otherBuildingRate : Rat := 11
def otherUnitRate : Rat := 3.5

/-- § 11 odst. 1: zakladni sazba za 1 m2. -/
def Use.rate : Use → Rat
  | .house => houseRate
  | .outbuilding => outbuildingRate
  | .cottage => cottageRate
  | .cottageOutbuilding => cottageOutbuildingRate
  | .garage => garageRate
  | .farming => farmingRate
  | .industry => industryRate
  | .business => businessRate
  | .otherBuilding => otherBuildingRate
  | .otherUnit => otherUnitRate

/-- § 11 odst. 4: sazba domu, jeho prislusenstvi a ostatni jednotky se nasobi koeficientem obce. -/
def Use.scaled (u : Use) : Bool := u == .house || u == .outbuilding || u == .otherUnit

/-- § 11 odst. 1 pism. b): vymera prislusenstvi domu, ze ktere se dan neplati. -/
def outbuildingFree : Rat := 16

/-- § 11 odst. 2: zvyseni sazby za kazde dalsi nadzemni podlazi.
-- MODEL: [property.storeys] pocet podlazi, ktera presahuji dve tretiny (u podnikani tretinu) zastavene plochy, zadava
-- uzivatel. -/
def storeyRate : Rat := 1.4

/-- § 11 odst. 6: koeficient rekreacnich budov v narodnim parku a prvni zone chranene krajinne oblasti. -/
def protectedFactor : Rat := 2

/-- § 11 odst. 1, 2, 4 a 6: vysledna sazba za 1 m2. -/
def finalRate (u : Use) (storeys : Nat) (town : Rat) (protectedArea : Bool) : Rat :=
  (u.rate + storeys * storeyRate) *
    (if u.scaled then town else if protectedArea && (u == .cottage || u == .cottageOutbuilding) then protectedFactor else 1)

/-- § 10 odst. 3: koeficient podlahove plochy jednotky v bytovem dome s podilem na pozemku a v ostatnich pripadech. -/
def sharedLandFactor : Rat := 1.22
def plainUnitFactor : Rat := 1.2

def unitFactor (sharedLand : Bool) : Rat := if sharedLand then sharedLandFactor else plainUnitFactor

/-- § 11a odst. 1: zvyseni dane za 1 m2 prostoru uzivaneho k podnikani v obytnem dome. -/
def houseBusinessRate : Rat := 3.5

/-! ### Vypoctovy list (§ 11b az § 11d) -/

/-- § 146 odst. 3 danoveho radu: vypocet pomoci koeficientu a ukazatelu na dve desetinna mista.
-- MODEL: [property.rounding] radky 219 a 321 priznani a pomer na radku 320 zaokrouhlujeme podle pokynu aritmeticky.
-- Zvyseni dane za podnikani na radku 319 zaokrouhluji listy na cele koruny nahoru jako EPO, zakon ho neupravuje. -/
def roundCents (x : Rat) : Rat := (x * 100 + 1 / 2).floor / 100

/-- Udaje spolecne pro cely list. -/
structure Terms where
  /-- Vyse spoluvlastnickeho podilu, ktery poplatnik priznava. -/
  share : Rat := 1
  localFactor : Rat := localDefault
  deriving DecidableEq, Repr

/-- Kroky listu od dane pred osvobozenim po dan po mistnim koeficientu. -/
structure Sheet where
  /-- Zaklad dane na cele koruny nebo m2 (radek 212, 214 nebo 311). -/
  base : Int
  /-- Sazba vcetne koeficientu obce (radky 213, 215 a 216 nebo 316). -/
  rate : Rat
  /-- Dan ze zakladu a sazby (radek 217 nebo 317). -/
  gross : Int
  /-- Zvyseni za podnikani (radek 319). -/
  surcharge : Rat
  /-- Narok na osvobozeni (radek 219 nebo 321). -/
  relief : Rat
  /-- Dan po zvyseni a osvobozeni (radek 220 nebo 322). -/
  net : Int
  /-- Dan po inflacnim koeficientu (radek 222 nebo 324). -/
  inflated : Int
  /-- Dan podle podilu (radek 224 nebo 326). -/
  shared : Int
  /-- Dan po mistnim koeficientu (radek 226 nebo 328). -/
  tax : Int
  deriving DecidableEq, Repr

/-- § 11c odst. 1 pism. a) a § 11d odst. 1: soucin zaokrouhleneho zakladu a sazby na cele koruny nahoru. -/
def gross (base : Int) (rate : Rat) : Int := (base * rate).ceil

/-- § 11c a § 11d: zvyseni, osvobozeni, inflacni koeficient, podil a mistni koeficient v poradi, ve kterem je zakon
uvadi. Po kazdem kroku se zaokrouhluje na cele koruny nahoru. -/
def settle (base : Int) (rate surcharge relief : Rat) (t : Terms) : Sheet :=
  let start := gross base rate
  let net := (max 0 (start + surcharge - relief)).ceil
  let inflated := (net * inflation).ceil
  let shared := (inflated * t.share).ceil
  ⟨base, rate, start, surcharge, relief, net, inflated, shared, (shared * t.localFactor).ceil⟩

/-- § 5 a § 11c odst. 1: uhrn zakladu za pozemky na listu na cele koruny nebo m2 nahoru. -/
def landBase (g : Ground) (price area : Rat) : Int := (area * g.unit price).ceil

/-- § 6: sazba na jednotku zakladu, u stavebniho pozemku vcetne koeficientu obce. -/
def landRate (g : Ground) (town : Rat) : Rat :=
  if g.valued then g.rate / 100 else if g == .buildingPlot then g.rate * town else g.rate

/-- § 4 a § 11c odst. 1 pism. a) bod 2: osvobozeni odpovidajici osvobozene vymere, u cele vymery cela dan.
-- MODEL: [property.landRelief] zaokrouhleni zakladu osvobozene casti zakon neupravuje. Cenu pudy a lesa zaokrouhlujeme
-- na cele koruny nahoru, vymeru ostatnich pozemku ne. Stejne pocita priznani v EPO. -/
def landRelief (g : Ground) (price town area exempt : Rat) : Rat :=
  if area ≤ exempt then gross (landBase g price area) (landRate g town)
  else roundCents ((if g.valued then (landBase g price exempt : Rat) else exempt) * landRate g town)

/-- § 11c: list k dani z pozemku. Vymera uz neobsahuje cast zastavenou zdanitelnou stavbou. -/
def landSheet (g : Ground) (price town area exempt : Rat) (t : Terms) : Sheet :=
  settle (landBase g price area) (landRate g town) 0 (landRelief g price town area exempt) t

/-- § 2 odst. 2 pism. a): zdanitelna stavba na pozemku zmensi zdanovanou vymeru. -/
def taxableArea (area built : Rat) : Rat := max 0 (area - built)

/-- § 11 odst. 1 pism. b): u prislusenstvi domu se zdanuje jen vymera nad 16 m2, a to u kazde budovy zvlast. -/
def buildingArea (u : Use) (area : Rat) : Rat := if u == .outbuilding then max 0 (area - outbuildingFree) else area

/-- § 9 odst. 3: osvobozeni v pomeru osvobozene podlahove plochy k cele podlahove plose. -/
def buildingRelief (gross : Int) (ratio : Rat) : Rat :=
  if 1 ≤ ratio then gross else roundCents (gross * roundCents ratio)

/-- § 11d a § 11a odst. 1: list ke staveb. Zvyseni za podnikani plati jen u obytneho domu. -/
def buildingSheet (u : Use) (area : Rat) (storeys : Nat) (town : Rat) (protectedArea : Bool) (business ratio : Rat)
    (t : Terms) : Sheet :=
  let rate := finalRate u storeys town protectedArea
  let base := area.ceil
  settle base rate (if u == .house then (business * houseBusinessRate).ceil else 0) (buildingRelief (gross base rate) ratio) t

/-- § 11a odst. 2: kladny rozdil sazby pro podnikani a sazby jednotky. -/
def unitBusinessRate (u : Use) (town : Rat) : Rat := max 0 (businessRate - finalRate u 0 town false)

/-- § 10 odst. 3, § 11a odst. 2 a § 11d: list k jednotkam.
-- MODEL: [property.unitBusiness] zvyseni za cast k podnikani pocitame podle pokynu k radku 318 jen u bytu, garaze
-- a ostatni jednotky. Zakon jednotku pro zemedelskou prvovyrobu vyslovne nevylucuje. -/
def unitSheet (u : Use) (area : Rat) (sharedLand : Bool) (town business ratio : Rat) (t : Terms) : Sheet :=
  let rate := finalRate u 0 town false
  let base := (area * unitFactor sharedLand).ceil
  let extra := if u == .garage || u == .otherUnit then
    (roundCents (business * unitFactor sharedLand) * unitBusinessRate u town).ceil else 0
  settle base rate extra (buildingRelief (gross base rate) ratio) t

/-! ### Dan u jednoho spravce dane (§ 11e a § 15 odst. 4) -/

/-- § 15 odst. 4: nejnizsi dan z pozemku a zvlast nejnizsi dan ze staveb a jednotek pri priznani za podil. -/
def shareMinimum : Int := 90

/-- § 11e odst. 2 a 3 a § 15 odst. 4: uhrn listu k pozemkum, nebo ke stavbam a jednotkam. Kdo priznava podil, ktery neni
zcela osvobozeny, zaplati aspon nejnizsi dan. -/
def officeTax (sheets : List Int) (taxedShare : Bool) : Int :=
  if taxedShare then max shareMinimum sheets.sum else sheets.sum

attribute [law_rule] farmlandRate grasslandRate forestRate forestPrice farmPavingRate otherPavingRate buildingPlotRate
  unusableRate miscellaneousRate otherAreaRate courtyardRate Ground.rate Ground.priced Ground.valued Ground.unit smallestTown townTo6000 townTo10000
  townTo25000 townTo50000 largeTown pragueFactor raisedPrague Town.factor Town.raised localMinimum localMaximum
  farmLocalMaximum Ground.limitedLocal localDefault localFactor inflation inflationPart nextInflation houseRate outbuildingRate cottageRate
  cottageOutbuildingRate garageRate farmingRate industryRate businessRate otherBuildingRate otherUnitRate Use.rate Use.scaled
  outbuildingFree storeyRate protectedFactor finalRate sharedLandFactor plainUnitFactor unitFactor houseBusinessRate roundCents
  gross settle landBase landRate landRelief landSheet taxableArea buildingArea buildingRelief buildingSheet unitBusinessRate
  unitSheet shareMinimum officeTax

end CzLaw.Dnv.Vypocet
