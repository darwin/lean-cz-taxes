import CzTax

/-!
# alenka-model — vypocet dani, pojistneho a lhut ze souboru JSON

Pouziti: `lake exe alenka-model <soubor.json>`

Soubor nese seznam variant; kazda varianta je jeden poplatnik za zvoleny rok. Vystup je
tabulka radku vypoctu (sloupec = varianta). Varianta, ktera uvede pocet mesicu s minimalnim
vymerovacim zakladem, dostane i rocni zdravotni pojistne OSVC. Varianta, ktera uvede pocet mesicu
hlavni nebo vedlejsi cinnosti, dostane i rocni duchodove pojistne OSVC. Varianta, ktera uvede
pasmo pausalniho rezimu, dostane pripustna pasma, pausalni zalohy a, je-li dan rovna pausalni dani,
pausalni dan a pojistne misto bezne DPFO. Vychozi hodnoty jednotlivych poli urcuje parser.
Format popisuje `../doc/vstup.md`, priklad je `../examples/varianty.json`.

Soubor se skutecnymi castkami patri mimo repozitar (viz AGENTS.md).
-/

open Lean CzTax CzLaw.Zdp.Dpfo

/-- Ciste hodnoty pro porovnani pocitame z puvodniho vstupu vcetne spoluprace.
Ciselne bunky zustavaji bez znacek pro dalsi zpracovani. -/
def printRowChanges (input : Json) (p : Params) (vs : List Assessment) : IO Unit := do
  let baseline : Except String (List Assessment) := do
    let (_, original, _) ← parseVariants (input.setObjVal! "korekce" (.str "zadne"))
    original.mapM (·.assess p)
  match baseline with
  | .error msg => IO.println s!"Čisté srovnání není dostupné: {msg}"
  | .ok original =>
    let (labels, columns) := tableColumns p (original ++ vs)
    let cells (data : List Assessment) (cols : List (List String)) :=
      (cols.zip data).map fun (col, r) => col ++ differenceCells data r
    let before := cells original (columns.take vs.length)
    let after := cells vs (columns.drop vs.length)
    for ((old, new), i) in (before.zip after).zipIdx do
      for (label, (a, b)) in (labels ++ differenceLabels).zip (old.zip new) do
        if label != "Varianta" && a != b then IO.println s!"{i+1}. {label}: {a} -> {b}"

def readJsonFile (path : String) : IO (Except String Json) := do
  let read : IO String := do
    if path == "-" then (← IO.getStdin).readToEnd else IO.FS.readFile path
  let input ← read.toBaseIO
  -- Uvodni znacka BOM z editoru neni soucasti JSON, RFC 8259 ji dovoluje ignorovat.
  let text := input.map fun s => if s.startsWith "\uFEFF" then (s.drop 1).toString else s
  return (text.mapError (fun e => s!"nelze přečíst soubor {path}: {e}")) >>= fun content =>
    (Json.parse content).mapError fun e => s!"{path}: neplatný JSON ({e})"

/-- Stejna napoveda pri chybe pouziti i na vyslovnou zadost. -/
def usage : String := "\
Použití: lake exe alenka-model [--json | --data] SOUBOR.json
         lake exe alenka-model PŘÍKAZ [ARGUMENTY]

Roční výpočet
  Bez volby vypíše tabulku. Místo souboru lze uvést - pro standardní vstup.
  --json  Doklad s částkami, použitými pravidly, citacemi, větami a korekcemi
  --data  Částky a rozbalený vstup bez citací
  --epo  Podklady pro mapování formulářů v alenka epo
  --views Porovnání výkladů pro alenka vyklady
  kontrakty SOUBOR.json    Kontrola průběhu opcí a futures
  --bundle  Data a citace pro sestavení dokladu v alenka
  dukaz SOUBOR.json        Zdroj pro Lean, kterým jádro výsledky znovu ověří (pro alenka dukaz)
  rozbal SOUBOR.json       Jen dědění variant nebo let bez kontroly částek

Další výpočty
  propojene SOUBOR.json    Propojené osoby, domácnost, firmy a svěřenské fondy
  uroky SOUBOR.json        Odpočet úroků po společném omezení
  dppo SOUBOR.json         Daň firmy, odpisy, ztráty a zálohy
  sro SOUBOR.json          Mzda a dividenda v jednočlenné s.r.o.
  dph SOUBOR.json          DPH, doklady, registrace a přiznání
  nemovitosti SOUBOR.json  Daň z nemovitých věcí podle listů přiznání
  terminy SOUBOR.json      Lhůty přiznání, přehledů a plateb
  prehled SOUBOR.json      Řádky přehledu pro zdravotní pojišťovnu
  pausalni-zaloha ROK PÁSMO [--eet-off PŘÍJMY]
                           Měsíční záloha ve zvoleném pásmu
  hranice-zivnost ROK      Bod zvratu pro živnost a první pásmo
  radky                    Názvy řádků ročního výpočtu
  vety                     Veřejné věty a deklarace v jejich výrocích
  korekce                  Přehled korekcí a ověřených období
  -h, --help               Tato nápověda

