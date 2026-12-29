import CzLaw.Zdp.Dpfo.Model

/-! # CzLaw.Zdp.Dpfo.Examples — pocetni priklady k jednotlivym ustanovenim -/

namespace CzLaw.Zdp.Dpfo

/-- § 23 odst. 8 pism. b) bod 2: pohledavky 200 000 Kc a dluhy 50 000 Kc zvysi zaklad roku pred zmenou
o 150 000 Kc. Pri vydajich procentem z prijmu se zaklad upravi jen o pohledavky (bod 3). -/
theorem transition_example :
    partial7 { selfEmployed := { trade := 1000000, mode := .actual, actualExpenses := 600000,
                                 transition := some { receivables := 200000, debts := 50000 } } } = 550000 ∧
    partial7 { selfEmployed := { trade := 1000000, transition := some { receivables := 200000 } } } = 600000 := by
  decide +kernel

/-- § 6 odst. 12 a § 16a v roce 2020. Zvyseni se pocita z hrube mzdy,
zatimco zaklad dane zahrnuje i pojistne. Ztrata podle § 7 snizi pouze zvyseni. -/
theorem solidarity_2020 :
    let t : Taxpayer := { employment := 2100000, employerPremium := 603676 }
    let loss := { t with selfEmployed := { mode := .actual, actualExpenses := 427920 } }
    partial6 t = 2703676 ∧ solidarity p2020 t = 29954.4 ∧
    solidarity p2020 loss = 0 ∧ partial6 loss = 2703676 ∧
    solidarity p2021 t = 0 ∧ cappedBonus p2020 65000 = 60300 ∧ cappedBonus p2021 65000 = 65000 := by
  decide +kernel

/-- § 5 odst. 3, § 16a a § 34 odst. 1: uplatnena ztrata z minulych let snizi zaklad solidarniho zvyseni jen do
vysledku § 7. Mzda nad hranici se zvysi i tehdy, kdyz ztrata pokryje i prijmy podle § 8 az 10. Bez zisku podle § 7
ztrata zvyseni nesnizi vubec. -/
theorem solidarity_prior_loss :
    let year := fun (wage profit yield used : Nat) =>
      { employment := wage, selfEmployed := { trade := profit, mode := .actual }, capital := { other := yield }
        priorLosses := [⟨2019, used, used, false⟩] : Taxpayer }
    solidarity p2020 (year 0 3000000 0 2000000) = 0 ∧ solidarity p2020 (year 0 3000000 0 0) = percent 7 (3000000 - 1672080) ∧
    solidarity p2020 (year 2000000 500000 500000 1000000) = percent 7 (2000000 - 1672080) ∧
    solidarity p2020 (year 2000000 0 1000000 1000000) = percent 7 (2000000 - 1672080) := by
  decide +kernel

/-- § 16 odst. 1 a § 21g: hranice sazby 23 % v letech 2020 az 2027, v roce 2020 hranice solidarniho zvyseni. -/
theorem rate_thresholds :
    Params.all.map rateThreshold = [1672080, 1701168, 1867728, 1935552, 1582812, 1676052, 1762812, 1859868] := by decide +kernel

/-- § 35c odst. 4 a § 35ba odst. 1 pism. a): prijem potrebny pro bonus a sleva na poplatnika v letech 2020 az 2027. -/
theorem yearly_amounts :
    Params.all.map bonusIncomeThreshold = [87600, 91200, 97200, 103800, 113400, 124800, 134400, 149400] ∧
    Params.all.map taxpayerCredit = [24840, 27840, 30840, 30840, 30840, 30840, 30840, 30840] := by decide +kernel

/-- § 16 a § 16a: v roce 2020 jedina sazba 15 % a solidarni zvyseni zaokrouhlene zvlast, od roku 2021 sazba 23 % nad
hranici. -/
theorem tax_examples :
    [tax16 p2020 3000000, tax16 p2021 2000000] = [450000, 323907] ∧
    incomeTax p2020 { employment := 2100000, employerPremium := 603676 } = 435495 := by decide +kernel

/-- § 8 odst. 2, 5 a 6: vydaj snizi jen prijem, ke kteremu patri, nejvyse na nulu. Ztratovy dluhopis prijem ze
ziskoveho nesnizi. -/
theorem capital_example :
    let c : Capital := { other := 1000, businessInterest := 200, loans := [⟨5000, 6000⟩, ⟨3000, 1000⟩],
                         redemptions := [⟨10000, 9000⟩, ⟨5000, 7000⟩], benefits := [⟨2000, 500⟩, ⟨1000, 4000⟩] }
    (c.redemptionIncome, c.income, partial8 { capital := c }) = (1000, 13200, 5700) := by decide +kernel

/-- § 23 odst. 8 pism. b): pri skutecnych vydajich zmeni zaklad pohledavky, dluhy i zasoby, pri pausalnich jen
pohledavky. -/
theorem transition_adjustments :
    let s (mode : ExpenseMode) : SelfEmployed := { mode, transition := some ⟨200000, 50000, 30000⟩ }
    [s .actual, s .flat, {}].map (·.transitionAdjustment) = [180000, 200000, 0] := by decide +kernel

