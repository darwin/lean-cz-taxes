import CzTax.Input

namespace CzTax

open Lean CzLaw.Zdp.Dpfo CzLaw.Zdp.Mzdy
open CzLaw.ZdravotniPojistne.Zamestnanec (TopUpPayer)
open CzLaw.SocialniPojistne.Zamestnanec (Activity ActivityHours Discount DiscountClaim Ground Hours)
open CzLaw.SporeniNaStari.PovinnyPrispevek (Shift)

abbrev SavingsClaim := CzLaw.SporeniNaStari.PovinnyPrispevek.Claim

abbrev WageInsurance := CzLaw.Zdp.Mzdy.Insurance

structure MonthlyWage where
  month : Nat
  gross : Int
  healthTopUp : TopUpPayer
  payer : Option Nat
  personal : Personal
  signed : Bool
  credits : Bool := true
  employerPremium : Int := 0

def MonthlyWage.samePayer (w : MonthlyWage) (payer month : Nat) : Bool :=
  w.month == month && w.payer == some payer

def MonthlyWage.separate (w : MonthlyWage) (p : Params) : Bool := separateWage p w.gross w.signed

def MonthlyWage.withheld (w : MonthlyWage) (p : Params) : Int :=
  if w.separate p then separateWageTax p (w.gross + w.employerPremium) else 0

def MonthlyWage.joint (w : MonthlyWage) (p : Params) (g : AgreementMonth) : Bool :=
  w.samePayer g.payer g.month && !w.separate p && !g.finalWithholding p

def MonthlyWage.slip (w : MonthlyWage) (p : Params) (agreements : List AgreementMonth) : Payslip :=
  if w.separate p then ⟨0, 0, 0⟩ else
  match agreements.find? (w.joint p) with
  | some g => g.slipWithWage w.gross w.personal p w.employerPremium
  | none => payslip p w.gross (w.signed && w.credits) w.personal w.employerPremium

def parseWages (params : Params) (j : InputObj) : Except String (List MonthlyWage) := do
  let some data := j.fields.get? "mzdyPoMesicich" | return []
  if (j.fields.get? "zamestnani").isSome then throw s!"{j.path}: mzdyPoMesicich a zamestnani zadávají stejnou mzdu"
  let .arr entries := data | throw s!"{j.path}.mzdyPoMesicich musí být seznam"
  let mut wages := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.mzdyPoMesicich[{i}]" value
      ["mesic", "hrubaMzda", "osobni", "prohlaseni", "platce", "doplatekZdravotniho"]
    let m ← requiredAmount a "mesic"
    if m < 1 || m > 12 || wages.any (fun (w : MonthlyWage) => w.month = m.toNat) then
      throw s!"{a.path}.mesic musí být jedinečný měsíc 1 až 12"
    let gross ← requiredAmount a "hrubaMzda"
    let healthTopUp ← match a.field "doplatekZdravotniho" (.str "zadny") with
      | .str "zadny" => pure TopUpPayer.none
      | .str "zamestnanec" => pure TopUpPayer.employee
      | .str "zamestnavatel" => pure TopUpPayer.employer
      | _ => throw s!"{a.path}.doplatekZdravotniho musí být zadny, zamestnanec nebo zamestnavatel"
    let signed ← if (a.fields.get? "prohlaseni").isSome then flag a "prohlaseni" else pure true
    let payer := (← optionalAmount a "platce").map Int.toNat
    wages := { month := m.toNat, gross, healthTopUp, payer, signed, personal := ← parsePersonal params a true } :: wages
  return wages.reverse

