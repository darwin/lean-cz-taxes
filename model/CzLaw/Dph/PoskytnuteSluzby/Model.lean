import CzLaw.Dph.PrijateSluzby.Model

/-!
# CzLaw.Dph.PoskytnuteSluzby — vlastni sluzby s mistem plneni mimo tuzemsko

Osoba se sidlem v tuzemsku poskytne sluzbu zahranicnimu podnikateli nebo sluzbu, jejiz misto plneni urcuje
nemovitost ci akce v cizine. Ceskou dan neuctuje. Sluzba podle § 9 odst. 1 pro firmu registrovanou k dani v jinem
clenskem state patri do souhrnneho hlaseni a z neplatce dela identifikovanou osobu.
-/

namespace CzLaw.Dph.PoskytnuteSluzby

open Std.Time DanovyRad.Deadlines Tuzemsko MistoPlneni PrijateSluzby

/-- § 6i: postaveni identifikovane osoby zaklada sluzba podle § 9 odst. 1 s mistem plneni v jinem clenskem state,
i kdyz tam odberatel registrovany neni. -/
def identifies (rule : Rule) (customer : Customer) : Bool := rule == .recipient && general customer == .member

/-- § 102 odst. 1 pism. d) a odst. 3 pism. a): do souhrnneho hlaseni patri jen sluzba pro osobu registrovanou k dani
v jinem clenskem state.
-- MODEL: [vat.reported] sluzba osvobozena ve state odberatele do hlaseni nepatri. Osvobozeni doklada vstup. -/
def reported (rule : Rule) (customer : Customer) : Bool := rule == .recipient && customer == .registered

/-- § 24a odst. 3 a § 102 odst. 1 pism. d) a odst. 3 pism. a): prijatou uplatu predem vykaze platce, identifikovana
osoba az od roku 2025. Do te doby hlasila jen uskutecnenou sluzbu. -/
def declares (payer identified : Option PlainDate) (inReport : Bool) (d : PlainDate) : Bool :=
  active payer d || (inReport && d.year.toInt ≥ 2025 && active identified d)

/-- § 24a odst. 4: konce roku u sluzby delsi nez dvanact mesicu. Do konce roku 2024 jen u souhrnneho hlaseni. -/
def ownYearEnds (inReport : Bool) (start supply : PlainDate) (paid : List PlainDate) : List PlainDate :=
  (yearEnds start supply paid).filter fun d => inReport || d.year.toInt ≥ 2025

/-- § 24a a § 102: radek 21 a souhrnne hlaseni, nebo radek 26 platce.
-- MODEL: [vat.abroad] ostatni sluzby mimo tuzemsko uvadime platci vzdy. Od roku 2025 je § 24a odst. 1 pism. a) vaze
-- na prijata plneni s narokem na odpocet, dan se tim nemeni. -/
def ownScope (inReport : Bool) : Scope := if inReport then .reported else .abroad

/-- § 102 odst. 5 a 6: identifikovana osoba hlasi za mesic, platce s vyhradne temito sluzbami za sve zdanovaci obdobi.
Prechod na mesicni hlaseni po dodani zbozi resi `Zbozi.reportPeriod`. -/
def reportPeriod (r : Regime) (payer : Option PlainDate) (d : PlainDate) : Period :=
  containing d (active payer d && quarterlyAt r d)

/-- Radek souhrnneho hlaseni za jednoho odberatele. Podle pokynu k tiskopisu 25 5525 se opravny doklad zapocita
zaporne a soucet se zaokrouhli na cele koruny nahoru.
-- MODEL: [vat.report-count] pocet plneni je pocet dokladu odberateli v obdobi vcetne zaloh a oprav. -/
def reportTotal (rs : List Tuzemsko.Record) : Nat × Int :=
  (rs.length, Rat.ceil (rs.map fun (r : Tuzemsko.Record) => r.amount.base).sum)

/-- Sluzba v souhrnnem hlaseni ma vzdy misto plneni v jinem clenskem state. Neplatce se s ni stane identifikovanou
osobou a do obratu nevstoupi, at je dolozene misto jakekoli. -/
theorem reported_abroad (rule : Rule) (customer : Customer) (site : Territory) (h : reported rule customer = true) :
    identifies rule customer = true ∧ place rule customer site = .member ∧
      inTurnover (place rule customer site) = false := by
  simp only [reported, Bool.and_eq_true, beq_iff_eq] at h
  obtain ⟨rfl, rfl⟩ := h
  cases site <;> decide

