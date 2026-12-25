import CzLaw.Dph.Tuzemsko.Periods

/-!
# CzLaw.Dph.Tuzemsko.Theorems — tuzemska DPH na prikladech

Sazby a zaokrouhleni, vznik platcovstvi, zalohy, odpocet, opravy, zdanovaci obdobi a radky priznani. Ktere zmeny vypoctu vety
odmitnou, overuje `tools/mutate_rules.py`.
-/

namespace CzLaw.Dph.Tuzemsko

open Std.Time DanovyRad.Deadlines Registrace

/-! ## Sazby, obrat a platcovstvi -/

/-- § 47 odst. 1: rozhoduje den povinnosti priznat dan. Posledni den roku 2023 plati jeste dve snizene sazby. -/
theorem rates_examples :
    rates (dayOf 2023 12 31) = [21, 15, 10] ∧ rates (dayOf 2024 1 1) = [21, 12] := by decide +kernel

/-- § 36 a § 37: z 1 210 Kc s dani je zaklad 1 000 Kc a dan 210 Kc, z 1 120 Kc pri snizene sazbe dan 120 Kc.
K cene bez dane se pricitaji vedlejsi vydaje a odecita sleva. -/
theorem price_examples :
    [price 21 true 1210 0 0, price 12 true 1120 0 0, price 21 false 1000 0 0, price 21 false 1000 200 100].map
      (fun x => (x.base, x.tax)) = [(1000, 210), (1000, 120), (1000, 210), (1100, 231)] := by decide +kernel

/-- § 146 odst. 3 danoveho radu: polovina se zaokrouhluje nahoru, u zaporne castky od nuly. -/
theorem rounded_examples : [(1 : Rat) / 2, 1 / 3, 0, -1 / 3, -1 / 2].map rounded = [1, 0, 0, 0, -1] := by
  decide +kernel

/-- § 4a odst. 1 a 3: do obratu nepatri prilezitostna plneni, osvobozena plneni mimo § 54 az 56a ani prodej majetku,
ktery neni obvyklou cinnosti. -/
theorem included_examples :
    [Kind.taxable, .exemptCredit, .exemptIncluded, .exemptOther, .occasional].map
      (fun kind => [false, true].map fun asset => included ⟨dayOf 2026 3 5, 1, kind, asset⟩) =
      [[true, false], [true, false], [true, false], [false, false], [false, false]] := by decide +kernel

/-- § 94 odst. 1: za duben 2024 do 15. kvetna. Od roku 2025 deset pracovnich dnu, z patku 10. ledna 2025 do 24. ledna a pres
Velikonoce 2026 od 27. brezna do 14. dubna. -/
theorem application_examples :
    [dayOf 2024 4 10, dayOf 2025 1 10, dayOf 2026 3 27].map (ymd ∘ application) =
      [(2024, 5, 15), (2025, 1, 24), (2026, 4, 14)] := by decide +kernel

/-- § 6 odst. 1 a 2 a § 94 odst. 1: obrat pres 2 000 000 Kc 27. brezna 2026. Bez volby je osoba platcem od ledna
2027, s volbou ve vcasne prihlasce dalsi den. Volba pred prekrocenim ani po 14. dubnu nestaci. -/
theorem election_2026 :
    [none, some (dayOf 2026 3 26), some (dayOf 2026 3 27), some (dayOf 2026 4 14), some (dayOf 2026 4 15)].map
      (fun election =>
        let s := status 2026 [⟨dayOf 2026 3 27, 2000001, .taxable, false⟩] none none election false
        (s.early, s.start.map ymd)) =
      [(false, some (2027, 1, 1)), (false, some (2027, 1, 1)), (true, some (2026, 3, 28)),
       (true, some (2026, 3, 28)), (false, some (2027, 1, 1))] := by decide +kernel

