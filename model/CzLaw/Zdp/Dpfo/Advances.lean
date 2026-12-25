import CzLaw.Zdp.Dpfo.ForeignCredit
import CzLaw.DanovyRad.Deadlines.Model

/-!
# CzLaw.Zdp.Dpfo.Advances — zalohy na dan na dalsi zalohove obdobi (§ 38a)

Z dane vypoctene za zdanovaci obdobi urci periodicitu a vysi zaloh, ktere poplatnik plati
v nasledujicim zalohovem obdobi. Zalohy uz zaplacene vyporadava `TaxPayments.balance`.
-/

namespace CzLaw.Zdp.Dpfo

/-- § 38a odst. 2 pism. a): do teto posledni zname danove povinnosti se zalohy neplati. -/
def advanceExemptLimit : Int := 30000
/-- § 38a odst. 3 a 4: nad touto posledni znamou danovou povinnosti se plati ctvrtletni zalohy. -/
def advanceQuarterlyLimit : Int := 150000
/-- § 38a odst. 3: pololetni zaloha v procentech posledni zname danove povinnosti. -/
def advanceHalfYearPct : Int := 40
/-- § 38a odst. 5: od tohoto podilu dilciho zakladu § 6 na zakladu dane se zalohy neplati. -/
def advanceWaiverSharePct : Int := 50
/-- § 38a odst. 5: od tohoto podilu dilciho zakladu § 6 na zakladu dane se zalohy plati v polovicni vysi. -/
def advanceHalfSharePct : Int := 15

/-- § 38a odst. 3 a 4: zaloha splatna do 15. dne uvedeneho mesice zdanovaciho obdobi. -/
structure Advance where
  month : Nat
  amount : Int
  deriving Repr, DecidableEq

/-- § 38a odst. 1 a § 38f odst. 8: cast prijmu a dane podle § 10 uvnitr jednoho statu. -/
structure GeneralSource extends ForeignIncome where
  income10 : Int := 0
  tax10 : Int := 0
  gross10 : Int := 0
  deriving Repr

/-- § 38a odst. 1: ze zapoctu odstranime i dan pripadajici na vyloucene prijmy. -/
def GeneralSource.forAdvances (f : GeneralSource) : ForeignIncome :=
  { f.toForeignIncome with
    income := f.income - f.income10, taxPaid := f.taxPaid - f.tax10, gross := f.gross.map (· - f.gross10) }

/-- § 38a odst. 1: posledni znama danova povinnost bez prijmu a vydaju podle § 10 a bez dane
ze samostatneho zakladu podle § 16a. -/
-- MODEL: [advances.liability] posledni znamou danovou povinnosti je dan po slevach § 35ba a po sleve na deti,
-- vypoctena z tehoz vstupu bez § 10 a bez samostatneho zakladu. Danovy bonus ji nesnizuje pod nulu.
-- Prosty zapocet podle § 38f snizuje danovou povinnost. Jeho strop pocitame znovu bez § 10.
-- Podil prijmu a dane § 10 u kazdeho statu potvrzuje vstup. Smluvni sazba je pro obe casti stejna.
-- Predpokladame radne priznani za cele zdanovaci obdobi, ktere je poslednim znamym.
def taxForAdvances (p : Params) (t : Taxpayer) (general : List GeneralSource := [])
    (ratio : Rat → Rat := id) : Result :=
  (computeCredited p { t with other := {} } none (general.map GeneralSource.forAdvances) [] ratio).result

/-- § 38a odst. 1 a § 38f odst. 2: dan po zapoctu a slevach pred posouzenim § 38b. -/
def lastKnownLiability (p : Params) (t : Taxpayer) (general : List GeneralSource := [])
    (ratio : Rat → Rat := id) : Int :=
  (taxForAdvances p t general ratio).taxComputed

/-- Vylouceni § 10 se tyka zakladu, zahranicnich prijmu i zaplacene dane. -/
theorem liability_without_other (p : Params) [p.Enacted] (t : Taxpayer) (general : List GeneralSource) :
    lastKnownLiability p t general =
      (computeCredited p { t with other := {} } none (general.map GeneralSource.forAdvances) []).result.taxComputed := rfl

/-- Bez zahranicnich prijmu je posledni znamou povinnosti bezna rocni dan vypoctena bez § 10. -/
theorem liability_without_foreign (p : Params) [p.Enacted] (t : Taxpayer) :
    lastKnownLiability p t = (compute p { t with other := {} }).taxComputed := by
  simp [lastKnownLiability, taxForAdvances, computeCredited_nil]

theorem credit_advance_example :
    let t : Taxpayer := {
      employment := 200000, selfEmployed := { trade := 1000000 }
      capital := { other := 400000 }, other := { occasional := 100000 } }
    let source : GeneralSource := {
      income := 500000, taxPaid := 100000, treatyRatePct := 20
      income10 := 100000, tax10 := 20000 }
    lastKnownLiability p2025 t [source] = 59160 := by decide +kernel

