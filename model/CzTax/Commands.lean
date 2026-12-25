import CzTax.Format
import CzTax.Company
import CzTax.Remittance
import CzTax.Vat

/-! Samostatne prikazy pro pausalni zalohy, terminy, DPH a s.r.o. -/

namespace CzTax

open Lean CzLaw.Zdp.Dpfo

def advanceCommand (year band : String) (args : List String) : Except String String := do
  let y ← match year with
    | "2020" => pure WageYear.y2020
    | "2021" => pure WageYear.y2021
    | "2022" => pure WageYear.y2022
    | "2023" => pure WageYear.y2023
    | "2024" => pure .y2024
    | "2025" => pure .y2025
    | "2026" => pure .y2026
    | "2027" => pure .y2027
    | _ => throw s!"nepodporované období {year} pro paušální zálohu"
  let b ← match band with
    | "1" => pure CzLaw.Zdp.PausalniRezim.Band.first
    | "2" => pure .second
    | "3" => pure .third
    | _ => throw "pásmo musí být 1, 2 nebo 3"
  let registration ← match args with
    | [] => pure none
    | ["--eet-off", v] => match v.toNat? with
      | some amount => pure (some (amount : Int))
      | none => throw "příjmy předchozího roku musí být nezáporné celé Kč"
    | _ => throw "volba: --eet-off <rozhodne-prijmy-predchoziho-roku>"
  let r ← CzLaw.Zdp.PausalniRezim.monthlyByYear y b registration
  return s!"Paušální záloha {year}, pásmo {band} (Kč)\ndaň: {fmt r.tax}\ndůchodové: {fmt r.pension}\nzdravotní: {fmt r.health}\ncelkem: {fmt r.total}"