/-- § 6 odst. 1 a 2 pism. b). Obrat pres 2 536 500 Kc zalozi platcovstvi dalsi den. Dva prodeje mohou hranice prekrocit
postupne. Kdo se po prvnim prekroceni prihlasil vcas, pro toho uz druhe nic nemeni. -/
theorem start_2026 :
    let march := dayOf 2026 3 5
    let sold (rest : List (PlainDate × Rat)) (first : Rat) (earlyChoice : Bool) :=
      let turns : List Turn := ((march, first) :: rest).map fun (d, amount) => ⟨d, amount, .taxable, false⟩
      let s := status 2026 turns none none none false (earlyChoice := earlyChoice)
      [s.first, s.second, s.start].map (·.map ymd)
    let june := (dayOf 2026 6 1, (500000 : Rat))
    [sold [] 2536500 false, sold [] 2536501 false, sold [june] 2100000 false, sold [june] 2100000 true] =
      [[some (2026, 3, 5), none, some (2027, 1, 1)], [some (2026, 3, 5), none, some (2026, 3, 6)],
       [some (2026, 3, 5), some (2026, 6, 1), some (2026, 6, 2)], [some (2026, 3, 5), none, some (2026, 3, 6)]] := by
  decide +kernel

/-- § 6f odst. 1 a § 4a odst. 3: registrace rozhodnutim plati ode dne po oznameni a pozdejsi prekroceni uz povinnost
nezalozi. Prodej majetku mimo obvyklou cinnost se do obratu nepocita. -/
theorem decision_2026 :
    let start (unusualAsset : Bool) (decision : Option PlainDate) :=
      let s := status 2026 [⟨dayOf 2026 3 5, 3000000, .taxable, unusualAsset⟩] none decision none false
      [s.first, s.second, s.start].map (·.map ymd)
    start false (some (dayOf 2026 2 10)) = [none, none, some (2026, 2, 11)] ∧
      start true none = [none, none, none] := by decide +kernel

/-- § 6 odst. 3: pronajimatel s osvobozenym najmem. Kdyz limit prekrocil uz loni, stane se platcem den po prvnim plneni
s narokem na odpocet, sluzba do ciziny v den letosniho prekroceni staci. Samotny najem platcovstvi nezalozi. -/
theorem exempt_2026 :
    let rent : Turn := ⟨dayOf 2026 3 5, 3000000, .exemptIncluded, false⟩
    let last : Turn := ⟨dayOf 2025 11 10, 3000000, .taxable, false⟩
    let small : Turn := ⟨dayOf 2026 4 10, 100, .taxable, false⟩
    [status 2026 [last, small] none none none true, status 2026 [last, small] none none none false,
     status 2026 [rent] none none none false, status 2026 [rent, small] none none none false,
     status 2026 [rent] none none none false (outside := [dayOf 2026 3 5])].map (fun s => (s.start.map ymd, s.exempt)) =
      [(some (2026, 4, 11), false), (none, false), (none, true), (some (2026, 4, 11), false),
       (some (2026, 3, 6), false)] := by decide +kernel

/-- § 6 odst. 1 a 2 ve zneni od roku 2025 plati uz pro prekroceni v lednu 2025. Obrat roku 2024 se nepricita. -/
theorem start_2025 :
    let sold (amount : Rat) (earlyChoice : Bool) :=
      let s := status 2025 [⟨dayOf 2024 11 5, 1500000, .taxable, false⟩, ⟨dayOf 2025 1 10, amount, .taxable, false⟩]
        none none none false (earlyChoice := earlyChoice)
      (s.early, s.start.map ymd)
    [sold 600000 false, sold 2000001 false, sold 2000001 true, sold 2536501 false] =
      [(false, none), (false, some (2026, 1, 1)), (true, some (2025, 1, 11)), (false, some (2025, 1, 11))] := by decide +kernel

