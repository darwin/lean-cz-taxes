import CzLaw.Zdp.PausalniRezim.Model
import CzLaw.SocialniPojistne.Osvc.Theorems

/-!
# CzLaw.Zdp.PausalniRezim.Theorems — vlastnosti pausalniho rezimu

Vety o trech pasmech pouzivaji pravidla od roku 2023.
Cast o roce 2026 overuje pausalni zalohy zverejnene Financni spravou, jejich snizeni od cervence
2026, rocni castky pasem a srovnani se dvema zpusoby bezneho zdaneni z `examples/`.
-/

namespace CzLaw.Zdp.PausalniRezim

open CzLaw.Zdp.Dpfo (Params Taxpayer SelfEmployed ExpenseMode p2020 p2021 p2022 p2023 p2026 p2027 cashAfterPremiums otherTaxableIncome)
open CzLaw.ZdravotniPojistne.Osvc (tradeFlat tradeActual)

/-! ## Rozhodne prijmy a pasma -/

/-- Kdo ma aspon 75 % prijmu s vydaji 80 %, ma je i mezi prijmy s vydaji 80 % nebo 60 %. -/
private theorem mostly_craft {s : SelfEmployed} (h : 0 ≤ s.trade) (c : mostly s s.craft = true) :
    mostly s (s.craft + s.trade) = true := by
  simp only [mostly, decide_eq_true_eq] at c ⊢
  grind

/-- § 2a odst. 5: vyssi pasmo nema nizsi rozhodne prijmy. -/
theorem incomeLimit_mono (s : SelfEmployed) (h : 0 ≤ s.trade) :
    incomeLimit s .first ≤ incomeLimit s .second ∧ incomeLimit s .second ≤ incomeLimit s .third := by
  have craft := mostly_craft h
  cases hc : mostly s s.craft <;> cases ht : mostly s (s.craft + s.trade) <;>
    simp_all [incomeLimit, show ¬ p2026.period.year < 2023 by decide, firstBandLimit, firstBandFlatRateLimit, firstBandCraftLimit, secondBandLimit,
      secondBandFlatRateLimit, thirdBandLimit]

/-- Kdo nepresahl rozhodne prijmy pasma, nepresahl ani rozhodne prijmy kazdeho vyssiho pasma. -/
theorem withinBand_mono {s : SelfEmployed} (h : 0 ≤ s.trade) {b b' : Band} (hb : b.number ≤ b'.number)
    (w : withinBand s b = true) : withinBand s b' = true := by
  have limits := incomeLimit_mono s h
  have bound : incomeLimit s b ≤ incomeLimit s b' := by
    cases b <;> cases b' <;> simp_all [Band.number] <;> omega
  exact decide_eq_true (Rat.le_trans (of_decide_eq_true w) (Rat.intCast_le_intCast.mpr bound))

/-- **Remeslnikovi jsou pristupna vsechna pasma az do 2 000 000 Kc.** Tvori-li aspon 75 % prijmu
ze samostatne cinnosti prijmy s vydaji 80 %, maji vsechna tri pasma stejne rozhodne prijmy.
Nejlevnejsi prvni pasmo je mu tak pristupne vzdy, kdyz je pristupne nektere pasmo. -/
theorem craft_limits (s : SelfEmployed) (h : 0 ≤ s.trade) (c : mostly s s.craft = true) :
    Band.all.map (incomeLimit s) = [2000000, 2000000, 2000000] := by
  simp [Band.all, incomeLimit, show ¬ p2026.period.year < 2023 by decide, c, mostly_craft h c, firstBandCraftLimit, secondBandFlatRateLimit,
    thirdBandLimit]

/-! ## Pausalni dan -/

/-- § 7a odst. 1 pism. a) bod 1: bez oznameni urcuje dan zvolene pasmo, jehoz limit poplatnik splnil. -/
theorem flatTaxBand_chosen {t : Taxpayer} {b : Band} (h : onlyMinorOtherIncome t = true)
    (w : withinBand (activityForBands t) b = true) : flatTaxBand t b = some b := by
  simp [flatTaxBand, incomeBand, h, w]