/-- Lhuty a dny splatnosti k roku vypoctu: oznameni pausalniho rezimu, zalohy behem roku, priznani, prehledy
a doplatky po jeho skonceni a zalohy na dan v dalsim zalohovem obdobi. -/
-- MODEL: [calendar.law] lhuty po skonceni roku pocitame podle zneni ucinneho v obdobi modelu.
def deadlinesCommand (data : Json) : Except String String := do
  let root ← inputObj "$" data ["rok", "odhad", "lhutaPriznani", "dalsiLhutaPriznani", "bezPriznani", "nesplneniPausalu",
    "podaniPrehleduDuchodove", "podaniPrehleduZdravotni"]
  let year := (← requiredAmount root "rok").toNat
  let p ← match root.fields.get? "odhad", Params.ofYear? year with
    | some estimate, _ => parseEstimate estimate year
    | none, some p => pure p
    | none, none => throw s!"nepodporované období {year} pro lhůty"
  let months := ((← optionalAmount root "lhutaPriznani").getD 3).toNat
  if !([3, 4, 6].contains months) then throw "$.lhutaPriznani musí být 3, 4 nebo 6 měsíců"
  let nextMonths := ((← optionalAmount root "dalsiLhutaPriznani").getD months).toNat
  if !([3, 4, 6].contains nextMonths) then throw "$.dalsiLhutaPriznani musí být 3, 4 nebo 6 měsíců"
  let y : Int := year
  let filing := CzLaw.DanovyRad.Deadlines.filingDeadline y months
  let noReturn ← flag root "bezPriznani"
  let failedFlat ← flag root "nesplneniPausalu"
  if y == 2020 && failedFlat then throw "nesplneniPausalu je dostupné od roku 2021"
  if noReturn && failedFlat then throw "nesplneniPausalu vyžaduje přiznání"
  let pensionReport := CzLaw.SocialniPojistne.Osvc.reportDeadline filing.last noReturn
  let healthReport := CzLaw.ZdravotniPojistne.Osvc.reportDeadline filing.last noReturn
  let filed (key : String) (deadline : CzLaw.DanovyRad.Deadlines.Deadline) : Except String Std.Time.PlainDate := do
    if (root.fields.get? key).isNone then return deadline.last
    let day ← requiredDate root key
    if day.year.toInt != y + 1 || deadline.last.toEpochDay.val < day.toEpochDay.val then
      throw s!"$.{key} musí být den roku {year + 1} nejpozději v poslední den lhůty {deadline.last}"
    return day
  let pensionFiled ← filed "podaniPrehleduDuchodove" pensionReport
  let healthFiled ← filed "podaniPrehleduZdravotni" healthReport
  let pensionEarliest := if failedFlat then some (CzLaw.SocialniPojistne.Osvc.failedFlatDay y filing.last pensionReport.last) else none
  let healthEarliest := if failedFlat then some (CzLaw.ZdravotniPojistne.Osvc.failedFlatDay y filing.last healthReport.last) else none
  let dates (day counted : Std.Time.PlainDate) :=
    [("podaniPrehledu", toJson (toString day)), ("rozhodnePodani", toJson (toString counted))]
  let monthly (rule : Name) (law : String) (due : Nat → CzLaw.DanovyRad.Deadlines.Deadline) : Json :=
    toJson ((List.range 12).map fun i => deadlineJson (due (i + 1)) rule law [("mesic", toJson (i + 1))])
  let filingLaw := "§ 136 odst. 1 a 2 daňového řádu"
  return (Json.mkObj <| (estimateJson p).toList.map (("odhad", ·)) ++ [
    ("rok", toJson year), ("lhutaPriznani", toJson months), ("dalsiLhutaPriznani", toJson nextMonths),
    ("oznameniPausalnihoRezimu", if y == 2020 then .null else deadlineJson (CzLaw.Zdp.PausalniRezim.notificationDeadline y)
      ``CzLaw.Zdp.PausalniRezim.notificationDeadline (if y < 2023 then "§ 38lc odst. 1" else "§ 38lc odst. 1 a § 38lda odst. 1")),
    ("oznameniPausalnihoRezimuDalsiRok", deadlineJson (CzLaw.Zdp.PausalniRezim.notificationDeadline (y + 1))
      ``CzLaw.Zdp.PausalniRezim.notificationDeadline (if y + 1 < 2023 then "§ 38lc odst. 1" else "§ 38lc odst. 1 a § 38lda odst. 1")),
    ("oznameniJineVyse", if y < 2023 then .null else deadlineJson (CzLaw.Zdp.PausalniRezim.otherAmountDeadline y)
      ``CzLaw.Zdp.PausalniRezim.otherAmountDeadline "§ 38ldb odst. 1"),
    ("vyporadaniPausalniDane", if y == 2020 then .null else deadlineJson (CzLaw.Zdp.PausalniRezim.settlementDeadline y)
      ``CzLaw.Zdp.PausalniRezim.settlementDeadline "§ 38lh odst. 1, § 38li a § 38lj odst. 1"),
    ("pausalniZalohy", if y == 2020 then .arr #[] else monthly ``CzLaw.Zdp.PausalniRezim.advanceDueDay "§ 38lk odst. 5"
      (CzLaw.Zdp.PausalniRezim.advanceDueDay y)),
    ("duchodoveZalohy", monthly ``CzLaw.SocialniPojistne.Osvc.advanceDueDay "§ 14a odst. 1 zákona č. 589/1992 Sb."
      (CzLaw.SocialniPojistne.Osvc.advanceDueDay y)),
    ("zdravotniZalohy", monthly ``CzLaw.ZdravotniPojistne.Osvc.advanceDueDay "§ 7 odst. 2 zákona č. 592/1992 Sb."
      (CzLaw.ZdravotniPojistne.Osvc.advanceDueDay y)),
    ("priznani", if noReturn then .null else deadlineJson filing ``CzLaw.DanovyRad.Deadlines.filingDeadline filingLaw),
    ("doplatekDane", if noReturn then .null else deadlineJson (CzLaw.DanovyRad.Deadlines.taxDueDay y months) ``CzLaw.DanovyRad.Deadlines.taxDueDay
      "§ 135 odst. 3 daňového řádu"),
    ("zadostRocniZuctovani", deadlineJson (CzLaw.Zdp.Mzdy.requestDeadline y) ``CzLaw.Zdp.Mzdy.requestDeadline "§ 38ch odst. 1 a 3"),
    ("rocniZuctovani", match CzLaw.Zdp.Mzdy.settlementDeadline y with
      | some d => deadlineJson d ``CzLaw.Zdp.Mzdy.settlementDeadline "§ 38ch odst. 4"
      | none => .null),
    ("prehledDuchodove", deadlineJson pensionReport ``CzLaw.SocialniPojistne.Osvc.reportDeadline
      (if noReturn then "§ 23a zákona č. 589/1992 Sb." else "§ 15 odst. 1 zákona č. 589/1992 Sb.")),
    ("prehledZdravotni", deadlineJson healthReport ``CzLaw.ZdravotniPojistne.Osvc.reportDeadline
      (if y == 2020 then "§ 28d zákona č. 592/1992 Sb." else "§ 24 odst. 2 zákona č. 592/1992 Sb.")),
    ("doplatekDuchodove", deadlineJson (CzLaw.SocialniPojistne.Osvc.balanceDueDay pensionFiled pensionEarliest)
      ``CzLaw.SocialniPojistne.Osvc.balanceDueDay
      (if failedFlat then "§ 14a odst. 3 a § 15 odst. 1 zákona č. 589/1992 Sb." else "§ 14a odst. 3 zákona č. 589/1992 Sb.")
      (dates pensionFiled (CzLaw.SocialniPojistne.Osvc.countedReport pensionFiled pensionEarliest))),
    ("doplatekZdravotni", deadlineJson (CzLaw.ZdravotniPojistne.Osvc.balanceDueDay healthFiled healthEarliest)
      ``CzLaw.ZdravotniPojistne.Osvc.balanceDueDay
      (if failedFlat then "§ 8 odst. 5 a § 24 odst. 2 zákona č. 592/1992 Sb." else "§ 8 odst. 5 zákona č. 592/1992 Sb.")
      (dates healthFiled (CzLaw.ZdravotniPojistne.Osvc.countedReport healthFiled healthEarliest))),
    ("zalohyDane", toJson ((advanceDates y months nextMonths).map fun (m, due) =>
      deadlineJson due ``advanceDates "§ 38a odst. 1, 3 a 4" [("mesic", toJson m)])),
    ("mzdoveOdvody", Json.mkObj ((RemittanceKind.all.filter (·.applies p)).map fun k =>
      (k.name, toJson ((List.range 12).map fun i => k.dueJson p (i + 1) [("mesic", toJson (i + 1))])))),
    ("urazovePojisteni", toJson ([1, 2, 3, 4].map fun q =>
      accidentDueJson (CzLaw.UrazovePojisteni.Zamestnavatel.dueDay p.year q) [("ctvrtleti", toJson q)]))
  ]).compress

