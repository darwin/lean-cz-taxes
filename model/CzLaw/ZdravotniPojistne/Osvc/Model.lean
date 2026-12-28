import CzLaw.Zdp.Dpfo.TaxBase
import CzLaw.Zdp.PausalniRezim.Band

/-!
# CzLaw.ZdravotniPojistne.Osvc.Model — pojistne na verejne zdravotni pojisteni OSVC za rok

Rocni pojistne osoby samostatne vydelecne cinne podle zakona c. 592/1992 Sb. Rozhodnym obdobim
je kalendarni rok (§ 4 odst. 2). Vypocet navazuje na model DPFO:

1. danovym zakladem je dilci zaklad dane § 7 zakona o danich z prijmu (§ 3a odst. 1),
2. vymerovacim zakladem je 50 % danoveho zakladu (§ 3a odst. 1),
3. pojistne se odvadi nejmene z minimalniho vymerovaciho zakladu, dvanactinasobku 50 % prumerne
   mzdy (§ 3a odst. 2),
4. minimalni vymerovaci zaklad se snizi na pomernou cast podle poctu kalendarnich mesicu, ve
   kterych pro osobu platil (§ 3a odst. 3 a 4),
5. pojistne cini 13,5 % vymerovaciho zakladu a zaokrouhluje se na cele koruny nahoru (§ 2).

OSVC, jejiz dan z prijmu je rovna pausalni dani, plati pojistne z vymerovaciho zakladu pasma
pausalniho rezimu (§ 3a odst. 5 az 7) a zalohy podle § 8a. Danovy zaklad ani minimum se u ni
nepouziji.

Co model zamerne vynechava, je oznaceno `-- MODEL:` a shrnuto v `doc/hranice-modelu.md`.
-/

namespace CzLaw.ZdravotniPojistne.Osvc

open CzLaw.Zdp.Dpfo (Params Taxpayer partial7)
open CzLaw.Zdp.PausalniRezim (Band)

/-! ## Castky ze zakona -/

/-- § 2 odst. 1: pojistne cini 13,5 % z vymerovaciho zakladu. -/
def ratePct : Rat := 13.5
/-- § 3a odst. 1: vymerovacim zakladem je 50 % danoveho zakladu. -/
def baseSharePct : Nat := 50
/-- § 3a odst. 2: minimalni vymerovaci zaklad je dvanactinasobek podilu prumerne mzdy. -/
def minimumMultiple : Nat := 12
/-- § 3a odst. 2: podil prumerne mzdy v minimalnim vymerovacim zakladu, 50 %. -/
def minimumWagePct : Nat := 50

/-! ## Minimalni vymerovaci zaklad -/

/-- § 3a odst. 2: prumerna mzda pro ucely zdravotniho pojistneho. Soucin vseobecneho vymerovaciho
zakladu a prepocitaciho koeficientu, zaokrouhleny na cele Kc nahoru. Obe hodnoty stanovi narizeni
vlady a model je prebira z parametru roku. Predpoklad ji nahrazuje. -/
def averageWage (p : Params) : Int :=
  match p.assumed with
  | some a => a.averageWage
  | none => (p.assessmentBase * p.conversionCoefficient).ceil

/-- § 3a odst. 2: minimalni vymerovaci zaklad za cele rozhodne obdobi. -/
def annualMinimumBase (p : Params) : Rat := minimumMultiple * percent minimumWagePct (averageWage p)

/-- § 3a odst. 4: minimalni vymerovaci zaklad snizeny na pomernou cast podle poctu kalendarnich
mesicu. `months` je pocet mesicu rozhodneho obdobi, ve kterych minimum platilo. Pro osobu, pro
kterou minimum neplati po cele rozhodne obdobi (§ 3a odst. 3), je to nula. -/
-- MODEL: [health.months] pocet mesicu prebira model ze vstupu. Mesic se nezapocte, pokud po cely kalendarni mesic
-- osoba nebyla OSVC, mela narok na nemocenske, penezitou pomoc v materstvi nebo dlouhodobe
-- osetrovne z pojisteni OSVC, anebo pro ni platila vyjimka podle § 3a odst. 3. Pro OSVC, ktera byla
-- aspon po cast roku poplatnikem v pausalnim rezimu a jejiz dan neni rovna pausalni dani, se
-- odstavce 3 a 4 nepouziji (§ 3a odst. 7 veta druha) a vstupem je 12 mesicu.
def minimumBase (p : Params) (months : Nat) : Rat := annualMinimumBase p * (min months 12 : Nat) / 12

/-! ## Vymerovaci zaklad a pojistne -/

/-- § 3a odst. 1: od roku 2021 je danovym zakladem dilci zaklad dane z prijmu ze samostatne cinnosti. Do konce roku
2020 rozhodoval prijem po odpoctu vydaju, uprava zakladu dane podle § 23 odst. 8 ZDP se proto neprojevi. -/
-- MODEL: [health.income-2020] za rok 2020 predpokladame OSVC bez ucetnictvi, ktera neni spolecnikem v. o. s. ani
-- komplementarem k. s. Jen u nich zakon uz tehdy vychazel ze zakladu dane.
def incomeBase (p : Params) (t : Taxpayer) : Rat :=
  if p.year = 2020 then t.selfEmployed.income - t.selfEmployed.expenses else partial7 t

/-- § 3a odst. 1: vymerovacim zakladem je 50 % danoveho zakladu. -/
def assessmentBase (taxBase : Rat) : Rat := percent baseSharePct taxBase