/-- § 38a odst. 1: z prijmu 500 000 Kc a zahranicni dane 100 000 Kc se pro zalohy vynecha cast podle § 10. -/
theorem credit_advance_source :
    let source := GeneralSource.forAdvances {
      income := 500000, taxPaid := 100000, treatyRatePct := 20
      income10 := 100000, tax10 := 20000 }
    (source.income, source.taxPaid, source.treatyRatePct) = (400000, 80000, 20) ∧
    (GeneralSource.forAdvances { income := 90, taxPaid := 9, treatyRatePct := 10, gross := some 100, income10 := 30, gross10 := 35 }).gross =
      some 65 := by decide +kernel

/-- § 38a odst. 5 a § 36 odst. 6 do konce roku 2026: z prijmu podle § 6 odst. 4 zahrnutych do priznani
srazel platce dan zvlastni sazbou, zalohy podle § 38h z nich srazet nemel. Od roku 2027 jsou tyto prijmy
samostatnym zakladem pro vypocet zalohy podle § 38h a v podilu zustavaji. -/
def withoutAdvanceDuty (p : Params) (included : Int) : Int :=
  if p.period.from2027 then 0 else included

/-- § 38a odst. 5 a 9: cast zaloh podle podilu dilciho zakladu ze zavisle cinnosti, ze ktereho mel platce
povinnost srazit zalohy, na zakladu dane. Zaklad zahrnuje i § 10, ktery posledni znama povinnost vynechava.
`withoutDuty` je cast prijmu § 6 bez povinnosti srazet (r. 35 priznani). Bez jinych dilcich zakladu nez § 6
se zalohy neplati. -/
-- MODEL: [advances.employment] ze vsech prijmu § 6 ve vstupu mimo `withoutDuty` mel platce povinnost srazit
-- zalohy (§ 38h). Prijmy ze zavisle cinnosti ze zahranici podle § 38a odst. 9 jsou mimo vypocet. Jine prijmy
-- podle odst. 9 posuzujeme podle kladneho souctu ostatnich dilcich zakladu.
def advanceShare (t : Taxpayer) (withoutDuty : Int := 0) (p : Params := p2026) : Rat :=
  let wages : Rat := partial6 t - withoutDuty
  if 0 < partial6 t ∧ taxBase t p ≤ partial6 t then 0
  else if wages ≤ 0 then 1
  else if percent advanceWaiverSharePct (taxBase t p) ≤ wages then 0
  else if percent advanceHalfSharePct (taxBase t p) ≤ wages then 1 / 2
  else 1

/-- § 38a odst. 2 az 5 a § 146 odst. 2 danoveho radu: zalohy na nasledujici zalohove obdobi.
Do 30 000 Kc zadne, do 150 000 Kc dve po 40 % se splatnosti v sestem a dvanactem mesici,
jinak ctyri po ctvrtine se splatnosti ve tretim, sestem, devatem a dvanactem mesici. -/
-- MODEL: [advances.changes] bez zmeny posledni zname danove povinnosti behem obdobi (§ 38a odst. 7), bez ukonceni
-- cinnosti (odst. 8) a bez stanoveni zaloh jinak podle § 174 danoveho radu. Rok s dani rovnou pausalni dani
-- zalohy podle § 38a nezaklada, plati se pausalni zalohy.
def incomeTaxAdvancesExact (liability share : Rat) : List Advance :=
  if liability ≤ advanceExemptLimit ∨ share = 0 then []
  else if liability ≤ advanceQuarterlyLimit then
    [6, 12].map fun month => ⟨month, DanovyRad.Rounding.roundAdvanceUp (percent advanceHalfYearPct liability * share)⟩
  else
    [3, 6, 9, 12].map fun month => ⟨month, DanovyRad.Rounding.roundAdvanceUp ((liability : Rat) / 4 * share)⟩

/-- § 38a odst. 2 az 5: posledni znama dan fyzicke osoby v celych Kc. -/
def incomeTaxAdvances (liability : Int) (share : Rat) : List Advance :=
  incomeTaxAdvancesExact liability share

/-- Zalohy na dalsi zalohove obdobi z rocniho vypoctu poplatnika. -/
def nextAdvances (p : Params) (t : Taxpayer) (general : List GeneralSource := []) : List Advance :=
  incomeTaxAdvances (lastKnownLiability p t general) (advanceShare t 0 p)

theorem advances_example :
    incomeTaxAdvances 59160 1 = [⟨6, 23700⟩, ⟨12, 23700⟩] ∧ incomeTaxAdvances 30000 1 = [] ∧
    incomeTaxAdvances 150000 1 = [⟨6, 60000⟩, ⟨12, 60000⟩] ∧
    incomeTaxAdvances 150001 1 = [⟨3, 37600⟩, ⟨6, 37600⟩, ⟨9, 37600⟩, ⟨12, 37600⟩] ∧
    incomeTaxAdvances 59160 (1 / 2) = [⟨6, 11900⟩, ⟨12, 11900⟩] := by decide +kernel