/-- § 10 odst. 1 a 4: kazdy druh prijmu se omezi zvlast, ztrata z jednoho derivatu ostatni prijmy nesnizi. Do celkovych
prijmu podle § 38b patri zdanitelne prijmy pred vydaji. -/
theorem other_income_example :
    let t : Taxpayer := {
      employment := 600000, selfEmployed := { trade := 100000 }, capital := { other := 13200 }, rent := { income := 40000 }
      other := {
        securities := { proceeds := 100001, cost := 60001 }, interests := { proceeds := 10, cost := 4 }
        crypto := { proceeds := 100000, cost := 5, excludedProceeds := 500, excludedCost := 200 }
        occasional := 50001, occasionalCost := 10001, gifts := [⟨1, 50001, true, .none⟩]
        property := { proceeds := 3000000, cost := 2900000 }, derivatives := [⟨700, 200⟩, ⟨300, 1000⟩] } }
    (partial10 t, otherTaxableIncome t, taxableIncome t) = (230807, 3254713, 3954713) := by decide +kernel

/-- § 10 odst. 3 pism. a) a odst. 1 pism. c): prilezitostny prijem 50 000 Kc je osvobozeny, prijem z podilu ani v jedne
korune. -/
theorem other_income_limits :
    let t (occasional : Int) (interests : Rat) : Taxpayer := { other := { occasional, interests := { proceeds := interests } } }
    [t 50000 1, t 50001 0].map (fun t => (partial10 t, otherTaxableIncome t)) = [(1, 1), (50001, 50001)] := by decide +kernel

/-- § 5 odst. 3: ztrata ze samostatne cinnosti se nejdriv odecte od kapitalovych prijmu, najmu i ostatnich prijmu. -/
theorem unused_loss_example :
    let t : Taxpayer := {
      employment := 600000, selfEmployed := { mode := .actual, actualExpenses := 100000 }, capital := { other := 30000 }
      rent := { income := 5000, mode := .actual }, other := { occasional := 60000 } }
    (taxBase t, unusedLoss t) = (600000, 5000) := by decide +kernel

/-- § 10 odst. 3 pism. a): derivaty jsou do 50 000 Kc osvobozene az od roku 2024. -/
theorem derivative_exemption :
    [(50000, 2023), (50000, 2024), (50001, 2024)].map (fun ((proceeds : Rat), year) =>
      (DerivativeIncome.afterExemption ⟨proceeds, 10000⟩ year).gain) = [40000, 0, 40001] := by decide +kernel

/-- § 15 odst. 1: strop daru 30 % zakladu plati do roku 2026, potom 15 %. -/
theorem gift_cap_change :
    [p2026, p2027].map (fun p => giftDeduction 100000 40000 p) = [30000, 15000] := by decide +kernel

/-- § 15 odst. 5 a 6: do konce roku 2023 ma penzijni sporeni i zivotni pojisteni vlastni strop 24 000 Kc, pote plati
spolecny strop 48 000 Kc. -/
theorem savings_examples :
    let d : Deductions := { pensionSaving := 30000, lifeInsurance := 10000, retirement := 60000 }
    [p2023, p2024].map d.savings = [34000, 48000] ∧
    ({ pensionSaving := 10000, lifeInsurance := 30000, retirement := 20000 } : Deductions).savings p2023 = 34000 ∧
    ({ retirement := 20000 } : Deductions).savings p2026 = 20000 := by decide +kernel

/-- § 35ba odst. 1 pism. b) a f), odst. 3 a § 35bb: sleva na manzela se zdvojnasobi s prukazem ZTP/P a krati po mesicich,
slevu na studenta a skolkovne zrusil rok 2024. Mesic zadany dvakrat se pocita jednou. -/
theorem personal_credit_examples :
    [({ claimSpouse := true, spouseZtpp := true } : Personal), { claimSpouse := true, spouseMonths := some [0, 1, 2, 3, 4, 5, 6] },
      { claimSpouse := true, spouseMonths := some [0, 0, 1] }, { spouseIncome := 1 }].map spouseCredit = [49680, 14490, 4140, 0] ∧
    [p2023, p2024].map (studentCredit · { studentMonths := none }) = [4020, 0] ∧
    studentCredit p2023 { studentMonths := some [0, 1, 2, 3, 4] } = 1675 ∧
    [p2022, p2023, p2024].map (preschoolCredit · { preschool := [{ expenses := 20000 }, { expenses := 5000 }] }) =
      [21200, 22300, 0] := by decide +kernel

/-- § 35bc a § 35bd: rok 2027 obnovil slevu na studenta i za umisteni ditete. Kazde dite ma vlastni strop ve vysi minimalni
mzdy. -/
theorem study_and_preschool_2027 :
    Params.all.map (·.period.studyAndPreschool) = [true, true, true, true, false, false, false, true] ∧
    [none, some [0, 1, 2, 3, 4]].map (fun months => studentCredit p2027 { studentMonths := months }) = [4020, 1675] ∧
    preschoolCredit p2027 { preschool := [{ expenses := 30000 }, { expenses := 5000 }] } = 29900 := by decide +kernel

