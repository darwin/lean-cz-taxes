import CzLaw.Basic
import CzLaw.DanovyRad.Deadlines.Model

/-!
# CzLaw.UrazovePojisteni.Zamestnavatel — zakonne pojisteni odpovednosti zamestnavatele

§ 365 zakoniku prace ponechava v platnosti pojisteni podle vyhlasky c. 125/1993 Sb. Pojistne plati jen firma,
ctvrtletne z uhrnu vymerovacich zakladu vsech zamestnancu za uplynule ctvrtleti. Sazbu urcuje prevazujici cinnost.
-/

namespace CzLaw.UrazovePojisteni.Zamestnavatel

open DanovyRad.Deadlines (Deadline monthDay ymd)

/-! ### Priloha c. 2: sazby v promile z vymerovaciho zakladu -/

def miningRate : Rat := 50.4
/-- Jinde nezarazene cinnosti s vybusninami, jedy, zarenim, infekcnim materialem nebo ve velkych vyskach a hloubkach. -/
def hazardousRate : Rat := 10.5
def constructionRate : Rat := 9.8
def industrialRate : Rat := 8.4
def farmingRate : Rat := 7
def otherRate : Rat := 5.6
def serviceRate : Rat := 4.2
def officeRate : Rat := 2.8

/-- Kod odvetvove klasifikace ekonomickych cinnosti (OKEC). Oddil ma dve cislice, kazda dalsi cinnost zpresnuje. -/
structure Activity where
  digits : Nat
  code : Nat
  deriving DecidableEq, Repr

/-- Cinnost `a` patri do skupiny `b`. -/
def Activity.within (a b : Activity) : Bool := b.digits ≤ a.digits && a.code / 10 ^ (a.digits - b.digits) == b.code

private def division (code : Nat) : Activity := ⟨2, code⟩
private def group (code : Nat) : Activity := ⟨3, code⟩
private def class' (code : Nat) : Activity := ⟨4, code⟩
private def subclass (code : Nat) : Activity := ⟨5, code⟩