/-- § 6 odst. 1 a 2 do konce roku 2024: obrat za dvanact mesicu, platcem od prvniho dne druheho nasledujiciho mesice.
Drivejsi volba neexistovala. Sluzba do ciziny obrat nezvysi. -/
theorem start_2024 :
    let sale (d : PlainDate) (amount : Rat) (kind : Kind := .taxable) : Turn := ⟨d, amount, kind, false⟩
    [status 2024 [sale (dayOf 2023 11 10) 1500000, sale (dayOf 2024 2 20) 500001] none none none false
       (earlyChoice := true),
     status 2024 [sale (dayOf 2023 2 10) 1500000, sale (dayOf 2024 2 20) 500001] none none none false,
     status 2024 [sale (dayOf 2024 3 5) 2000000 .exemptIncluded] none none none false
       (outside := [dayOf 2024 2 5])].map (fun s => (s.early, s.start.map ymd)) =
      [(false, some (2024, 4, 1)), (false, none), (false, none)] := by decide +kernel

/-- § 37a odst. 2 pism. b) a odst. 3: preplatek se vraci od posledni zalohy jeji sazbou, vracena zaloha i s puvodnim
halerovym zbytkem. -/
theorem refund_examples :
    let advance (tax base : Rat) (rate : Int) : Posting := ⟨dayOf 2023 12 1, rate, ⟨base, tax⟩, "zaloha", none⟩
    let show' (xs : List Posting) := xs.map fun x => (x.rate, x.amount.base, x.amount.tax)
    let d := dayOf 2026 3 5
    show' (refund d false 82.64 [advance 17.36 82.64 21, advance 210 1000 21]) = [(21, -82.64, -17.36)] ∧
    show' (refund d false 182.64 [advance 17.36 82.64 21, advance 150 1000 15]) =
      [(21, -82.64, -17.36), (15, -100, -15)] ∧
    show' (refund d true 1 [advance 210 1000 21]) = [(21, -0.83, -0.17)] ∧
    show' (refund d true 1215 [advance 210 1000 21, advance 210 1000 21]) =
      [(21, -1000, -210), (21, -4.13, -0.87)] := by decide +kernel

/-- § 37a odst. 1 a 2: doplatek 210 Kc s dani po zaloze 1 000 Kc, uplne zaplacena cena s nulovym vyuctovanim a
preplatek 121 Kc. -/
theorem settle_examples :
    let advance (tax base : Rat) : Posting := ⟨dayOf 2026 2 1, 21, ⟨base, tax⟩, "zaloha", none⟩
    let show' (xs : List Posting) := xs.map fun x => (x.source, x.amount.base, x.amount.tax)
    let settled (gross : Bool) (value : Rat) := show' (settle (dayOf 2026 3 5) 21 gross value [advance 210 1000])
    settled true 1331 = [("vyuctovani", 100, 21)] ∧ settled false 1100 = [("vyuctovani", 100, 21)] ∧
      settled true 1210 = [("vyuctovani", 0, 0)] ∧ settled true 1089 = [("preplatek", -100, -21)] ∧
      settled false 900 = [("preplatek", -100, -21)] := by decide +kernel

/-- § 106 odst. 8: v den, ke kteremu je registrace zrusena, je osoba jeste platcem, dalsi den uz ne. -/
theorem standing_examples :
    let start := some (dayOf 2024 1 1)
    [dayOf 2026 6 30, dayOf 2026 7 1].map (fun d => (standing start (some (dayOf 2026 6 30)) d).map ymd) =
      [some (2024, 1, 1), none] := by decide +kernel