/-- Kazda sluzba v souhrnnem hlaseni ma nekoho, kdo ji ohlasi, v den uplaty predem, konce roku i uskutecneni. -/
theorem always_reported (payer registered : Option PlainDate) (days : List PlainDate) (s : Service)
    (h : statusDay s ∈ days) :
    let start := identifiedFrom payer registered days
    ∀ e ∈ events (declares payer start true) s, liable payer start e.date = true := by
  intro start
  refine always_liable payer registered days _ s h ?_
  intro d hd
  simp only [declares, liable, Bool.true_and, Bool.or_eq_true, Bool.and_eq_true] at hd ⊢
  exact hd.imp id And.right

/-- Konzultace pro nemeckou firmu z 10. ledna se zalohou z 20. prosince. V lednu 2026 uz osoba ohlasila zalohu
v prosinci, o rok drive hlasi celou cenu az za leden. -/
theorem report_examples :
    [2024, 2025].map (fun y =>
      let s : Service := { date := dayOf (y + 1) 1 10, value := 100, advances := [{date := dayOf y 12 20, value := 40}] }
      let start := identifiedFrom none none [statusDay s]
      (events (declares none start true) s).map fun e => (ymd e.date, e.value)) =
    [[((2025, 1, 10), 100)], [((2025, 12, 20), 40), ((2026, 1, 10), 60)]] := by decide +kernel

/-- § 6i a § 102 odst. 1 pism. d): sluzba podle § 9 odst. 1 firme v jinem clenskem state z neplatce dela identifikovanou osobu,
do hlaseni patri jen pro firmu registrovanou k dani. -/
theorem identifies_examples :
    [(Rule.recipient, Customer.registered), (.recipient, .unregistered), (.recipient, .third), (.recipient, .consumer),
        (.property, .registered)].map (fun (rule, customer) => (identifies rule customer, reported rule customer)) =
      [(true, true), (true, false), (false, false), (false, false), (false, false)] ∧
    [true, false].map ownScope = [Scope.reported, .abroad] := by decide

/-- § 24a odst. 3 a § 102: uplatu predem hlasi identifikovana osoba az od roku 2025 a jen u sluzby do souhrnneho hlaseni, platce
vzdy. -/
theorem declares_examples :
    let since := some (dayOf 2024 3 1)
    [(none, since, true, dayOf 2024 12 20), (none, since, true, dayOf 2025 1 1), (none, since, false, dayOf 2025 1 1),
        (since, none, false, dayOf 2024 12 20)].map (fun (payer, identified, inReport, d) =>
      declares payer identified inReport d) = [false, true, false, true] ∧
    declares none none true (dayOf 2026 3 5) = false := by decide +kernel

/-- § 24a odst. 4: sluzba od cervna 2022 do brezna 2027 bez uplat. Konce let do roku 2024 se tykaji jen souhrnneho hlaseni. -/
theorem own_year_ends :
    [true, false].map (fun inReport =>
      (ownYearEnds inReport (dayOf 2022 6 1) (dayOf 2027 3 31) []).map (·.year.toInt)) =
      [[2022, 2023, 2024, 2025, 2026], [2025, 2026]] := by decide +kernel

/-- § 102 odst. 5 a 6: ctvrtletni souhrnne hlaseni ma jen platce, identifikovana osoba hlasi po mesicich. -/
theorem report_period_examples :
    let d := dayOf 2026 5 20
    [some (dayOf 2024 1 1), none].map (fun payer =>
      ymd (reportPeriod { year := 2026, quarterly := true } payer d).finish) = [(2026, 6, 30), (2026, 5, 31)] := by
  decide +kernel

/-- Pokyny k tiskopisu 25 5525: soucet za odberatele se zaokrouhli na cele koruny nahoru, opravny doklad se odecte. -/
theorem report_total_example :
    let record (base : Rat) : Tuzemsko.Record :=
      { date := dayOf 2026 5 20, rate := 0, amount := ⟨base, 0⟩, source := "", id := "", scope := .reported }
    reportTotal [record 100, record (1012 / 10), record (-50)] = (3, 152) := by decide +kernel

attribute [law_rule] identifies reported declares ownYearEnds ownScope reportPeriod reportTotal

end CzLaw.Dph.PoskytnuteSluzby