/-- Priloha c. 2: skupiny cinnosti jmenovane u jednotlivych sazeb.
-- MODEL: [accident.code] protektorovani pneumatik uvadi priloha pod kodem 24.12, ktery v klasifikaci patri barvivum.
-- Ridime se nazvem cinnosti a pouzivame kod 25.12. -/
def annex : List (Rat × List Activity) :=
  [(miningRate, [group 101, division 12, division 13]),
   (constructionRate, [group 151, group 152, group 154, group 201, class' 2411, class' 2611, group 267, group 275, group 371,
     division 45, class' 7525]),
   (industrialRate, [division 2, group 102, division 11, group 141, group 155, class' 1583, group 159, class' 1714, subclass 17254,
     class' 1753, group 202, group 203, group 204, group 211, group 243, class' 2464, group 247, class' 2511, class' 2512,
     class' 2613, class' 2626, group 263, group 265, group 266, class' 2681, group 271, group 272, group 273, group 274,
     division 28, division 29, group 313, group 351, group 361, group 372, group 602, group 852, division 90]),
   (farmingRate, [division 1]),
   (serviceRate, [division 16, class' 1723, class' 1724, subclass 17253, subclass 17255, group 174, subclass 17521, subclass 17541,
     subclass 17542, group 176, group 177, division 18, division 19, class' 2621, class' 2622, class' 3002, division 32,
     division 33, group 353, group 362, division 41, division 55, group 603, class' 6111, division 62, group 633, group 642,
     division 70, group 731, group 741, group 742, division 75, division 80, group 851, group 853, division 91, group 922]),
   (officeRate, [group 221, division 65, division 66, division 67, division 72, group 732, group 744, class' 7481, group 921,
     group 925, class' 9302]),
   -- Botanicke a zoologicke zahrady vyjima priloha ze skupiny 92.5.
   (otherRate, [class' 9253])]

private def listed : List (Activity × Rat) := annex.flatMap fun (rate, codes) => codes.map (·, rate)

/-- § 12 odst. 2 a priloha c. 2: sazba podle nejpodrobnejsi skupiny, do ktere cinnost patri. Bez vysledku zustane kod,
uvnitr ktereho se sazby lisi. Jinde nezarazena cinnost ma sazbu ostatnich ekonomickych cinnosti.
-- MODEL: [accident.hazardous] zda se v jinde nezarazene cinnosti pracuje zejmena s vybusninami nebo jinym uvedenym rizikem,
-- z kodu neplyne. Sazbu 10,5 promile proto zadava uzivatel primo. -/
def rateOf (a : Activity) : Option Rat :=
  let closest := (listed.filter (a.within ·.1)).foldl (fun best x =>
    if best.all (fun (b : Activity × Rat) => b.1.digits < x.1.digits) then some x else best) none
  match closest with
  | some (_, rate) => some rate
  | none => if listed.any (·.1.within a) then none else some otherRate

/-- Priloha c. 2: nejnizsi pojistne za kalendarni ctvrtleti. -/
def minimumPremium : Int := 100

/-- § 12 odst. 2: pojistne za jedno ctvrtleti ze zakladu vsech zamestnancu, alespon minimum.
-- MODEL: [accident.cap] rocni strop socialniho pojistneho (§ 15a zakona c. 589/1992 Sb.) zaklad nesnizuje. Vyhlaska
-- prebira jen postup, kterym se zaklad urcuje. Stejne to uvadeji obe pojistovny (doc/otazky.md, otazka 45).
-- MODEL: [accident.rounding] vyhlaska zaokrouhleni neupravuje. Zaokrouhlujeme na cele koruny nahoru, jak je v praxi obvykle. -/
def premium (rate : Rat) (base : Int) : Int := max minimumPremium (base * rate / 1000).ceil

/-- § 12 odst. 3: pojistne za ctvrtleti je splatne do konce jeho prvniho mesice.
-- MODEL: [accident.due] posun z vikendu a svatku vyhlaska neuvadi. Uvadime pevny den podle vyhlasky, pojistovna za kazdy
-- zapocaty mesic prodleni pricita 10 % (odst. 9). -/
def dueDay (year quarter : Nat) : Deadline :=
  let day := monthDay year (3 * quarter - 2) 31
  ⟨day, day⟩

structure Payment where
  quarter : Nat
  /-- Zaklad, ze ktereho se pojistne pocita. -/
  base : Int
  amount : Int
  due : Deadline

/-- § 12 odst. 1 az 4 a 6: pojistne za ctvrtleti, ve kterem firma nekoho zamestnavala. `none` znamena ctvrtleti bez
zamestnance, nula zamestnance bez vymerovaciho zakladu. Kdo v predchozim ctvrtleti nikoho nezamestnaval, plati zpetne
ze zakladu tehoz ctvrtleti. Za neuplne ctvrtleti se nic nevraci. -/
def payment (rate : Rat) (year quarter : Nat) (previous current : Option Int) : Option Payment :=
  match current, previous with
  | none, _ => none
  | some _, some base => some ⟨quarter, base, premium rate base, dueDay year quarter⟩
  | some base, none => some ⟨quarter, base, premium rate base, dueDay year (quarter + 1)⟩

/-- Pojistne za ctyri ctvrtleti roku. `prior` je posledni ctvrtleti predchoziho roku. -/
def payments (rate : Rat) (year : Nat) (prior q1 q2 q3 q4 : Option Int) : List Payment :=
  [payment rate year 1 prior q1, payment rate year 2 q1 q2, payment rate year 3 q2 q3, payment rate year 4 q3 q4].filterMap id

attribute [law_rule] miningRate hazardousRate constructionRate industrialRate farmingRate otherRate serviceRate officeRate
  annex rateOf minimumPremium premium dueDay payment

/-! ### Vlastnosti -/

/-- Priloha c. 2: rozhoduje nejpodrobnejsi skupina. Protipozarni ochrana (75.25) ma jinou sazbu nez zbytek oddilu 75,
botanicke a zoologicke zahrady (92.53) jinou nez zbytek skupiny 92.5. Maloobchod (52) priloha nejmenuje. V oddilech
17 a 74 se sazby lisi, samotny oddil proto sazbu neurci. -/
theorem rate_examples :
    [(⟨4, 7525⟩ : Activity), ⟨4, 7524⟩, ⟨4, 9253⟩, ⟨4, 9251⟩, ⟨2, 52⟩, ⟨2, 17⟩, ⟨2, 74⟩].map rateOf =
      [some 9.8, some 4.2, some 5.6, some 2.8, some 5.6, none, none] := by decide +kernel

/-- § 12 odst. 2 a priloha c. 2: 5,6 promile z 210 000 Kc je presne 1 176 Kc, koruna zakladu navic zvysi pojistne na
1 177 Kc. Nejmene se plati 100 Kc. -/
theorem premium_examples :
    [((5.6 : Rat), (210000 : Int)), (5.6, 210001), (2.8, 35714), (2.8, 35715), (2.8, 0)].map
      (fun (rate, base) => premium rate base) = [1176, 1177, 100, 101, 100] := by decide +kernel

/-- § 12 odst. 3: 31. ledna, 30. dubna, 31. cervence a 31. rijna. Patym ctvrtletim zacina dalsi rok. -/
theorem due_days :
    [1, 2, 3, 4, 5].map (fun quarter => ymd (dueDay 2026 quarter).last) =
      [(2026, 1, 31), (2026, 4, 30), (2026, 7, 31), (2026, 10, 31), (2027, 1, 31)] := by decide +kernel

theorem premium_minimum (rate : Rat) (base : Int) : minimumPremium ≤ premium rate base := by
  unfold premium; omega

/-- Zaokrouhleni pojistne nikdy nesnizi pod presny soucin zakladu a sazby. -/
theorem premium_covers (rate : Rat) (base : Int) : (base : Rat) * rate / 1000 ≤ premium rate base := by
  have h := Rat.le_ceil (x := (base : Rat) * rate / 1000)
  have m : ((base : Rat) * rate / 1000).ceil ≤ premium rate base := by unfold premium; omega
  exact Rat.le_trans h (by exact_mod_cast m)

/-- Ctvrtleti bez zamestnance nic nestoji. -/
theorem payment_without_employees (rate : Rat) (year quarter : Nat) (previous : Option Int) :
    payment rate year quarter previous none = none := rfl

/-- Pri trvajicim zamestnavani vstoupi do roku zaklady ctyr ctvrtleti, kazdy prave jednou. Posledni ctvrtleti ceka na dalsi rok. -/
theorem payments_continuing (rate : Rat) (year : Nat) (prior q1 q2 q3 q4 : Int) :
    (payments rate year prior q1 q2 q3 q4).map (·.base) = [prior, q1, q2, q3] := rfl

/-- § 12 odst. 4: prvni zaklad noveho zamestnavatele se pouzije dvakrat, zpetne a za nasledujici ctvrtleti ve stejny den. -/
theorem payments_first (rate : Rat) (year : Nat) (q1 q2 q3 q4 : Int) :
    let rows := payments rate year none q1 q2 q3 q4
    rows.map (·.base) = [q1, q1, q2, q3] ∧ (rows.map (·.due)).take 2 = [dueDay year 2, dueDay year 2] := ⟨rfl, rfl⟩

end CzLaw.UrazovePojisteni.Zamestnavatel