/-- § 20a odst. 1 az 3 a § 36 odst. 2: dan vznika jen z urcite uplaty, kterou platce prijal pred plnenim, a pocita se z
prijate castky shora. Uplaty radime podle dne, v jednom dni v poradi zadani. -/
theorem advances_examples :
    let pay (d : PlainDate) (number : String) (certain : Bool) : Payment := ⟨d, 1210, certain, 21, some number⟩
    let paid := [pay (dayOf 2026 4 30) "C" true, pay (dayOf 2026 2 1) "A" true, pay (dayOf 2026 2 1) "B" true,
      pay (dayOf 2026 5 1) "plneni" true, pay (dayOf 2026 1 31) "neplatce" true, pay (dayOf 2026 3 1) "neurcita" false]
    (advances (some (dayOf 2026 2 1)) (dayOf 2026 5 1) paid).map (fun x => (x.number, x.amount.base, x.amount.tax)) =
      [(some "A", 1000, 210), (some "B", 1000, 210), (some "C", 1000, 210)] := by decide +kernel

/-- § 76 odst. 2 a § 101: radky se zaokrouhluji zvlast, kraceny odpocet se nasobi koeficientem a pricte se vyporadani z
radku 53 a 60. Bez dane na vystupu vyjde nadmerny odpocet. -/
theorem balance_examples :
    let record (rate : Int) (tax : Rat) (input reduced : Bool) : Record :=
      { date := dayOf 2026 3 5, rate, amount := ⟨1000, tax⟩, source := "", id := "", input, reduced }
    let inputs := [record 21 (1004 / 10) true false, record 21 (505 / 10) true true]
    let show' (b : Balance) := ([b.output, b.full, b.reducible, b.reduced, b.deducted], b.own, b.excess)
    show' (balance (record 21 210 false false :: record 12 (124 / 10) false false :: inputs) 60 7) =
      ([222, 100, 51, 31, 138], 84, 0) ∧
    show' (balance inputs 60 7) = ([0, 100, 51, 31, 138], 0, 138) := by decide +kernel

/-- § 2a odst. 1 pism. a) bod 3 zakona o danich z prijmu: pausalni rezim nema osoba, ktera se nejpozdeji 31. prosince stala
platcem, ani ta, ktere uz vznikla registracni povinnost. -/
theorem flat_allowed_examples :
    let sale : Turn := ⟨dayOf 2026 3 5, 2100000, .taxable, false⟩
    [status 2026 [] none none none false, status 2026 [] none (some (dayOf 2026 12 31)) none false,
     status 2026 [] none (some (dayOf 2026 12 30)) none false, status 2026 [sale] none none none false].map
      (flatAllowed · 2026) = [true, true, false, false] := by decide +kernel

/-! ## Zdanovaci obdobi, odpocet, opravy a radky priznani -/

/-- § 99 a § 99a odst. 4: ctvrtleti plati do konce ctvrtleti, ve kterem se platce stal nespolehlivym. Mesicni platce
mesicnim zustava. -/
theorem quarterly_examples :
    let unreliable : Regime := { year := 2026, quarterly := true, unreliable := some (dayOf 2026 2 10) }
    [dayOf 2026 1 1, dayOf 2026 3 31, dayOf 2026 4 1].map (quarterlyAt unreliable) = [true, true, false] ∧
      quarterlyAt { year := 2026, quarterly := true } (dayOf 2026 12 31) = true ∧
      quarterlyAt { year := 2026 } (dayOf 2026 1 1) = false := by decide +kernel

/-- § 99 a § 99a: ctyri ctvrtleti, po nespolehlivosti v unoru jedno ctvrtleti a devet mesicu. Platcovstvi od
2. cervna do 15. srpna zahrne zbytek cervna, cervenec a cely srpen. -/
theorem periods_examples :
    let show' (r : Regime) (start : Option PlainDate) := (periods r start).map fun p => (ymd p.start, ymd p.finish)
    let old := some (dayOf 2024 1 1)
    show' { year := 2026, quarterly := true } old =
      [((2026, 1, 1), 2026, 3, 31), ((2026, 4, 1), 2026, 6, 30), ((2026, 7, 1), 2026, 9, 30),
       ((2026, 10, 1), 2026, 12, 31)] ∧
    ((periods { year := 2026, quarterly := true, unreliable := some (dayOf 2026 2 10) } old).map (ymd ·.finish)) =
      [(2026, 3, 31), (2026, 4, 30), (2026, 5, 31), (2026, 6, 30), (2026, 7, 31), (2026, 8, 31), (2026, 9, 30),
       (2026, 10, 31), (2026, 11, 30), (2026, 12, 31)] ∧
    show' { year := 2026, ended := some (dayOf 2026 8 15) } (some (dayOf 2026 6 2)) =
      [((2026, 6, 2), 2026, 6, 30), ((2026, 7, 1), 2026, 7, 31), ((2026, 8, 1), 2026, 8, 31)] ∧
    show' { year := 2026 } none = [] := by decide +kernel