/-- § 7a odst. 1 pism. a) a odst. 6: dan muze urcit jen zvolene nebo oznamene pasmo, jehoz
rozhodne prijmy poplatnik nepresahl. -/
theorem flatTaxBand_spec {t : Taxpayer} {chosen b : Band} {notified : Option Band}
    (h : flatTaxBand t chosen notified = some b) :
    (notified = some b ∨ b = chosen) ∧ withinBand (activityForBands t) b = true := by
  unfold flatTaxBand at h
  split at h
  · have mem := List.mem_of_find?_eq_some h
    exact ⟨by simpa using mem, List.find?_some (p := fun b => withinBand (activityForBands t) b p2026) h⟩
  · contradiction

/-- § 7a odst. 1 pism. b): s prijmy ze zamestnani zahrnovanymi do zakladu dane neni dan rovna
pausalni dani v zadnem pasmu. -/
theorem flatTaxBand_employment {t : Taxpayer} (h : 0 < t.employment) (b : Band) (notified : Option Band := none) :
    flatTaxBand t b notified = none := by
  have : pos t.employment ≠ 0 := by simp only [pos]; omega
  simp [flatTaxBand, onlyMinorOtherIncome, this]

/-- § 7a odst. 1 pism. b): financovani nesnizi hrube uroky pro limit ani pri nulovem zakladu § 8. -/
theorem loan_interest_threshold :
    let lender (i : Int) : Taxpayer := { capital := { loans := [⟨i, i⟩] } }
    flatTaxBand (lender 50000) .first = some .first ∧
      flatTaxBand (lender 50001) .first = none ∧ CzLaw.Zdp.Dpfo.partial8 (lender 50001) = 0 := by
  decide +kernel

/-- § 2a odst. 5 a 7: jedna koruna uroku na podnikatelskem uctu muze zmenit pasmo. -/
theorem business_interest_band_boundary :
    let t : Taxpayer := { selfEmployed := { trade := 1500000 }, capital := { businessInterest := 1 } }
    onlyMinorOtherIncome t = true ∧ flatTaxBand t .first = none ∧ flatTaxBand t .second = some .second := by
  decide +kernel

/-- **Pausalni dan a pojistne nezavisi na vydajich.** Zpusob uplatneni vydaju ani jejich vyse
vysledek pausalniho rezimu nemeni. -/
theorem compute_expenses (p : Params) [p.Enacted] (b : Band) (m : Nat) (t : Taxpayer) (mode : ExpenseMode) (e : Int)
    (notified : Option Band := none) :
    compute p b m { t with selfEmployed := { t.selfEmployed with mode, actualExpenses := e } } notified =
      compute p b m t notified := rfl

/-! ## Zalohy a vyporadani -/

private theorem pension_advances (p : Params) [p.Enacted] (b : Band) (m : Nat) :
    SocialniPojistne.Osvc.flatPremium p b m ≤ (min m 12 : Nat) * SocialniPojistne.Osvc.flatAdvance p b ∧
    (0 < m → (min m 12 : Nat) * SocialniPojistne.Osvc.flatAdvance p b <
      SocialniPojistne.Osvc.flatPremium p b m + (min m 12 : Nat)) := by
  have key : percent SocialniPojistne.Osvc.ratePct (SocialniPojistne.Osvc.flatPremiumBase p b m : Rat) =
      ((min m 12 : Nat) : Rat) * percent SocialniPojistne.Osvc.ratePct (SocialniPojistne.Osvc.flatMonthlyBase p b : Rat) := by
    simp only [SocialniPojistne.Osvc.flatPremiumBase, percent, Rat.intCast_mul, Rat.intCast_natCast]
    grind
  simp only [SocialniPojistne.Osvc.flatPremium, SocialniPojistne.Osvc.flatAdvance,
    SocialniPojistne.Osvc.advanceFor, key]
  exact ⟨ceil_nsmul_le _ _, fun hm => nsmul_ceil_lt (by omega) _⟩

private theorem health_advances (p : Params) [p.Enacted] (b : Band) (m : Nat) :
    ZdravotniPojistne.Osvc.flatPremium p b m ≤ (min m 12 : Nat) * ZdravotniPojistne.Osvc.flatAdvance p b ∧
    (0 < m → (min m 12 : Nat) * ZdravotniPojistne.Osvc.flatAdvance p b <
      ZdravotniPojistne.Osvc.flatPremium p b m + (min m 12 : Nat)) := by
  have key : percent ZdravotniPojistne.Osvc.ratePct (ZdravotniPojistne.Osvc.flatPremiumBase p b m) =
      ((min m 12 : Nat) : Rat) * percent ZdravotniPojistne.Osvc.ratePct
        (ZdravotniPojistne.Osvc.flatBase p b / ZdravotniPojistne.Osvc.advanceParts) := by
    simp only [ZdravotniPojistne.Osvc.flatPremiumBase, ZdravotniPojistne.Osvc.advanceParts, percent]
    grind
  simp only [ZdravotniPojistne.Osvc.flatPremium, ZdravotniPojistne.Osvc.flatAdvance, key]
  exact ⟨ceil_nsmul_le _ _, fun hm => nsmul_ceil_lt (by omega) _⟩