/-- § 35ba odst. 3: duchod priznany 10. cervna dava slevu od cervence, prukaz ZTP/P platny od unora za jedenact mesicu. -/
theorem disability_credit_examples :
    let from7 : ClaimMonths := some [6, 7, 8, 9, 10, 11]
    [({ invalidity := .third, invalidityMonths := from7 } : Personal), { invalidity := .firstOrSecond, invalidityMonths := from7 },
      { invalidity := .third }, { invalidityMonths := from7 }].map invalidityCredit = [2520, 1260, 5040, 0] ∧
    [({ ztpp := true, ztppMonths := some [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] } : Personal), { ztpp := true }, { ztppMonths := from7 }].map
      ztppCredit = [14795, 16140, 0] := by decide +kernel

/-- § 35ba odst. 1: vsechny slevy za rok 2023 dohromady. -/
theorem personal_credit_sum :
    personalCredits { claimSpouse := true, invalidity := .third, ztpp := true, studentMonths := none,
                      preschool := [{ expenses := 30000 }] } p2023 =
      30840 + 24840 + 5040 + 16140 + 4020 + 17300 := by decide +kernel

/-- § 35c odst. 1, 7 a 10 a cl. IV bod 1 zakona c. 285/2021 Sb.: starsi castky na druhe a dalsi dite a tri mesice naroku. -/
theorem child_benefit_examples :
    childBenefit { children := kids [false, false, false, true] } true = 107220 ∧
    childBenefit { children := [{ order := 2, months := some [0, 1, 2] }] } = 5580 := by decide +kernel

/-- § 38b: od roku 2023 se mala dan nepredepise do prijmu 50 000 Kc, drive jen do 15 000 Kc. -/
theorem assessment_limit_change :
    [p2022, p2023].map (fun p => [15000, 15001, 50000, 50001].map fun income => assessedTax false income 500 p) =
      [[0, 500, 500, 500], [0, 0, 0, 500]] := by decide +kernel

/-- § 16a odst. 2 a § 16ab odst. 1 az 3: samostatny zaklad se zaokrouhli na sta dolu. Dan z nej se secte s ostatni dani
po odecteni bonusu, vyssi bonus se o ni jen snizi. -/
theorem separate_tax_examples :
    [100050, 99, -500].map separateTax = [15000, 0, 0] ∧
    [((100 : Int), (0 : Int)), (0, 2000), (0, 3000), (0, 5000)].map (fun (general, bonus) => offsetSeparate general bonus 3000) =
      [(3100, 0), (1000, 0), (0, 0), (0, 2000)] := by decide +kernel

/-- § 38b: do celkovych prijmu patri i samostatny zaklad. Najem 10 000 Kc a dividenda 40 001 Kc uz mez prekroci. -/
theorem separate_assessment :
    [40000, 40001].map (fun dividend => (compute p2026 { rent := { income := 10000 } } (some dividend)).taxDue) = [0, 6000] := by
  decide +kernel

/-- § 35c odst. 4: pro bonus se scitaji prijmy podle § 6 a § 7 pred vydaji. -/
theorem bonus_income_example :
    bonusIncome { employment := 100, selfEmployed := { craft := 1, trade := 20, bizRent := 300, other := 4000 },
                  rent := { income := 9 } } = 4421 := by decide +kernel

/-- § 38a odst. 1, § 35c odst. 12 a § 38ch odst. 5: vyplacene bonusy doplatek zvysi, srazene zalohy po odecteni vracenych
preplatku a dalsi platby ho snizi. -/
theorem payment_balance :
    ({ withheld := 3000, refunded := 500, other := 700, bonuses := 1200 } : TaxPayments).balance 5000 = 3000 := by decide +kernel

/-- Cl. IV body 3 a 4 zakona c. 386/2020 Sb.: vyssi strop uroku plati pro potreby obstarane do konce roku 2020. Mesicu
placeni je nejvyse dvanact. -/
theorem housing_limits :
    [2020, 2021].map legacyHousing = [true, false] ∧ [11, 12, 13].map (mortgageCap ·) = [137500, 150000, 150000] := by
  decide +kernel

/-- § 5 odst. 3 a § 34 odst. 1: starsi ztrata snizi jen zaklad z § 7 az 10, mzdu nikdy. -/
theorem prior_loss_example :
    let t (losses : List PriorLoss) : Taxpayer :=
      { employment := 300000, rent := { income := 100000, mode := .actual }, priorLosses := losses }
    let one : PriorLoss := ⟨2024, 60000, 60000, false⟩
    let both := [one, ⟨2025, 90000, 90000, false⟩]
    [t [one], t both].map (baseAfterLoss ·) = [340000, 300000] ∧
    (lossUses p2026 (t both)).map (·.used) = [60000, 40000] := by decide +kernel

end CzLaw.Zdp.Dpfo