/-- § 136 odst. 4 danoveho radu: 25. duben 2026 je sobota, priznani za brezen se podava do pondeli 27. dubna. -/
theorem deadline_example :
    let d := deadline (containing (dayOf 2026 3 5) false)
    (ymd d.nominal, ymd d.last) = ((2026, 4, 25), 2026, 4, 27) := by decide +kernel

/-- § 99a odst. 1 az 3: obrat nejvyse 15 000 000 Kc, do roku 2024 10 000 000 Kc, a oznameni do konce ledna, ktery v
roce 2026 pripadne na pondeli 2. unora. Kdo mel ctvrtleti uz loni, zmenu neoznamuje. -/
theorem admissible_examples :
    let quarterly (year : Int) (turnover : Rat) : Regime := { year, quarterly := true, turnover, kept := true }
    let new (d : PlainDate) : Regime := { year := 2026, quarterly := true, notified := some d }
    let old := dayOf 2020 1 1
    [quarterly 2026 15000000, quarterly 2026 15000001, quarterly 2025 10000001, quarterly 2024 10000000,
      quarterly 2024 10000001].map (admissible · old) = [true, false, true, true, false] ∧
    [new (dayOf 2026 2 2), new (dayOf 2026 2 3), { year := 2026, quarterly := true }].map (admissible · old) =
      [true, false, false] := by decide +kernel

/-- § 99a odst. 1 pism. b) a c) a odst. 3: ctvrtleti nema nespolehlivy platce ani skupina. V roce registrace zvolit nejde a
v dalsim roce jen s vyjimkou spravce dane, zadost o ni plati za oznameni. Kdo ctvrtleti teprve voli, nesmi byt nespolehlivy
ani v den oznameni. Kdo ctvrtleti nechce, podminky neplni. -/
theorem admissible_status :
    let kept : Regime := { year := 2026, quarterly := true, kept := true }
    let old := dayOf 2020 1 1
    [{ kept with group := true }, { kept with unreliable := some (dayOf 2025 12 31) },
      { kept with unreliable := some (dayOf 2026 1 1) }].map (admissible · old) = [false, false, true] ∧
    [dayOf 2024 12 31, dayOf 2025 1 1, dayOf 2026 1 1].map (fun registered =>
      (admissible kept registered, admissible { kept with exception := true } registered)) =
      [(true, true), (false, true), (false, false)] ∧
    [none, some (dayOf 2026 1 12), some (dayOf 2026 1 20), some (dayOf 2026 1 21)].map (fun unreliable =>
      admissible { year := 2026, quarterly := true, notified := some (dayOf 2026 1 20), unreliable } old) =
      [true, false, false, true] ∧
    admissible { year := 2026, quarterly := true, exception := true } (dayOf 2025 6 1) = true ∧
    admissible { year := 2026, turnover := 20000000, group := true } (dayOf 2026 5 1) = true := by decide +kernel