V adresáři model/: lake exe alenka-model ../examples/varianty.json
Pro Markdown použijte ../alenka --help. Popis polí najdete v ../doc/vstup.md."

def main (args : List String) : IO UInt32 := do
  let commands := ["propojene", "uroky", "dppo", "sro", "terminy", "prehled", "dph", "nemovitosti", "rozbal", "kontrakty", "dukaz", "hranice-zivnost",
    "pausalni-zaloha", "radky", "korekce", "vety"]
  match args with
  | ["--help"] | ["-h"] =>
    IO.println usage
    return 0
  | [command, "--help"] | [command, "-h"] =>
    if commands.contains command then
      IO.println usage
      return 0
    IO.eprintln usage
    return 2
  | ["hranice-zivnost", year] =>
    let some p := year.toNat?.bind Params.ofYear? | IO.eprintln s!"chyba: nepodporovaný rok {year}"; return 1
    if p.period.year < 2021 then
      IO.eprintln "chyba: paušální režim je dostupný od roku 2021"
      return 1
    IO.println (Json.mkObj [("maximum", toJson (CzLaw.Zdp.PausalniRezim.tradeMaximum p)),
      ("hranice", toJson (CzLaw.Zdp.PausalniRezim.tradeCut p)),
      ("veta", toJson (toString ``CzLaw.Zdp.PausalniRezim.trade_flat_cheaper_iff))]).compress
    return 0
  | ["korekce"] =>
    IO.println (toJson (CzFixes.Formulare.Zdp.Dpfo.rules.map fun r => Json.mkObj [("id", toJson r.id),
      ("doklad", toJson (r.evidence 2026)), ("overenoProObdobi", toJson r.periods),
      ("dokladyPodleRoku", Json.mkObj (r.periods.map fun year => (toString year, toJson (r.evidence year))))])).compress
    return 0
  | ["vety"] => IO.println Proofs.catalogue; return 0
  | ["radky"] =>
    IO.println (toJson allRowLabels).compress
    return 0
  | ["dppo", path] | ["sro", path] | ["dph", path] | ["nemovitosti", path] | ["terminy", path] | ["prehled", path] | ["rozbal", path] | ["zmeny", path] | ["pripustnost", path] | ["broker", path] | ["kontrakty", path] | ["dukaz", path]
  | ["propojene", path] | ["--linked-epo", path] | ["--linked-bundle", path] | ["uroky", path] | ["--views", path] =>
    let parsed ← readJsonFile path
    match parsed >>= (match args.head? with
      | some "rozbal" => expandNamed
      | some "zmeny" => changedFields
      | some "pripustnost" => rejections
      | some "broker" => brokerPending
      | some "kontrakty" => Broker.inspectContracts
      | some "dukaz" => Certificate.command
      | some "--views" => fun value => do
        return (← Proofs.bundle (← compareViews value)).compress
      | some "propojene" => Linked.command
      | some "--linked-epo" => Linked.formsCommand
      | some "--linked-bundle" => fun value => do
        return (← Proofs.bundle (Json.mkObj [("data", ← Linked.run value)])).compress
      | some "uroky" => Linked.interestCommand
      | some "dppo" => Company.command
      | some "nemovitosti" => Property.command
      | some "sro" => companyBatch
      | some "terminy" => deadlinesCommand
      | some "prehled" => HealthReport.command
      | _ => vatCommand) with
    | .ok result => IO.println result; return 0
    | .error e => IO.eprintln s!"chyba: {InputNames.diagnostic (parsed.toOption.getD .null) e}"; return 1
  | "pausalni-zaloha" :: year :: band :: rest =>
    match advanceCommand year band rest with
    | .ok result => IO.println result; return 0
    | .error e => IO.eprintln s!"chyba: {e}"; return 1
  | [path] | ["--json", path] | ["--data", path] | ["--bundle", path] | ["--epo", path] =>
    if path.startsWith "-" && path != "-" || args.length == 1 && commands.contains path then
      if ["--json", "--data", "--bundle", "--epo", "--views"].contains path || commands.contains path then
        IO.eprintln s!"chyba: za {path} chybí argument"
      else
        IO.eprintln s!"chyba: neznámá volba {path}"
      IO.eprintln usage
      return 2
    let parsed ← readJsonFile path
    let result := parsed >>= fun value => assessAnnual value
    match result with
    | .ok (p, assessed, input) =>
      if args.length == 2 then
        if args.head? == some "--epo" then
          let input := if assessed.any (·.variant.broker.isSome) then
              input.setObjVal! "varianty" (toJson (assessed.map (·.variant.input)))
            else input
          let data := Json.mkObj [("vstup", input), ("vysledky", toJson (assessed.map (·.epo p)))]
          IO.println data.compress
          return 0
        let data := assessmentData p assessed
        if args.head? == some "--data" then IO.println (data.setObjVal! "vstup" input).compress; return 0
        let bundle ← IO.ofExcept (Proofs.bundle (Json.mkObj [("data", data)]))
        if args.head? == some "--bundle" then IO.println (bundle.setObjVal! "vstup" input).compress; return 0
        let bin := (← IO.appPath).parent.getD "."
        let script := bin / ".." / ".." / ".." / ".." / "tools" / "receipt.py"
        let result ← IO.Process.output { cmd := "python3", args := #["-B", script.toString] }
          (some bundle.compress)
        if result.exitCode != 0 then IO.eprint result.stderr; return result.exitCode
        IO.print result.stdout
        return 0
      let (taxVersion, healthVersion, pensionVersion) := match p.period with
        | .tax2020 => ("3. 11. 2020", "1. 6. 2020", "1. 6. 2020 a 1. 12. 2019")
        | .tax2021 => ("1. 10. 2021", "2. 8. 2021", "1. 1. a 9. 9. 2021")
        | .tax2022 => ("1. 10. 2022", "31. 8. 2022", "1. 1. a 1. 8. 2022")
        | .tax2023 => ("1. 10. 2023", "23. 9. 2023", "1. 2. a 1. 10. 2023")
        | .tax2024 => ("1. 8. 2024", "1. 7. 2024", "1. 7. a 19. 12. 2024")
        | .tax2025 => ("1. 10. 2025", "1. 7. 2025", "1. 7. a 1. 9. 2025")
        | .tax2026 => ("1. 8. 2026", "1. 11. 2026", "1. 11. 2026")
        | .tax2027 => ("1. 1. 2027", "1. 11. 2026", "1. 1. a 1. 7. 2027")
      let period := if p.assumed.isSome then s!"odhad roku {p.year} podle pravidel období {p.period.year}" else s!"za rok {p.year}"
      if let some a := p.assumed then
        IO.println s!"ODHAD: rok {p.year} nemá vyhlášené parametry. Předpoklad: průměrná mzda {a.averageWage} Kč, minimální mzda {a.minimumWage} Kč, rozhodný příjem dohody {a.agreementThreshold} Kč."
      let mode := if assessed.any (·.variant.forms) then "formulare" else "zadne"
      IO.println s!"Daň z příjmů fyzických osob {period} (zákon č. 586/1992 Sb., znění od {taxVersion}), korekce: {mode}"
      if assessed.any (·.health.isSome) then
        IO.println s!"Zdravotní pojistné OSVČ {period} (zákon č. 592/1992 Sb., znění od {healthVersion})"
      if assessed.any (·.pension.isSome) then
        IO.println s!"Důchodové pojistné OSVČ {period} (zákony č. 589/1992 Sb. a č. 155/1995 Sb., znění od {pensionVersion})"
      if assessed.any (·.flat.isSome) then
        IO.println s!"Paušální režim {period} (§ 2a, § 7a a § 38lk zákona č. 586/1992 Sb., pojistné podle zákonů č. 589/1992 Sb. a č. 592/1992 Sb.)"
      for (r, i) in assessed.zipIdx do
        if let some v := r.variant.view then
          IO.println s!"{i+1}. Hypotéza {v.spec.id} · {v.spec.title}. {v.spec.premise}"
          for note in v.limits do IO.println s!"  {note}"
        for c in r.variant.changes do
          let state := (c.state.map fun s => " / " ++ (toJson s).compress).getD ""
          let verified := if verifiedFor p c.rule then "" else " (neověřeno pro toto období)"
          IO.println s!"{i+1}. {c.rule.id} [{c.row}{state}]: {fmtAmount c.exact} -> {fmtAmount c.adjusted}{verified}"
      if assessed.any (!·.variant.changes.isEmpty) then
        printRowChanges (parsed.toOption.getD input) p assessed
      IO.println ""
      IO.print (table p assessed)
      return 0
    | .error e =>
      IO.eprintln s!"chyba: {InputNames.diagnostic (parsed.toOption.getD .null) e}"
      return 1
  | _ =>
    IO.eprintln usage
    return 2
