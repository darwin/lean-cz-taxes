import CzTax.Vat.Corrections

namespace CzTax.Vat

open Lean (Json toJson)
open Std.Time CzLaw.Dph.Tuzemsko CzLaw.DanovyRad.Deadlines

def register (a : InputObj) (year : Nat) (turns : List Turn) : Except String Status := do
  let opening ← optionalDate a "platceOd"
  let decision ← optionalDate a "rozhodnuti"
  let election ← optionalDate a "volba"
  if opening.isSome && decision.isSome then throw s!"{a.path}: zadejte jen platceOd nebo rozhodnuti"
  let mut prior := opening
  let mut deferred := false
  let mut result := status year [] prior none none false
  for y in [2025:year + 1] do
    result := status y turns prior decision election deferred
    prior := result.start
    deferred := result.exempt
  return result

def statusJson (s : Status) (date : PlainDate) : Json :=
  let r := s.turnover
  Json.mkObj [("keDni", toJson (toString date)), ("platce", toJson (active s.start date)),
    ("platceOd", dateJson s.start), ("obrat", money r.turnover), ("nizsi", dateJson r.lowerCrossing),
    ("vyssi", dateJson r.upperCrossing), ("volbaVcas", toJson s.early), ("jenBezNaroku", toJson s.exempt),
    ("povinnostOd", dateJson s.first), ("prihlaskaDo", dateJson (s.first.map application)),
    ("druhaPrihlaskaDo", dateJson (s.second.map application))]

def regime (a : InputObj) (year : Nat) (start : Option PlainDate) : Except String Regime := do
  let q ← flag a "ctvrtletne"
  let r : Regime := {
    year, quarterly := q, kept := ← flag a "pokracovani", group := ← flag a "skupina",
    turnover := ← if q then requiredMoney a "minulyObrat" else centAmount a "minulyObrat",
    notified := ← optionalDate a "oznameno", unreliable := ← optionalDate a "nespolehlivyOd",
    exception := ← flag a "vyjimka" }
  if q && !start.any (admissible r) then
    throw s!"{a.path}.ctvrtletne: ověřte rok registrace, obrat, skupinu, spolehlivost a včasné oznámení"
  return r

structure Transfer where
  period : PlainDate
  date : PlainDate
  paid : Rat
  refund : Rat

def transfers (a : InputObj) : Except String (List Transfer) := do
  let rows ← a.entries "vyporadani" ["obdobi", "datum", "odvod", "vratka"]
  rows.mapM fun x => do
    let paid ← centAmount x "odvod"
    let refund ← centAmount x "vratka"
    if (paid == 0) == (refund == 0) then throw s!"{x.path}: uveďte právě jeden kladný odvod či vratku"
    return ⟨← requiredDate x "obdobi", ← requiredDate x "datum", paid, refund⟩

def rowJson (rs : List Record) (n : Nat) : Json :=
  let x := lineAmount rs n
  Json.mkObj [("zaklad", toJson (rounded x.base)), ("dan", toJson (rounded x.tax)),
    ("doklady", toJson ((rs.filter (fun r => line r == n)).map recordJson))]

def returnJson (records : List Record) (payments : List Transfer) (p : Period) : Json :=
  let rs := records.filter (p.contains ·.date)
  let r := balance rs
  let before := balance (rs.filter (·.source != "chyba"))
  let movements := payments.filter (p.contains ·.period)
  let lines := [1, 2, 40, 41].map fun n => (toString n, rowJson rs n)
  Json.mkObj (periodFields p ++ [
    ("radky", Json.mkObj (lines ++ [("46", toJson r.deducted), ("62", toJson r.output), ("63", toJson r.deducted),
      ("64", toJson r.own), ("65", toJson r.excess)])), ("vystup", toJson r.output),
    ("odpocet", toJson r.deducted), ("vlastniDan", toJson r.own), ("nadmernyOdpocet", toJson r.excess),
    ("predOpravouChyb", toJson (before.output - before.deducted)),
    ("zmenaDodatecnym", toJson (r.output - r.deducted - (before.output - before.deducted))),
    ("lhuta", deadlineJson (deadline p) ``deadline "§ 101 ZDPH, § 136 odst. 4 a § 135 odst. 3 DŘ"),
    ("odvedeno", money (movements.map (·.paid)).sum), ("vraceno", money (movements.map (·.refund)).sum)])

end CzTax.Vat