def vatCommand (data : Json) : Except String String := do
  if !(data.getObjVal? "plneni").isOk && !(data.getObjVal? "drivejsiPlatcovstvi").isOk then return ← Vat.command data
  let root ← inputObj "$" data ["rok", "drivejsiPlatcovstvi", "obrat2019", "obrat2020", "obrat2021", "obrat2022", "obrat2023", "plneni"]
  let year := (← requiredAmount root "rok").toNat
  if (Params.ofYear? year).isNone then throw s!"nepodporované období {year} pro obrat DPH"
  let early ← flag root "drivejsiPlatcovstvi"
  let .arr entries := root.field "plneni" .null | throw "$.plneni musí být seznam"
  let supplies ← entries.toList.zipIdx.mapM fun (value, i) => do
    let a ← inputObj s!"$.plneni[{i}]" value ["datum", "uplata"]
    let date ← requiredDate a "datum"
    if date.year.toInt != (year : Int) && !(year > 2020 && year ≤ 2025 && date.year.toInt + 1 == (year : Int)) then
      throw s!"{a.path}.datum patří do jiného roku"
    if (a.fields.get? "uplata").isNone then throw s!"{a.path}.uplata je povinná"
    return { date, amount := ← centAmount a "uplata", kind := .taxable, unusualAsset := false : CzLaw.Dph.Tuzemsko.Turn }
  let first := Vat.firstYear year supplies
  let prior ← Vat.history root first year supplies
  let s ← Vat.register root first year (prior ++ supplies) 12 early
  let day := (s.start.map toString).getD "nevzniká"
  let limit := if year ≤ 2024 then
    "Přihláška do: " ++ ((s.first.map (toString ∘ CzLaw.Dph.Tuzemsko.application)).getD "nevzniká") ++ "\n"
    else ""
  return s!"Obrat za rok {year}: {fmtAmount s.turnover.turnover} Kč\n{limit}Plátcovství DPH: {day}"