/-- § 73 odst. 3: u naroku od roku 2025 do konce druheho nasledujiciho roku. U starsich tri roky od prvniho dne
mesice po zdanovacim obdobi, mesicnim nebo ctvrtletnim. -/
theorem claim_limit_examples :
    [(dayOf 2024 12 31, false), (dayOf 2024 5 10, false), (dayOf 2024 5 10, true), (dayOf 2025 1 1, false)].map
      (fun (d, quarter) => ymd (claimLimit d quarter)) =
      [(2028, 1, 3), (2027, 6, 1), (2027, 7, 1), (2027, 12, 31)] := by decide +kernel

/-- § 73 odst. 2 a 3: narok do konce roku 2027 jde uplatnit nejpozdeji v priznani za listopad 2027, u ctvrtletniho
platce za treti ctvrtleti. -/
theorem latest_period_examples :
    [false, true].map (fun quarter =>
      let p := latestPeriod (dayOf 2027 12 31) quarter
      (ymd p.start, ymd p.finish)) = [((2027, 11, 1), 2027, 11, 30), ((2027, 7, 1), 2027, 9, 30)] := by decide +kernel

/-- § 73 odst. 6: z dokladu s vyssi dani jen spravna dan, s nizsi jen dan z dokladu. Pred platcovstvim a bez naroku nic. -/
theorem entitlement_examples :
    let start := some (dayOf 2026 3 6)
    [entitlement start (dayOf 2026 3 6) true 210 250, entitlement start (dayOf 2026 3 6) true 210 200,
      entitlement start (dayOf 2026 3 5) true 210 210, entitlement start (dayOf 2026 3 6) false 210 210] =
      [210, 200, 0, 0] := by decide +kernel

/-- § 73 odst. 1 az 3: doklad nejpozdeji posledni den obdobi, priznani podane po konci obdobi a nejpozdeji v posledni den
lhuty. -/
theorem permitted_examples :
    let march := containing (dayOf 2026 3 5) false
    let limit := dayOf 2028 12 31
    [none, some (dayOf 2026 3 31), some (dayOf 2026 4 1)].map (permitted march limit · none) = [false, true, false] ∧
    [dayOf 2026 3 31, dayOf 2026 4 1, dayOf 2028 12 31, dayOf 2029 1 1].map
      (fun submitted => permitted march limit (some (dayOf 2026 3 5)) (some submitted)) = [false, true, true, false] ∧
    [dayOf 2026 3 31, dayOf 2026 4 1].map (permitted march · (some (dayOf 2026 3 5)) none) = [false, true] := by
  decide +kernel

/-- § 42 odst. 3 a 6, § 43 odst. 1 a § 74: chyba patri do puvodniho obdobi. Snizeni ceny prizna dodavatel podle dne, kdy
se snazil doklad dorucit, a odberatel podle dne, kdy se o nem dozvedel. Zvyseni podle dne zmeny a doruceni dokladu. -/
theorem correction_dates (original fact effort learned receipt : PlainDate) :
    correctionDates original fact effort learned receipt true false = (original, original) ∧
    correctionDates original fact effort learned receipt true true = (original, original) ∧
    correctionDates original fact effort learned receipt false true = (effort, learned) ∧
    correctionDates original fact effort learned receipt false false = (fact, receipt) := by simp [correctionDates]

/-- Dny opravy z `correction_dates` na prikladu. -/
theorem correction_dates_examples :
    let days := correctionDates (dayOf 2026 1 1) (dayOf 2026 2 1) (dayOf 2026 3 1) (dayOf 2026 4 1) (dayOf 2026 5 1)
    [days true true, days true false, days false true, days false false].map (fun (a, b) => (ymd a, ymd b)) =
      [((2026, 1, 1), 2026, 1, 1), ((2026, 1, 1), 2026, 1, 1), ((2026, 3, 1), 2026, 4, 1),
       ((2026, 2, 1), 2026, 5, 1)] := by decide +kernel

