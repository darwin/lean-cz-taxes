import CzLaw.Quote

/-!
# CzLaw.Dph.MistoPlneni — kde ma plneni misto

Sluzba pro podnikatele ma misto plneni v sidle prijemce, sluzba pro spotrebitele v sidle poskytovatele.
Vyjimky § 10 az 10d rozhoduji podle toho, kde lezi nemovitost, kona se akce nebo se prevezme vozidlo. Dalsi vyjimky
§ 10e az 10i plati jen pro spotrebitele. Zbozi prodane na dalku ma misto tam, kde preprava skonci (§ 8).
-/

namespace CzLaw.Dph.MistoPlneni

/-- Tuzemsko, jiny clensky stat nebo treti zeme. -/
inductive Territory where
  | domestic | member | third
  deriving DecidableEq, Repr

/-- Pravidlo, podle ktereho se misto plneni urci. Prvni je obecne podle § 9, pak vyjimky pro nemovitost, prepravu osob,
vstup na akci, stravovani a kratkodoby najem dopravniho prostredku. Dalsi radek plati jen pro spotrebitele: zprostredkovani,
preprava zbozi, prace na movite veci, poradenstvi a podobne sluzby do treti zeme a digitalni sluzby. Posledni je prodej
zbozi na dalku. -/
inductive Rule where
  | recipient | property | passengers | admission | catering | rental
  | intermediary | cargo | handling | intangible | digital
  | distance
  deriving DecidableEq, Repr

/-- § 10e az 10i: vyjimky jen pro sluzbu osobe nepovinne k dani. -/
def Rule.consumerOnly (r : Rule) : Bool :=
  r == .intermediary || r == .cargo || r == .handling || r == .intangible || r == .digital

/-- Odberatel. U podnikatele z jineho clenskeho statu zalezi na tom, zda je tam registrovan k dani. -/
inductive Customer where
  | domestic | registered | unregistered | third | consumer
  deriving DecidableEq, Repr

/-- § 9 odst. 1 a 2: sidlo podnikatele, ktery sluzbu prijal, nebo sidlo poskytovatele u spotrebitele.
-- MODEL: [vat.place] poskytovatel ma sidlo v tuzemsku. Provozovny a vyjimky § 9a a § 10ba nepocitame. -/
def general : Customer → Territory
  | .domestic | .consumer => .domestic
  | .registered | .unregistered => .member
  | .third => .third

/-- § 8 odst. 1, § 9 a § 10 az 10i: u vyjimek rozhoduje dolozene misto, ne sidlo odberatele. Poradenstvi a podobne sluzby
spotrebiteli maji misto u prijemce, jen kdyz je to ve treti zemi. Limit pro prodej na dalku a digitalni sluzby
pocita `JednoSpravniMisto`. -/
def place (rule : Rule) (customer : Customer) (site : Territory) : Territory :=
  if rule == .recipient || (rule.consumerOnly && customer != .consumer) || (rule == .intangible && site != .third) then
    general customer
  else site

/-- § 4a odst. 1: do obratu patri jen plneni s mistem v tuzemsku. -/
def inTurnover (t : Territory) : Bool := t == .domestic

/-- Oprava budovy v tuzemsku je tuzemskym plnenim i pro zahranicni firmu. Konzultace pro tutez firmu neni. -/
theorem property_examples :
    [Rule.recipient, .property].map (fun r => place r .registered .domestic) = [.member, .domestic] ∧
      place .property .domestic .member = .member := by decide

/-- Poradce s klientem ve Svycarsku a v Nemecku. Spotrebiteli mimo Evropskou unii ceskou dan neuctuje, nemeckemu ano.
Firme se misto ridi jejim sidlem. -/
theorem consumer_examples :
    [Territory.third, .member].map (place .intangible .consumer ·) = [.third, .domestic] ∧
      place .intangible .registered .third = .member ∧ place .digital .consumer .member = .member := by decide

/-- Jen pro spotrebitele plati vyjimky pro zprostredkovani, prepravu zbozi, praci na movite veci, poradenstvi a digitalni
sluzby. Obecne pravidlo, vyjimky § 10 az 10d ani prodej zbozi na dalku mezi ne nepatri. -/
theorem consumer_only_examples :
    [Rule.recipient, .property, .passengers, .admission, .catering, .rental, .distance].map Rule.consumerOnly =
        [false, false, false, false, false, false, false] ∧
      [Rule.intermediary, .cargo, .handling, .intangible, .digital].map Rule.consumerOnly = [true, true, true, true, true] ∧
      [Territory.domestic, .member, .third].map inTurnover = [true, false, false] := by decide

attribute [law_rule] general Rule.consumerOnly place inTurnover

end CzLaw.Dph.MistoPlneni