/-- § 3a odst. 2 a 3: pojistne se odvadi z vymerovaciho zakladu, nejmene vsak z minimalniho.
Bez minima je zakladem vymerovaci zaklad podle odstavce 1. -/
-- MODEL: [health.loss] pri ztrate bez minima je zaklad nulovy. Zakon zaporny zaklad neupravuje, prehled OSVC
-- i vzorce VZP nahrazuji zaporny vysledek nulou.
def premiumBase (p : Params) (months : Nat) (taxBase : Rat) : Rat :=
  max (assessmentBase taxBase) (minimumBase p months)

/-- § 2: 13,5 % ze zakladu pro odvod pojistneho, zaokrouhleno na cele koruny nahoru. Argumenty
jsou pocet mesicu s minimem a danovy zaklad podle `incomeBase`. -/
def premiumFor (p : Params) (months : Nat) (taxBase : Rat) : Int :=
  (percent ratePct (premiumBase p months taxBase)).ceil

/-- § 2 a § 3a: rocni pojistne poplatnika z jeho prijmu ze samostatne cinnosti. -/
-- MODEL: [health.regime] OSVC, jejiz dan je rovna pausalni dani, pocita `flatPremium`. Dilci zaklad prebirame
-- presny vcetne zlomku koruny (doc/otazky.md, otazka 9). Pojistne ze zamestnani (§ 3) pocitame z mesicnich mezd zvlast.
-- MODEL: [health.expenses] skutecne vydaje v dilcim zakladu neobsahuji pojistne OSVC (§ 25 odst. 1 pism. g ZDP),
-- pojistne proto dilci zaklad zpetne nemeni.
-- MODEL: [health.year] pojistne priradime roku, za ktery se plati. Zalohy, doplatek a preplatek (§ 7 a § 8)
-- nepocitame.
def premium (p : Params) (months : Nat) (t : Taxpayer) : Int := premiumFor p months (incomeBase p t)

/-! ## Pausalni rezim -/

/-- § 3a odst. 5 pism. b): vymerovaci zaklad pro druhe pasmo pausalniho rezimu. -/
def secondBandBase : Int := 319200
/-- § 3a odst. 5 pism. c): vymerovaci zaklad pro treti pasmo pausalniho rezimu. -/
def thirdBandBase : Int := 470400
/-- § 8a: zaloha se stanovi z jedne dvanactiny vymerovaciho zakladu pasma. -/
def advanceParts : Nat := 12

/-- § 3a odst. 5 a 6: vymerovaci zaklad OSVC, jejiz dan z prijmu je rovna pausalni dani, za cely
rok. Urcuje ho pasmo, podle ktereho je stanovena pausalni dan. Pro prvni pasmo je to minimalni
vymerovaci zaklad. -/
def flatBase (p : Params) : Band → Rat
  | .first => annualMinimumBase p
  | .second => secondBandBase
  | .third => thirdBandBase

/-- § 3a odst. 7: vymerovaci zaklad snizeny na pomernou cast podle poctu kalendarnich mesicu
v pausalnim rezimu. -/
def flatPremiumBase (p : Params) (b : Band) (months : Nat) : Rat :=
  flatBase p b * (min months 12 : Nat) / 12

/-- § 2: pojistne OSVC, jejiz dan z prijmu je rovna pausalni dani, zaokrouhlene na cele koruny
nahoru. -/
def flatPremium (p : Params) (b : Band) (months : Nat) : Int :=
  (percent ratePct (flatPremiumBase p b months)).ceil

/-- § 8a: mesicni zaloha poplatnika v pausalnim rezimu, 13,5 % z dvanactiny vymerovaciho zakladu
zvoleneho pasma. -/
-- MODEL: [flat-health.rounding] zalohu zaokrouhlujeme na cele koruny nahoru podle § 2 odst. 2, zalohy jsou formou placeni
-- pojistneho (§ 7 odst. 1). Zalohy zverejnene Financni spravou (3 306, 3 591 a 5 292 Kc) tomu
-- odpovidaji.
def flatAdvance (p : Params) (b : Band) : Int := (percent ratePct (flatBase p b / advanceParts)).ceil

/-! ## Vysledek -/

/-- Mezivysledky a vysledek rocniho pojistneho OSVC v poradi radku prehledu pro zdravotni pojistovnu. -/
structure Result where
  /-- § 3a odst. 1: 50 % dilciho zakladu dane § 7 ZDP, za rok 2020 prijmu po odpoctu vydaju. -/
  assessmentBase : Rat
  /-- § 3a odst. 2 a 4: minimalni vymerovaci zaklad za mesice, ve kterych platil. -/
  minimumBase : Rat
  /-- § 3a odst. 2: zaklad, ze ktereho se pojistne odvadi. -/
  premiumBase : Rat
  /-- § 2: pojistne za rozhodne obdobi. -/
  premium : Int
  deriving Repr, DecidableEq

def compute (p : Params) (months : Nat) (t : Taxpayer) : Result :=
  { assessmentBase := assessmentBase (incomeBase p t), minimumBase := minimumBase p months,
    premiumBase := premiumBase p months (incomeBase p t), premium := premium p months t }

-- `Result` a `compute` jen skladaji vysledky, proto bez `law_rule`.
attribute [law_rule]
  ratePct baseSharePct minimumMultiple minimumWagePct averageWage annualMinimumBase minimumBase
  incomeBase assessmentBase premiumBase premiumFor premium
  secondBandBase thirdBandBase advanceParts flatBase flatPremiumBase flatPremium flatAdvance

end CzLaw.ZdravotniPojistne.Osvc