/-- **Uhrn predepsanych zaloh tehoz pasma pokryje rocni castku modelu.** Pausalni dan se rovna
souctu zaloh na dan. Model zaokrouhli obe pojistna nahoru jednou z rocniho zakladu a zalohy
kazdy mesic. Rozdil v absolutni hodnote je mensi nez 2 Kc za kazdy mesic v rezimu. -/
theorem settlement_bounds (p : Params) [p.Enacted] (b : Band) {m : Nat} (hm : 0 < m) :
    settlement (annualAmount p b m) (advancesTotal p b m) ≤ 0 ∧
    -(2 * (min m 12 : Nat) : Int) < settlement (annualAmount p b m) (advancesTotal p b m) := by
  obtain ⟨s1, s2⟩ := pension_advances p b m
  obtain ⟨h1, h2⟩ := health_advances p b m
  have s2 := s2 hm
  have h2 := h2 hm
  simp only [settlement, annualAmount, advancesTotal, flatAdvance, flatTax, Int.mul_add]
  omega

/-! ## Rok 2026: pausalni zalohy -/

/-- **Pausalni zalohy roku 2026 souhlasi s Financni spravou:** 9 162 Kc v prvnim, 16 745 Kc ve
druhem a 27 139 Kc ve tretim pasmu. Zaloha na dan, na duchodove a na zdravotni pojisteni cini
100 + 5 756 + 3 306, 4 963 + 8 191 + 3 591 a 9 320 + 12 527 + 5 292 Kc. Mesicni vymerovaci zaklad
duchodoveho pojisteni je v prvnim pasmu 19 710 Kc, tedy 17 139 Kc zvysenych o 15 %. -/
theorem flat_advances_2026 :
    Band.all.map (flatAdvance p2026) = [9162, 16745, 27139] ∧
    Band.all.map taxAdvance = [100, 4963, 9320] ∧
    Band.all.map (SocialniPojistne.Osvc.flatAdvance p2026) = [5756, 8191, 12527] ∧
    Band.all.map (ZdravotniPojistne.Osvc.flatAdvance p2026) = [3306, 3591, 5292] ∧
    Band.all.map (SocialniPojistne.Osvc.flatMonthlyBase p2026) = [19710, 28050, 42900] := by
  decide +kernel

/-- **Snizeni zalohy prvniho pasma od cervence 2026 souhlasi s Financni spravou.** Podle zneni
do 30. 6. 2026 vychazel mesicni vymerovaci zaklad duchodoveho pojisteni prvniho pasma ze 40 %
prumerne mzdy: 19 587 Kc zvysenych o 15 % je 22 526 Kc, zaloha 6 578 Kc a pausalni zaloha 9 984 Kc.
Zakon c. 90/2026 Sb. ji se zpetnou ucinnosti od 1. 1. 2026 snizil na 9 162 Kc, tedy o 822 Kc.
Kdo zaplatil sest zaloh v puvodni vysi, ma preplatek 4 932 Kc. O nej muze snizit zalohu splatnou
20. 7. 2026 a zaplatit jen 4 230 Kc. -/
theorem first_band_reduction_2026 :
    SocialniPojistne.Osvc.firstBandMonthlyBase (SocialniPojistne.Osvc.mainMinimumBaseBeforeAmendment p2026) = 22526 ∧
    flatAdvance p2026 .first + SocialniPojistne.Osvc.flatAdvanceOverpaid p2026 = 9984 ∧
    SocialniPojistne.Osvc.flatAdvanceOverpaid p2026 = 822 ∧
    6 * SocialniPojistne.Osvc.flatAdvanceOverpaid p2026 = 4932 ∧
    flatAdvance p2026 .first - 6 * SocialniPojistne.Osvc.flatAdvanceOverpaid p2026 = 4230 := by
  decide +kernel

/-! ## Rok 2026: rocni castky -/