/-- § 42 odst. 8: u plneni do konce roku 2024 tri roky od konce obdobi, pozdeji do konce sedmeho nasledujiciho roku. -/
theorem price_limit_examples :
    [dayOf 2024 3 5, dayOf 2024 12 5, dayOf 2025 1 5].map (fun d => ymd (priceLimit (containing d false))) =
      [(2027, 4, 1), (2028, 1, 1), (2032, 12, 31)] := by decide +kernel

/-- § 141 odst. 1 danoveho radu a § 43 odst. 4: vyssi dan do konce mesice po zjisteni, nizsi do tri let od konce
puvodniho obdobi. Oba dny se posouvaji na pracovni den. -/
theorem error_limit_examples :
    let march := containing (dayOf 2026 3 5) false
    [errorLimit march (dayOf 2026 4 10) true, errorLimit march (dayOf 2026 4 10) false].map
      (fun d => (ymd d.nominal, ymd d.last)) = [((2026, 5, 31), 2026, 6, 1), ((2029, 4, 1), 2029, 4, 3)] := by
  decide +kernel

/-- § 73 odst. 6: vyssi odpocet az podle dne doruceni opraveneho dokladu, nizsi podle puvodniho dne. -/
theorem input_correction_day :
    [true, false].map (fun increase => ymd (inputCorrectionDay (dayOf 2026 1 5) (dayOf 2026 3 5) increase)) =
      [(2026, 3, 5), (2026, 1, 5)] := by decide +kernel

/-- § 42 odst. 5: patnact dnu ode dne zmeny ceny, ze soboty 4. dubna 2026 pres Velikonoce na utery 7. dubna. -/
theorem effort_limit_examples :
    [dayOf 2026 3 2, dayOf 2026 3 20].map (fun d => ymd (effortLimit d).last) = [(2026, 3, 17), (2026, 4, 7)] := by
  decide +kernel

/-- § 42 odst. 7: castecna sleva a zvyseni ceny sazbou puvodniho plneni. Uplne storno vrati i halerovy zbytek, ktery by
novy vypocet dane z 82,64 Kc nedal. -/
theorem correction_examples :
    let correct (value : Rat) (decrease : Bool) :=
      let x := correction 21 ⟨8264 / 100, 1736 / 100⟩ value decrease
      (x.base, x.tax)
    correct 10 false = (10, 21 / 10) ∧ correct 10 true = (-10, -21 / 10) ∧
      correct (8264 / 100) true = (-8264 / 100, -1736 / 100) ∧
      correct (8264 / 100) false = (8264 / 100, 1735 / 100) := by decide +kernel

/-- Radky priznani DPHDP3 vlastnich plneni pro zakladni a snizenou sazbu. -/
theorem output_line_examples :
    let lines (scope : Scope) := [21, 12].map fun rate =>
      line { date := dayOf 2026 3 5, rate, amount := ⟨0, 0⟩, source := "", id := "", scope }
    [Scope.domestic, .acquired, .member, .imported, .assumed, .foreign].map lines =
      [[1, 2], [3, 4], [5, 6], [7, 8], [10, 11], [12, 13]] ∧
    [Scope.shipped, .reported, .exported, .selected, .transferred, .abroad, .credited, .revision, .exempt].map lines =
      [[20, 20], [21, 21], [22, 22], [24, 24], [25, 25], [26, 26], [26, 26], [45, 45], [50, 50]] := by decide +kernel

/-- Radky odpoctu: 40 a 41 z dokladu tuzemskeho platce, 43 a 44 z dane, kterou priznal prijemce. -/
theorem input_line_examples :
    let lines (scope : Scope) := [21, 12].map fun rate =>
      line { date := dayOf 2026 3 5, rate, amount := ⟨0, 0⟩, source := "", id := "", scope, input := true }
    [Scope.domestic, .acquired, .member, .imported, .assumed, .foreign].map lines =
      [[40, 41], [43, 44], [43, 44], [43, 44], [43, 44], [43, 44]] := by decide +kernel

end CzLaw.Dph.Tuzemsko