/-- Body, ve kterych se meni sklon ciste castky podle mesicni mzdy, serazene podle mzdy. -/
def wageBreakpoints (p : Params) (profit : Int) (months : Nat) (person : Personal) (lo hi : Nat) : List (String × Nat) :=
  let taxed (w : Nat) := 0 < (CzLaw.Zdp.Dppo.payoutAt p profit months w person).personalTaxAfterBonus
  let higher (w : Nat) : Bool :=
    if p.superGross then decide (rateThreshold p < (w * months : Nat)) else
    decide (rateThreshold p < reducedBase { employment := (w * months : Nat), personal := person } p)
  -- Rocni dan i zaokrouhleny zaklad s mzdou neklesaji. Prvni mzdu najde puleni.
  let rec search (test : Nat → Bool) (a b : Nat) : Nat :=
    if h : a < b then
      let mid := (a + b) / 2
      if test mid then search test a mid else search test (mid + 1) b
    else a
    termination_by b - a
    decreasing_by all_goals omega
  let maximum := ((CzLaw.SocialniPojistne.Osvc.maximumBase p).toNat + months - 1) / months
  let points := [("minimalni mzda", lo)]
    ++ (if taxed hi && !taxed lo then [("dan prevysi slevy a zvyhodneni", search taxed lo hi)] else [])
    ++ (if higher hi then [("vyssi sazba dane", search higher lo hi)] else [])
    ++ [("maximalni vymerovaci zaklad", maximum), ("nejvyssi mzda z rozpoctu", hi)]
  (points.filter fun (_, w) => lo ≤ w && w ≤ hi).mergeSort fun a b => a.2 ≤ b.2