/-- **Rocni castky pasem za cely rok 2026.** Pausalni dan cini 1 200, 59 556 a 111 840 Kc. Duchodove
pojistne z dvanactinasobku mesicniho zakladu cini 69 064, 98 288 a 150 322 Kc, zdravotni pojistne
39 664, 43 092 a 63 504 Kc. Dan a obe pojistna dohromady cini 109 928, 200 936 a 325 666 Kc. -/
theorem annual_amounts_2026 :
    Band.all.map (flatTax · 12) = [1200, 59556, 111840] ∧
    Band.all.map (SocialniPojistne.Osvc.flatPremium p2026 · 12) = [69064, 98288, 150322] ∧
    Band.all.map (ZdravotniPojistne.Osvc.flatPremium p2026 · 12) = [39664, 43092, 63504] ∧
    Band.all.map (annualAmount p2026 · 12) = [109928, 200936, 325666] := by
  decide +kernel

/-- **Dvanact predepsanych zaloh prevysi rocni castku modelu o 16, 4 a 2 Kc.** V prvnim pasmu da dvanact
zaloh 109 944 Kc. Duchodova i zdravotni cast zalohy se zaokrouhluje nahoru kazdy mesic a kazda
z nich prevysi rocni pojistne o 8 Kc. Ve druhem a tretim pasmu vychazi zdravotni zaloha presne
a rozdil tvori jen duchodova cast. -/
theorem annual_overpayment_2026 :
    Band.all.map (advancesTotal p2026 · 12) = [109944, 200940, 325668] ∧
    Band.all.map (fun b => settlement (annualAmount p2026 b 12) (advancesTotal p2026 b 12)) = [-16, -4, -2] := by
  decide +kernel

/-! ## Rok 2026: pripustna pasma -/

/-- **U ostatni zivnosti konci prvni pasmo na 1 500 000 Kc.** Zivnostnik s vydaji 60 % ma dan
rovnou pausalni dani prvniho pasma az do prijmu 1 500 000 Kc. O korunu vyssi prijem prvni pasmo
vylouci. Po oznameni o jine vysi pausalni dane plati druhe pasmo a rocni castka stoupne ze 109 928
na 200 936 Kc, tedy o 91 008 Kc. -/
theorem first_band_cliff_2026 :
    admissibleBands { trade := 1500000 } = [.first, .second, .third] ∧
    admissibleBands { trade := 1500001 } = [.second, .third] ∧
    flatTaxBand { selfEmployed := { trade := 1500001 } } .first = none ∧
    flatTaxBand { selfEmployed := { trade := 1500001 } } .first (some .second) = some .second ∧
    annualAmount p2026 .second 12 - annualAmount p2026 .first 12 = 91008 := by
  decide +kernel

/-- **Podil 75 % rozhoduje u prijmu 2 000 000 Kc o prvnim pasmu.** S remeslnou zivnosti 1 500 000 Kc
a jinymi prijmy ze samostatne cinnosti 500 000 Kc cini podil prijmu s vydaji 80 % presne 75 %
a pristupna jsou vsechna pasma. Presune-li se koruna z remesla do jinych prijmu, zbude jen treti
pasmo. Jine prijmy, napr. autorske s vydaji 40 %, maji v prvnim pasmu hranici 1 000 000 Kc. -/
theorem craft_share_threshold_2026 :
    admissibleBands { craft := 1500000, other := 500000 } = [.first, .second, .third] ∧
    admissibleBands { craft := 1499999, other := 500001 } = [.third] ∧
    admissibleBands { other := 1000000 } = [.first, .second, .third] ∧
    admissibleBands { other := 1000001 } = [.second, .third] := by
  decide +kernel

/-! ## Synteticke varianty z `examples/varianty.json` -/

/-- **Pro zivnost z `examples/` vychazi nejlepe pausalni dan.** Pri prijmech 1 500 000 Kc a platbach
1 000 000 Kc zbude po dani a pojistnem s vydaji pausalem 303 980 Kc, se skutecnymi vydaji 335 876 Kc
a v prvnim pasmu pausalniho rezimu 390 072 Kc. Proti skutecnym vydajum usetri pausalni rezim
54 196 Kc, proti vydajum pausalem 86 092 Kc. -/
theorem three_variants_cash_2026 :
    (compute p2026 .first 12 tradeFlat).amounts.map (cash ⟨1500000, 1000000⟩) = some 390072 ∧
    cashAfterPremiums p2026 tradeFlat ⟨1500000, 1000000⟩
      [ZdravotniPojistne.Osvc.premium p2026 12 tradeFlat,
        SocialniPojistne.Osvc.premium p2026 .main 12 tradeFlat] = 303980 ∧
    cashAfterPremiums p2026 tradeActual ⟨1500000, 1000000⟩
      [ZdravotniPojistne.Osvc.premium p2026 12 tradeActual,
        SocialniPojistne.Osvc.premium p2026 .main 12 tradeActual] = 335876 := by
  decide +kernel