def parseAgreements (params : Params) (j : InputObj) (wages : List MonthlyWage) : Except String (List AgreementMonth) := do
  let .arr entries := j.field "dpp" (.arr #[]) | throw s!"{j.path}.dpp musí být seznam"
  let mut result := []
  for (value, i) in entries.toList.zipIdx do
    let a ← inputObj s!"{j.path}.dpp[{i}]" value ["platce", "mesic", "odmeny", "prohlaseni", "osobni"]
    let payer := (← requiredAmount a "platce").toNat
    let month := (← requiredAmount a "mesic").toNat
    if month < 1 || month > 12 then throw s!"{a.path}.mesic musí být 1 až 12"
    if result.any (fun (g : AgreementMonth) => g.payer == payer && g.month == month) then
      throw s!"{a.path}: všechny odměny jednoho plátce za měsíc patří do jednoho seznamu"
    let wage := wages.find? (fun w => w.samePayer payer month)
    let signed ← if (a.fields.get? "prohlaseni").isSome then flag a "prohlaseni" else pure (wage.any (·.signed))
    if wage.any (fun w => w.signed != signed) then
      throw s!"{a.path}.prohlaseni musí odpovídat prohlášení u mzdy téhož plátce"
    if wage.isSome && (a.fields.get? "osobni").isSome then
      throw s!"{a.path}.osobni: společné měsíční slevy zadejte u mzdy téhož plátce"
    if signed && (result.any (fun (g : AgreementMonth) => g.signed && g.month == month) ||
        wages.any (fun w => w.signed && w.month == month && w.payer != some payer)) then
      throw s!"{a.path}.prohlaseni je již u jiného plátce v tomto měsíci"
    let .arr pay := a.field "odmeny" .null | throw s!"{a.path}.odmeny musí být seznam"
    let earnings ← pay.toList.mapM fun v => do
      let some n := natValue v | throw s!"{a.path}.odmeny musí být v celých nezáporných Kč"
      pure (n : Int)
    result := { payer, month, earnings, signed, personal := ← parsePersonal params a true } :: result
  return result.reverse

private def monthNumber (a : InputObj) : Except String Nat := do
  let m := (← requiredAmount a "mesic").toNat
  unless 1 ≤ m && m ≤ 12 do throw s!"{a.path}.mesic musí být 1 až 12"
  return m

def daysIn (year m : Nat) : Nat :=
  (CzLaw.DanovyRad.Deadlines.monthDay year m 31).day.val.toNat

/-- Dny trvani v mesici podle poli `od` a `do`. -/
def interval (a : InputObj) (limit : Nat) : Except String (List Nat) := do
  let first := ((← optionalAmount a "od").getD 1).toNat
  let last := ((← optionalAmount a "do").getD limit).toNat
  if first < 1 || first > last || last > limit then throw s!"{a.path}: od a do mají být dny 1 až {limit} v tomto pořadí"
  return List.range' first (last - first + 1)

private def items (a : InputObj) : Except String (List Component) := do
  if (a.fields.get? "castka").isSome then
    if (a.fields.get? "slozky").isSome then throw s!"{a.path}: zadejte částku nebo složky"
    return [⟨.salary, ← requiredAmount a "castka", 0⟩]
  let xs ← a.entries "slozky" ["druh", "castka", "doklad", "narok"]
  if xs.isEmpty then throw s!"{a.path}: chybí složky nebo částka"
  xs.mapM fun x => do
    let kind ← match ← requiredText x "druh" with
      | "mzda" => pure Item.salary
      | "odmena" => pure .reward
      | "nemoc" => pure .sickness
      | "odstupne" => pure .severance
      | "nepenezni" => pure .taxableBenefit
      | "zdravi" => pure .medical
      | "rekreace" => pure .leisure
      | "sporeni" => pure .savings
      | _ => throw s!"{x.path}.druh: neznámá složka mzdy"
    if kind != .salary && kind != .reward then discard <| requiredText x "doklad"
    if (x.fields.get? "narok").isSome != (kind == .sickness) then
      throw s!"{x.path}.narok je povinný právě u náhrady při nemoci"
    return ⟨kind, ← requiredAmount x "castka", ← num x "narok"⟩

private def parseHours (x : InputObj) (kind : Kind) (days : List Nat) : Except String Hours := do
  if (x.fields.get? "hodiny").isNone then return {}
  if kind != .regular || days.isEmpty then throw s!"{x.path}.hodiny patří k trvajícímu pracovnímu poměru"
  let h ← x.object "hodiny" ["tydne", "odpracovano", "vykonPrace"]
  let paid ← requiredHours h "odpracovano"
  -- Doba podle § 348 zakoniku prace byva delsi nez placene hodiny, napriklad pri nemoci nebo dobrovolnem zdravotnim volnu.
  let worked ← if (h.fields.get? "vykonPrace").isSome then requiredHours h "vykonPrace" else pure paid
  let weekly ← requiredHours h "tydne"
  if weekly > 168 || max paid worked > 24 * days.length then throw s!"{h.path}: hodin je víc než v zadaných dnech"
  return { weekly, paid, worked }

/-- Zvlastni cinnost podle § 5a. Bez hodin ji zamestnanec delal po cely mesic. -/
private def parseSpecial (x : InputObj) (days : List Nat) : Except String (Option SpecialWork) := do
  if (x.fields.get? "narocnaPrace").isNone then return none
  if days.isEmpty then throw s!"{x.path}.narocnaPrace: po skončení vztahu se přebírá poslední odpracovaný měsíc"
  let w ← x.object "narocnaPrace" ["druh", "hodiny", "odpracovano"]
  let activity ← match ← requiredText w "druh" with
    | "kategorie4" => pure Activity.hazardous
    | "zachranar" | "podnikovyHasic" => pure .rescue
    | _ => throw s!"{w.path}.druh musí být kategorie4, zachranar nebo podnikovyHasic"
  if (w.fields.get? "hodiny").isNone && (w.fields.get? "odpracovano").isNone then return some { activity }
  let special ← requiredHours w "hodiny"
  let worked ← requiredHours w "odpracovano"
  if special > worked then throw s!"{w.path}.hodiny přesahují odpracovano"
  if worked > 24 * days.length then throw s!"{w.path}: hodin je víc než v zadaných dnech"
  return some { activity, hours := some ⟨special, worked⟩ }

/-- Smeny s praci ve treti kategorii. Stejne smeny lze zadat jednou s jejich poctem. -/
private def parseShifts (x : InputObj) (days : List Nat) : Except String (List Shift) := do
  let shifts ← (← x.entries "rizikoveSmeny" ["pocet", "delka", "rizikove"]).mapM fun s => do
    let length ← requiredHours s "delka"
    let hazardous ← if (s.fields.get? "rizikove").isSome then requiredHours s "rizikove" else pure length
    let count := ((← optionalAmount s "pocet").getD 1).toNat
    if length == 0 || length > 24 then throw s!"{s.path}.delka: očekávám délku směny do 24 hodin"
    if hazardous > length then throw s!"{s.path}.rizikove přesahují délku směny"
    return ({ length, hazardous, count } : Shift)
  if !shifts.isEmpty && days.isEmpty then throw s!"{x.path}.rizikoveSmeny patří k trvajícímu vztahu"
  if (shifts.map fun s => s.length * (s.count : Rat)).sum > 24 * days.length then
    throw s!"{x.path}.rizikoveSmeny: hodin je víc než v zadaných dnech"
  return shifts

private def parseJobs (p : Params) (a : InputObj) : Except String (List Job) := do
  let mut jobs : List Job := []
  for x in ← a.entries "vztahy" ["platce", "vztah", "mesic", "od", "do", "poSkonceni", "druh",
      "sjednano", "prohlaseni", "slevy", "osobni", "castka", "slozky", "hodiny", "narocnaPrace", "rizikoveSmeny"] do
    let month ← monthNumber x
    let ended := (← optionalAmount x "poSkonceni").map Int.toNat
    if ended.isSome && (ended.any (fun m => m < 1 || month ≤ m) || (x.fields.get? "od").isSome ||
        (x.fields.get? "do").isSome) then throw s!"{x.path}.poSkonceni vyžaduje dřívější měsíc bez dnů trvání"
    let kind ← match ← requiredText x "druh" with
      | "poměr" | "pomer" => pure Kind.regular
      | "dpp" => pure .dpp
      | "dpc" => pure .dpc
      | _ => throw s!"{x.path}.druh musí být pomer, dpp nebo dpc"
    let agreed ← match x.fields.get? "sjednano", kind with
      | none, .dpp => pure none
      | some _, .dpp => throw s!"{x.path}.sjednano se u DPP nepoužívá"
      | none, _ => throw s!"{x.path}.sjednano vyžaduje částku nebo null při nesjednaném příjmu"
      | some .null, _ => pure none
      | _, _ => optionalAmount x "sjednano"
    let days ← if ended.isSome then pure [] else interval x (daysIn p.year month)
    let j : Job := {
      payer := some (← requiredAmount x "platce").toNat, contract := (← requiredAmount x "vztah").toNat,
      month, ended, kind, agreed, days, hours := ← parseHours x kind days,
      special := ← parseSpecial x days, shifts := ← parseShifts x days,
      signed := ← requiredFlag x "prohlaseni", claim := ← flag x "slevy",
      personal := ← parsePersonal p x true, items := ← items x }
    if (j.claim && !j.signed) || (!j.claim && (x.fields.get? "osobni").isSome) then
      throw s!"{x.path}: slevy vyžadují prohlášení, osobní údaje patří ke slevám"
    for b in jobs do
      if j.payer == b.payer && j.contract == b.contract && (month == b.month || kind != b.kind) then
        throw s!"{x.path}: opakovaný vztah v měsíci nebo změna druhu"
      if !declarations j b || (j.payer == b.payer && month == b.month && j.signed != b.signed) then
        throw s!"{x.path}: rozporné prohlášení nebo dvojí měsíční sleva"
    jobs := j :: jobs
  if jobs.isEmpty then throw s!"{a.path}.vztahy nesmí být prázdné"
  for j in jobs do
    if let some m := j.ended then
      unless jobs.any (fun b => b.payer == j.payer && b.contract == j.contract && b.month == m &&
          b.ended.isNone && b.agreed == j.agreed) do throw s!"{a.path}: chybí shodný vztah v měsíci skončení"
    let idle (b : Job) := (b.special.bind (·.hours)).any (·.worked == 0)
    if idle j && !jobs.any (fun b => b.payer == j.payer && b.contract == j.contract && b.month < j.month &&
        b.ended.isNone && !idle b) then
      throw s!"{a.path}: v měsíci {j.month} bez odpracované hodiny rozhoduje poslední předchozí měsíc s prací. V rozpisu chybí, zadejte proto do narocnaPrace jeho hodiny"
  return jobs.reverse

/-- Naroky na slevy nesou skutecna data, aby v dalsim roce platily beze zmeny. Mesice posoudi `CzLaw`. -/
private def parseDiscounts (p : Params) (a : InputObj) (jobs : List Job) : Except String (List DiscountClaim) := do
  let mut claims : List DiscountClaim := []
  for x in ← a.entries "slevyPojistneho" ["druh", "platce", "vztah", "duvod", "od", "do", "oznameno", "zadost"] do
    let payer := (← requiredAmount x "platce").toNat
    let contract := (← optionalAmount x "vztah").map Int.toNat
    let has (key : String) := (x.fields.get? key).isSome
    let (kind, allowed) ← match ← requiredText x "druh" with
      | "zaZamestnance" => do
        let ground ← match ← requiredText x "duvod" with
          | "vek55" => pure Ground.over55
          | "diteDo10" => pure .child
          | "zavislaOsoba" => pure .dependent
          | "studium" => pure .student
          | "rekvalifikace" => pure .retraining
          | "zdravotniPostizeni" => pure .disability
          | "vekDo21" => pure .under21
          | _ => throw s!"{x.path}.duvod: neznámý důvod slevy zaměstnavatele"
        pure (Discount.employer ground, ["vztah", "duvod", "oznameno"])
      | "starobniDuchodce" => pure (.pensioner, ["zadost"])
      | "ovoceZelenina" => pure (.seasonal, ["vztah"])
      | _ => throw s!"{x.path}.druh musí být zaZamestnance, starobniDuchodce nebo ovoceZelenina"
    for key in ["vztah", "duvod", "oznameno", "zadost"] do
      if has key && !allowed.contains key then throw s!"{x.path}.{key} k tomuto druhu slevy nepatří"
    if kind.effective.year.toInt > p.year then
      throw s!"{x.path}.druh: sleva platí až od {kind.effective.day.val}. {kind.effective.month.val}. {kind.effective.year.toInt}"
    let own := jobs.filter fun j => j.payer == some payer && (kind == .pensioner || some j.contract == contract)
    if kind != .pensioner && contract.isNone then throw s!"{x.path}.vztah: uveďte vztah, kterého se sleva týká"
    if own.isEmpty then throw s!"{x.path}: v rozpisu chybí vztah u tohoto plátce"
    if own.any fun j => (kind.isEmployer && j.kind != .regular) || (kind == .seasonal && j.kind != .dpp) then
      throw s!"{x.path}.vztah: tato sleva patří jen k {if kind.isEmployer then "pracovnímu poměru" else "dohodě o provedení práce"}"
    let notice ← if kind.isEmployer then some <$> requiredDate x "oznameno" else
      if kind == .pensioner then some <$> requiredDate x "zadost" else pure none
    let claim : DiscountClaim := { kind, payer, contract, notice, first := ← requiredDate x "od", last := ← optionalDate x "do" }
    if claim.last.any (·.toEpochDay.val < claim.first.toEpochDay.val) then throw s!"{x.path}: do předchází od"
    if !kind.isEmployer && claims.any fun b => b.kind == kind && b.payer == payer && b.contract == contract &&
        !(b.last.any (·.toEpochDay.val < claim.first.toEpochDay.val) || claim.last.any (·.toEpochDay.val < b.first.toEpochDay.val)) then
      throw s!"{x.path}: období téže slevy se překrývají"
    if kind.isEmployer then
      for j in own do
        if claim.touches p.year j.month && jobs.any fun b => b.payer == j.payer && b.month == j.month && b.kind == .regular &&
            !b.days.isEmpty && b.hours.weekly == 0 then
          throw s!"{x.path}: v měsíci {j.month} doplňte hodiny u všech pracovních poměrů tohoto plátce"
    claims := claim :: claims
  return claims.reverse

/-- Uplatneni prava na povinny prispevek a prispevek za prosinec minuleho roku, ktery se plati v lednu. -/
private def parseSavings (p : Params) (a : InputObj) (jobs : List Job) : Except String (List SavingsClaim × List Job) := do
  let mut claims : List SavingsClaim := []
  let mut jobs := jobs
  for x in ← a.entries "prispevekNaSporeni" ["platce", "uplatneno", "produkt", "zaProsinec"] do
    let payer := (← requiredAmount x "platce").toNat
    if claims.any (·.payer == payer) then throw s!"{x.path}.platce: příspěvek u téhož plátce zadejte jednou"
    unless jobs.any (·.payer == some payer) do throw s!"{x.path}: v rozpisu chybí vztah u tohoto plátce"
    let product ← requiredText x "produkt"
    unless ["penzijniPripojisteni", "doplnkovePenzijniSporeni"].contains product do
      throw s!"{x.path}.produkt musí být penzijniPripojisteni nebo doplnkovePenzijniSporeni, na jiný produkt povinný příspěvek platit nelze"
    let claim : SavingsClaim := { payer, notice := ← requiredDate x "uplatneno" }
    if claim.notice.toEpochDay.val < CzLaw.SporeniNaStari.PovinnyPrispevek.effective.toEpochDay.val then
      throw s!"{x.path}.uplatneno: právo na povinný příspěvek lze uplatnit od 1. 1. 2026"
    if let some amount ← optionalAmount x "zaProsinec" then
      if amount > 0 then
        unless claim.covers (p.year - 1) 12 do throw s!"{x.path}.zaProsinec: za prosinec {p.year - 1} povinnost podle data uplatneno nevznikla"
        unless jobs.any (fun j => j.payer == some payer && j.month == 1) do
          throw s!"{x.path}.zaProsinec: doplňte lednový vztah u tohoto plátce, po skončení práce s poSkonceni a castka 0"
        jobs := receiveSavings jobs (some payer) 1 amount
    claims := claim :: claims
  return (claims.reverse, jobs)

/-- Prispevek zaplaceny az po poslednim zadanem mesici vztahu. Cely osvobozeny nic nemeni a do rozpisu nepatri.
O zdaneni casti nad limitem rozhoduje i prohlaseni, prijem po skonceni proto musi zadat uzivatel. -/
private def withoutLate (a : InputObj) (entered : List Job) (all : List Earnings) : Except String (List Earnings) := do
  let late (e : Earnings) := !entered.any fun j => j.payer == e.payer && j.contract == e.contract && j.month == e.month
  if let some e := all.find? fun e => late e && e.taxable > 0 then
    throw s!"{a.path}: povinný příspěvek zaplacený v měsíci {e.month} přesáhl limit osvobození až po posledním zadaném měsíci vztahu {e.contract}. Doplňte ho v měsíci {e.month} s poSkonceni a castka 0"
  return all.filter (!late ·)

private def coverage (p : Params) (a j : InputObj) : Except String (List Coverage) := do
  let mut cs := (List.range' 1 12).map fun m => ({ month := m, days := daysIn p.year m } : Coverage)
  let mut seen := []
  for x in ← a.entries "zdravotni" ["mesic", "presPlatce", "prekazkaZamestnavatele", "osvcMinimum", "doby"] do
    let month ← monthNumber x
    if seen.contains month then throw s!"{x.path}: měsíc zadán dvakrát"
    seen := month :: seen
    let days := daysIn p.year month
    let mut excluded := []
    let mut state := []
    for period in ← x.entries "doby" ["od", "do", "duvod"] do
      let span ← interval period days
      match ← requiredText period "duvod" with
      | "stat" => state := state ++ span
      | "nemoc" | "osobniPrekazka" | "vyjimka" => excluded := excluded ++ span
      | "neplaceneVolno" => pure ()
      | _ => throw s!"{period.path}.duvod: neznámý důvod"
    let c : Coverage := {
      month, days, excluded, state, business := ← flag x "osvcMinimum",
      via := (← optionalAmount x "presPlatce").map Int.toNat, obstacle := ← flag x "prekazkaZamestnavatele" }
    cs := cs.set (month - 1) c
  let months (key sub : String) : Except String (List (Fin 12)) := do
    let some obj := j.fields.get? key | return []
    let some val := (obj.getObjVal? sub).toOption | return []
    let .ok fields := val.getObj? | return []
    return (← claimMonths ⟨sub, fields⟩ "stat" false).getD []
  let state ← months "pojistne" "zdravotniZalohy"
  return cs.map fun c => if state.any (·.val + 1 == c.month) then { c with state := List.range' 1 c.days } else c

structure Employment where
  person : Option Nat := none
  wages : List MonthlyWage
  agreements : List AgreementMonth
  coverage : List Coverage
  insurance : List WageInsurance
  claims : List DiscountClaim := []
  savingsClaims : List SavingsClaim := []
  refunded : Int := 0

def Employment.base (e : Employment) := (e.insurance.map (·.socialCharged)).sum
/-- Aspon jeden vztah nese praci se zvysenou sazbou zamestnavatele. -/
def Employment.hasSpecial (e : Employment) : Bool := e.insurance.any fun i => i.lines.any (·.special.isSome)

def Employment.jobMonths (e : Employment) (p : Params) : List (Fin 12) :=
  (List.finRange 12).filter fun m =>
    let rows := e.insurance.filter (·.month == m.val + 1)
    (rows.flatMap (·.covered)).eraseDups.length == daysIn p.year (m.val + 1) &&
      (rows.map (·.health.base)).sum ≥ p.minimumWage

private def legacyEmployment (p : Params) (j : InputObj) : Except String Employment := do
  let wages ← parseWages p j
  let agreements ← parseAgreements p j wages
  let days (m : Nat) := List.range' 1 (daysIn p.year m)
  let regular : List Job := wages.map fun w =>
    { payer := w.payer, contract := 0, month := w.month, days := days w.month, kind := .regular,
      agreed := none, insuredSalary := true, signed := w.signed, claim := w.signed, personal := w.personal,
      items := [⟨.salary, w.gross, 0⟩] }
  let dpp : List Job := agreements.map fun g =>
    { payer := some g.payer, contract := 1, month := g.month, days := days g.month, kind := .dpp,
      agreed := none, signed := g.signed, claim := g.signed && !wages.any (·.samePayer g.payer g.month),
      personal := g.personal, items := g.earnings.map fun n => ⟨.reward, n, 0⟩ }
  let gs := groups p (earnings p (regular ++ dpp))
  let coverage : List Coverage := (gs.map (·.month)).eraseDups.map fun m =>
    let w := wages.find? (·.month == m)
    { month := m, days := daysIn p.year m, legacy := some ((w.map (·.healthTopUp)).getD .none) }
  let insurance ← coverage.mapM (contributions p gs [])
  return { wages, agreements, coverage, insurance := insurance.flatten }

-- MODEL: [employee-insurance.scope] jeden rezident ve variante, tuzemska zamestnani. Zkracene zapisy mezd a dohod slevy na pojistnem nenesou.
-- Z rocniho souctu nevytvarime jednotlive mesice. U zkraceneho zapisu dohod nezname duvod doplatku do minima.
def parseEmployment (p : Params) (j : InputObj) : Except String Employment := do
  if (j.fields.get? "prace").isNone then return ← legacyEmployment p j
  if ["zamestnani", "dpp", "mzdyPoMesicich"].any (j.fields.get? · |>.isSome) then
    throw s!"{j.path}.prace nahrazuje mzdy, dohody i roční zaměstnání"
  let a ← j.object "prace" ["osoba", "vztahy", "zdravotni", "potvrzeni", "vraceno", "slevyPojistneho", "prispevekNaSporeni"]
  let jobs ← parseJobs p a
  let claims ← parseDiscounts p a jobs
  let (savingsClaims, funded) ← parseSavings p a jobs
  let all ← withoutLate a jobs (earnings p (withSavings p savingsClaims funded))
  let gs := groups p all
  let cs ← coverage p a j
  let rows := (← cs.mapM (contributions p gs claims · savingsClaims)).flatten
  let wages : List MonthlyWage := (gs.filter Group.hasWage).map fun g =>
    ⟨g.month, g.wage, .none, g.payer, g.personal, g.signed, g.claim, 0⟩
  let agreements : List AgreementMonth := (gs.filter Group.hasAgreement).map fun g =>
    ⟨g.payer.getD 0, g.month, [g.agreement], g.signed, g.personal, g.claim, 0⟩
  let mut seen := []
  for x in ← a.entries "potvrzeni" ["platce", "zaklad"] do
    let id := some (← requiredAmount x "platce").toNat
    let found := rows.filter (·.payer == id)
    if found.isEmpty || seen.contains id || (found.map (·.socialCharged)).sum != (← requiredAmount x "zaklad") then
      throw s!"{x.path}: potvrzení nesouhlasí s plátcem a ročním základem nebo je duplicitní"
    seen := id :: seen
  if overpayment p rows > 0 && rows.any (·.employeeDiscount > 0) then
    throw s!"{a.path}.slevyPojistneho: přeplatek nad ročním maximem při slevě zaměstnance model neurčuje"
  let refunded ← num a "vraceno"
  if refunded > overpayment p rows then throw s!"{a.path}.vraceno přesahuje přeplatek"
  return {
    person := some (← requiredAmount a "osoba").toNat, wages, agreements, coverage := cs,
    insurance := rows, claims, savingsClaims, refunded }

/-- § 6 odst. 12 a § 38h odst. 1 ZDP do roku 2020. U soubehu s DPP
priradime pojistne nejprve bezne mzde a zbytek dohode. Doplatek do minima se nepricita. -/
def Employment.withPremium (e : Employment) (p : Params) : Employment :=
  if !p.superGross then e else
  let all := e.insurance.flatMap (·.lines)
  let parts (payer : Option Nat) (m : Nat) : Int × Int := Id.run do
    let some i := e.insurance.find? (fun i => i.payer == payer && i.month == m) | return (0, 0)
    let regular := i.lines.filter (·.kind != .dpp)
    let sb := ((regular.filter (social p all)).map Earnings.base).sum.ceil
    let hb := ((regular.filter (health p all)).map Earnings.base).sum.ceil
    let wage := (CzLaw.SocialniPojistne.Zamestnanec.month p sb i.socialCharged).1 +
      (CzLaw.ZdravotniPojistne.Zamestnanec.month hb).1
    let both := i.companySocial + (CzLaw.ZdravotniPojistne.Zamestnanec.month i.healthBase).1
    return (wage, both - wage)
  { e with
    wages := e.wages.map fun w => { w with employerPremium := (parts w.payer w.month).1 }
    agreements := e.agreements.map fun g => { g with employerPremium := (parts (some g.payer) g.month).2 } }

end CzTax