/-- Srovnani ze stejneho rozpoctu jednoho spolecnika bez dalsich prijmu. -/
def companyCommand (data : Json) : Except String String := do
  let standalone := (data.getObjVal? "vyplacenyPodil").isOk
  let j ← inputObj "$" data <| if standalone then ["rok", "vyplacenyPodil"] else Company.policyKeys ++ ["rok", "zisk", "mesicu", "mesicniMzda", "osobni", "zdravotniPojisteniJinak", "hledatMzdu", "krokMzdy"]
  let some p := Params.ofYear? ((← optionalAmount j "rok").getD p2026.year).toNat | throw "nepodporovaný rok s.r.o."
  if standalone then
    let base := CzLaw.Zdp.Dppo.dividendBase (← centAmount j "vyplacenyPodil")
    return (Json.mkObj [("rok", toJson p.year), ("zakladSrazky", toJson base),
      ("srazka", toJson (CzLaw.Zdp.Dppo.dividendWithholding base))]).compress
  let profit ← requiredAmount j "zisk"
  let detail ← Company.policy (Company.calendarTerm p.year) j
  let policy := detail.policy
  let months ← monthsPaid j "mesicu"
  if months == 0 then throw "$.mesicu musí být 1 až 12"
  let affordable := CzLaw.Zdp.Dppo.affordableWage p months profit.toNat
  let entered ← optionalAmount j "mesicniMzda"
  let wage := entered.getD affordable
  -- Vyslovne zadana nulova mzda znamena samou dividendu i ve mzdove vetvi.
  let explicitZero := entered == some 0
  if wage < p.minimumWage && !explicitZero then
    throw (if entered.isSome then s!"$.mesicniMzda: minimální mzda za plný měsíc činí {p.minimumWage} Kč"
      else "$.zisk nestačí na minimální mzdu za plný měsíc. Pro samotný podíl na zisku zadejte mesicniMzda 0")
  let pay := if explicitZero then {} else CzLaw.Zdp.Dppo.payroll p months wage
  if profit < pay.cost then throw "mzda a odvody firmy převyšují zisk"
  let person ← parsePersonal p j
  let coveredFlag ← flag j "zdravotniPojisteniJinak"
  let covered := (j.fields.get? "zdravotniPojisteniJinak").isNone || coveredFlag
  let d := CzLaw.Zdp.Dppo.payout p profit {} person policy
  let w := CzLaw.Zdp.Dppo.payout p profit pay person policy
  let net := fun (x : Int) => CzLaw.Zdp.Dppo.netAfterCoverage p profit months x person covered policy
  let coverage := if covered then [] else
    [("obzp", Json.mkObj [("dividenda", toJson (CzLaw.Zdp.Dppo.uncoveredPremium p 0)),
        ("mzdaAZbylaDividenda", toJson (CzLaw.Zdp.Dppo.uncoveredPremium p months))]),
     ("cistePoObzp", Json.mkObj [("dividenda", toJson (net 0)), ("mzdaAZbylaDividenda", toJson (net wage))])]
  let coverage := if covered then coverage else coverage.map fun (key, value) =>
    if key == "obzp" && explicitZero then (key, value.setObjVal! "mzdaAZbylaDividenda" (toJson (CzLaw.Zdp.Dppo.uncoveredPremium p 0)))
    else (key, value)
  let search ← if !(← flag j "hledatMzdu") then pure [] else do
    let lo := p.minimumWage.toNat
    let maxSteps := 500000
    let step ← if [.str "automaticky", .str "auto"].contains (j.field "krokMzdy" .null) then
        pure ((affordable - lo) / (maxSteps + 1) + 1)
      else pure ((← optionalAmount j "krokMzdy").getD 1).toNat
    if step = 0 then throw "$.krokMzdy musí být kladný"
    if (affordable - lo) / step > maxSteps then throw "$.krokMzdy: průchod by přesáhl 500 000 mezd, zvolte větší krok"
    -- Kdyz rozpocet nestaci ani na minimalni mzdu, zbyva sama dividenda.
    let possible := lo ≤ affordable
    let (best, bestNet) := if possible then CzLaw.Zdp.Dppo.bestWage p profit months person covered lo affordable step policy
      else (0, net 0)
    let breakdown (x : Nat) := CzLaw.Zdp.Dppo.payoutAt p profit months x person policy
    let points := (if possible then wageBreakpoints p profit months person lo affordable else []).map fun (name, x) =>
      Json.mkObj [("bod", toJson name), ("mesicniMzda", toJson x), ("cistaCastka", toJson (net x)), ("ponechano", toJson (breakdown x).retained)]
    pure [("hledani", Json.mkObj [("od", toJson lo), ("do", toJson affordable), ("krok", toJson step),
      ("mesicniMzda", toJson best), ("vysledek", toJson (breakdown best)), ("cistaCastka", toJson bestNet), ("samaDividenda", toJson (net 0)),
      ("nejlepsi", toJson (if net 0 < bestNet then "mzda" else "dividenda")), ("body", toJson points)])]
  return (Json.mkObj ([("rok", toJson p.year), ("zisk", toJson profit), ("mesicu", toJson months),
    ("upravy", exactNumber policy.adjustment), ("polozky", toJson detail.entries), ("majetek", toJson detail.assets),
    ("mesicniMzda", toJson wage), ("dividenda", toJson d), ("mzdaAZbylaDividenda", toJson w),
    ("rozdilCisteho", toJson (net wage - net 0))] ++ coverage ++ search)).compress

/-- Seznam zadani vrati seznam vysledku v jednom volani. -/
def companyBatch (data : Json) : Except String String :=
  match data with
  | .arr items => do return "[" ++ ",".intercalate (← items.toList.mapM companyCommand) ++ "]"
  | _ => companyCommand data

end CzTax