/-- § 3a odst. 7 zakona c. 592/1992 Sb.: pocet mesicu pro duchodove ani vyse zaplacenych zaloh
nezmeni zdravotni pojistne v prehledu po nesplneni § 7a. -/
theorem ordinaryAfterFlat_health (p : Params) [p.Enacted] (t : Taxpayer) (a : SocialniPojistne.Osvc.Activity)
    (m d : Nat) (paid : Option PaidAdvances) :
    (ordinaryAfterFlat p t a m d paid).health = ZdravotniPojistne.Osvc.compute p 12 t := rfl

/-! ## Rozhodne prijmy po letech -/

/-- § 2a odst. 5: v letech 2021 a 2022 plati pro kazdou cinnost jedina hranice 1 000 000 Kc. Od roku 2023 ma prvni pasmo
hranici podle cinnosti (jina, ostatni zivnost, remeslo) a pribylo druhe a treti. V roce 2020 rezim nebyl.
Hranice sama do pasma jeste patri, koruna navic uz ne. -/
theorem band_limits_by_year :
    let activities : List SelfEmployed := [{ other := 1 }, { trade := 1 }, { craft := 1 }]
    let limits (p : Params) (b : Band) := activities.map fun s =>
      let limit := incomeLimit s b p
      let income (amount : Int) : SelfEmployed := { other := s.other * amount, trade := s.trade * amount, craft := s.craft * amount }
      if withinBand (income limit) b p && !withinBand (income (limit + 1)) b p then limit else 0
    [p2020, p2021, p2022, p2023, p2026].map (limits · .first) =
      [[0, 0, 0], [1000000, 1000000, 1000000], [1000000, 1000000, 1000000],
       [1000000, 1500000, 2000000], [1000000, 1500000, 2000000]] ∧
    [p2020, p2021, p2022, p2023, p2026].map (limits · .second) =
      [[0, 0, 0], [0, 0, 0], [0, 0, 0], [1500000, 2000000, 2000000], [1500000, 2000000, 2000000]] ∧
    [p2020, p2021, p2022, p2023, p2026].map (limits · .third) =
      [[0, 0, 0], [0, 0, 0], [0, 0, 0], [2000000, 2000000, 2000000], [2000000, 2000000, 2000000]] := by decide +kernel

/-! ## Podminky pausalni dane -/

/-- § 7a odst. 1: duvod chybi prave tehdy, kdyz je dan rovna pausalni dani nektereho pasma. -/
theorem failed_conditions_empty (t : Taxpayer) (chosen : Band) (notified : Option Band) (p : Params) :
    failedConditions t chosen notified p = [] ↔ (flatTaxBand t chosen notified p).isSome = true := by
  unfold failedConditions flatTaxBand onlyMinorOtherIncome
  have e : (0 < pos t.employment) ↔ ¬ pos t.employment = 0 := by unfold pos; omega
  have o : ((minorLimit p : Rat) < otherTaxableIncome t p - t.capital.businessInterest) ↔
      ¬ (otherTaxableIncome t p - t.capital.businessInterest ≤ (minorLimit p : Rat)) := Rat.not_le.symm
  cases h : incomeBand t chosen notified p <;> by_cases h1 : pos t.employment = 0 <;>
    by_cases h2 : otherTaxableIncome t p - t.capital.businessInterest ≤ (minorLimit p : Rat) <;>
    simp [e, o, h1, h2]

/-- Duvody se uvadeji vsechny najednou. Drobne prijmy smeji dosahnout presne 50 000 Kc, v letech 2021 a 2022 jen 15 000 Kc,
a urok z podnikatelskeho uctu se do nich nepocita. Stacila by jedina koruna mzdy. -/
theorem failed_conditions_examples :
    let reasons (p : Params) (trade employment rent interest : Int) :=
      failedConditions { selfEmployed := { trade }, employment, rent := { income := rent }, capital := { businessInterest := interest } }
        .first none p
    [reasons p2026 1000000 0 50000 0, reasons p2026 1000000 0 50000 60000, reasons p2026 1500000 0 50000 1,
     reasons p2026 1000000 1 0 0, reasons p2026 1000000 (-1) 0 0, reasons p2026 1000000 0 50001 0, reasons p2026 1500001 1 50001 0,
     reasons p2022 1000000 0 15000 0, reasons p2022 1000000 0 15001 0] =
      [[], [], [.bandIncome], [.employment], [], [.otherIncome], [.bandIncome, .employment, .otherIncome], [], [.otherIncome]] := by
  decide +kernel

