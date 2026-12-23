import CzLaw.Quote

/-!
# CzLaw.Dph.MistoPlneni — kde ma sluzba misto plneni

Sluzba pro podnikatele ma misto plneni v sidle prijemce, sluzba pro spotrebitele v sidle poskytovatele.
Vyjimky § 10 az 10d rozhoduji podle toho, kde lezi nemovitost, kona se akce nebo se prevezme vozidlo.
-/

namespace CzLaw.Dph.MistoPlneni

/-- Tuzemsko, jiny clensky stat nebo treti zeme. -/
inductive Territory where
  | domestic | member | third
  deriving DecidableEq, Repr

/-- Pravidlo, podle ktereho se misto plneni urci. Prvni je obecne podle § 9, ostatni jsou vyjimky
pro nemovitost, prepravu osob, vstup na akci, stravovani a kratkodoby najem dopravniho prostredku. -/
inductive Rule where
  | recipient | property | passengers | admission | catering | rental
  deriving DecidableEq, Repr

/-- Odberatel. U podnikatele z jineho clenskeho statu zalezi na tom, zda je tam registrovan k dani. -/
inductive Customer where
  | domestic | registered | unregistered | third | consumer
  deriving DecidableEq, Repr

/-- § 9 odst. 1 a 2: sidlo podnikatele, ktery sluzbu prijal, nebo sidlo poskytovatele u spotrebitele.
-- MODEL: [vat.place] poskytovatel ma sidlo v tuzemsku. Provozovny a dalsi vyjimky § 9a, § 10ba a § 10e az 10i,
-- hlavne digitalni sluzby spotrebitelum, nepocitame. -/
def general : Customer → Territory
  | .domestic | .consumer => .domestic
  | .registered | .unregistered => .member
  | .third => .third

/-- § 9 a § 10 az 10d: u vyjimek rozhoduje dolozene misto, ne sidlo odberatele. -/
def place (rule : Rule) (customer : Customer) (site : Territory) : Territory :=
  if rule == .recipient then general customer else site

/-- § 4a odst. 1: do obratu patri jen plneni s mistem v tuzemsku. -/
def inTurnover (t : Territory) : Bool := t == .domestic

/-- Oprava budovy v tuzemsku je tuzemskym plnenim i pro zahranicni firmu. Konzultace pro tutez firmu neni. -/
theorem property_examples :
    [Rule.recipient, .property].map (fun r => place r .registered .domestic) = [.member, .domestic] ∧
      place .property .domestic .member = .member := by decide

attribute [law_rule] general place inTurnover

end CzLaw.Dph.MistoPlneni