/-- DPP 100 000 Kc zahrnute do priznani a kapitalovy prijem 500 000 Kc: do roku 2026 jde o prijem bez
povinnosti srazit zalohy a zalohy se plati v plne vysi, od roku 2027 v polovicni. Jen s prijmy § 6 se
zalohy neplati. -/
theorem advance_share_included_withholding :
    let t : Taxpayer := { employment := 100000, capital := { other := 500000 } }
    advanceShare t (withoutAdvanceDuty p2025 100000) = 1 ∧ advanceShare t (withoutAdvanceDuty p2026 100000) = 1 ∧
    advanceShare t (withoutAdvanceDuty p2027 100000) = 1 / 2 ∧
    advanceShare { employment := 100000 } (withoutAdvanceDuty p2026 100000) = 0 := by decide +kernel

/-- § 38a odst. 5: podil mzdy 50 % zalohy zrusi, od 15 % je snizi na polovinu, pod 15 % nebo bez mzdy se plati cele. -/
theorem advance_share_boundaries :
    [((500000 : Int), (500000 : Int)), (499999, 500001), (150000, 850000), (149999, 850001), (1, 1), (0, 0)].map
      (fun (wage, other) => advanceShare { employment := wage, capital := { other } }) = [0, 1 / 2, 1 / 2, 1, 0, 1] ∧
    [p2026, p2027].map (withoutAdvanceDuty · 100000) = [100000, 0] := by decide +kernel

/-- § 38a odst. 1 az 5: mzda 200 000 Kc je necela tretina zakladu 700 000 Kc, dve zalohy se proto plati v polovicni
vysi. Prijem 100 000 Kc podle § 10 do posledni zname povinnosti nepatri, do podilu mzdy ano. Pri mzde za polovinu zakladu
se zalohy neplati. -/
theorem next_advances_example :
    let t : Taxpayer := { employment := 200000, selfEmployed := { trade := 1000000 }, other := { occasional := 100000 } }
    lastKnownLiability p2025 t = 59160 ∧ nextAdvances p2025 t = [⟨6, 11900⟩, ⟨12, 11900⟩] ∧
    nextAdvances p2026 { employment := 500000, capital := { other := 500000 } } = [] := by decide +kernel

attribute [law_rule] incomeTaxAdvancesExact advanceExemptLimit advanceQuarterlyLimit advanceHalfYearPct advanceWaiverSharePct
  advanceHalfSharePct Advance GeneralSource.forAdvances taxForAdvances lastKnownLiability withoutAdvanceDuty advanceShare incomeTaxAdvances
  nextAdvances

/-- § 38a odst. 3 a 4 ZDP a § 33 odst. 4 danoveho radu: zaloha je splatna do 15. dne uvedeneho mesice. -/
def advanceDueDay (year : Int) (month : Nat) : DanovyRad.Deadlines.Deadline :=
  .of (DanovyRad.Deadlines.monthDay year month 15)

/-- Zalohy splatne v cervnu a prosinci 2027 pripadaji na pracovni dny 15. cervna a 15. prosince. -/
theorem advance_due_2027 :
    [6, 12].map (fun m => DanovyRad.Deadlines.ymd (advanceDueDay 2027 m).last) = [(2027, 6, 15), (2027, 12, 15)] := by
  decide +kernel

/-- § 38a odst. 1, 3 a 4: terminy mezi dvema lhutami priznani. Pri zmene lhuty mohou
do jednoho zalohoveho obdobi spadat dva cervny nebo zadny. -/
def advanceDates (year : Int) (months nextMonths : Nat) : List (Nat × DanovyRad.Deadlines.Deadline) :=
  let first := (DanovyRad.Deadlines.filingDeadline year months).last.toEpochDay.val
  let last := (DanovyRad.Deadlines.filingDeadline (year + 1) nextMonths).last.toEpochDay.val
  [3, 6, 9, 12].flatMap fun m =>
    [year + 1, year + 2].filterMap fun y =>
      let due := advanceDueDay y m
      let day := due.last.toEpochDay.val
      if first < day && day ≤ last then some (m, due) else none

/-- § 38a odst. 1: zalohove obdobi zacina dnem po lhute pro priznani a konci posledni den pristi lhuty. Kdo pristi rok
podava pozdeji, plati v nem zalohu i v cervnu nasledujiciho roku. Kdo podava driv, cervnovou zalohu vynecha. -/
theorem advance_period_examples :
    let days (months next : Nat) :=
      (advanceDates 2025 months next).map fun (month, due) => (month, DanovyRad.Deadlines.ymd due.last)
    days 3 3 = [(3, 2027, 3, 15), (6, 2026, 6, 15), (9, 2026, 9, 15), (12, 2026, 12, 15)] ∧
    days 3 6 = [(3, 2027, 3, 15), (6, 2026, 6, 15), (6, 2027, 6, 15), (9, 2026, 9, 15), (12, 2026, 12, 15)] ∧
    days 6 3 = [(3, 2027, 3, 15), (9, 2026, 9, 15), (12, 2026, 12, 15)] := by decide +kernel

attribute [law_rule] advanceDueDay advanceDates

end CzLaw.Zdp.Dpfo