/-! ## Prirazka -/

/-- § 16ab odst. 4 az 6: prirazka nejdriv snizi danovy bonus a teprve zbytkem zvysi dan. Celkem se projevi prave jednou. -/
theorem surcharge_applied_once (p : Params) (t : Taxpayer) (separate : Option Int) (r : Dpfo.Result) (surcharge : Int)
    (hs : 0 ≤ surcharge) (hb : 0 ≤ r.annualBonus) :
    let q := withSurcharge p t separate r surcharge
    q.annualNet = q.taxDue - q.annualBonus ∧ q.taxComputed - q.annualBonus = r.taxComputed - r.annualBonus + surcharge ∧
    0 ≤ q.annualBonus ∧ q.annualBonus ≤ r.annualBonus ∧ r.taxComputed ≤ q.taxComputed ∧
    (q.annualBonus = 0 ∨ q.taxComputed = r.taxComputed) := by
  simp only [withSurcharge, true_and]; omega

/-- § 38b a § 16ab odst. 4: dan 150 Kc by se sama nepredepsala, zvysena o prirazku uz ano. Pri prijmech do 50 000 Kc se
nepredepise ani zvysena dan, ledaze byla srazena zaloha. -/
theorem surcharge_minimum_tax :
    let due (trade : Int) (withheld : Bool) (surcharge : Int) :=
      let t : Taxpayer := { selfEmployed := { trade }, withheld }
      let q := withSurcharge p2027 t none (Dpfo.compute p2027 t) surcharge
      (q.taxComputed, q.taxDue)
    [due 516500 false 0, due 516500 false 16800, due 50000 false 16800, due 50000 true 16800, due 50001 false 16800] =
      [(150, 0), (16950, 16950), (16800, 0), (16800, 16800), (16800, 16800)] := by decide +kernel

/-- § 38lk odst. 8: 1 400 Kc za kazdy mesic prihlaseni, nejvyse za dvanact. -/
theorem surcharge_by_months : [0, 1, 6, 12, 13].map surchargeTotal = [0, 1400, 8400, 16800, 16800] := by decide +kernel

/-! ## Vyporadani -/

/-- Doplatek kazdeho prijemce spolu s tim, co uz dostal, da presne rocni povinnost. -/
theorem balances_settle (a : PaidAdvances) (netTax pension health : Int) :
    let b := a.balances netTax pension health
    b.tax + (a.withheldTax - a.refundedTax) + a.otherTax + a.flatTax = netTax + a.paidBonuses ∧
    b.pension + a.otherPension + a.flatPension = pension ∧ b.health + a.otherHealth + a.flatHealth = health := by
  simp only [PaidAdvances.balances, Dpfo.TaxPayments.balance]; omega

/-- Neuspesny pausalni rezim: srazena dan rusi vyjimku pro dan do 200 Kc (§ 38b), prirazka se k dani jen pricte
a zaplacene castky se odectou od vsech tri povinnosti. -/
theorem settle_after_flat_example :
    let t : Taxpayer := { selfEmployed := { trade := 516500 } }
    let paid (withheldTax : Int) : PaidAdvances := { flatTax := 1200, flatPension := 69072, flatHealth := 39672, withheldTax }
    let outcome (r : OrdinaryReturn) := (r.tax.taxDue, r.balances.map fun b => (b.tax, b.pension, b.health))
    outcome (ordinaryAfterFlat p2026 t .main 12 12 (some (paid 0))) = (0, some (-1200, 60056 - 69072, 39664 - 39672)) ∧
    outcome (ordinaryAfterFlat p2026 t .main 12 12 (some (paid 1))) = (150, some (150 - 1201, 60056 - 69072, 39664 - 39672)) ∧
    outcome (ordinaryAfterFlat p2026 t .main 12 12) = (0, none) ∧
    liabilityWithSurcharge p2027 t 16800 = (Dpfo.taxForAdvances p2027 t).taxComputed + 16800 := by decide +kernel

end CzLaw.Zdp.PausalniRezim
