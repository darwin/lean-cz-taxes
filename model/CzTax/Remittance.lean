import CzLaw.SocialniPojistne.Zamestnanec.Remittance
import CzLaw.SporeniNaStari.PovinnyPrispevek.Model
import CzLaw.UrazovePojisteni.Zamestnavatel.Model
import CzLaw.Zdp.Mzdy.Remittance
import CzLaw.ZdravotniPojistne.Zamestnanec.Remittance
import CzTax.Input

/-! Splatnosti mzdovych odvodu spolecne pro lhuty roku i pro propojenou firmu. -/

namespace CzTax
open Lean CzLaw.Zdp.Dpfo

inductive RemittanceKind where
  | social | health | advance | withholding | savings
  deriving BEq, DecidableEq

def RemittanceKind.all : List RemittanceKind := [.social, .health, .advance, .withholding, .savings]

def RemittanceKind.name : RemittanceKind → String
  | .social => "socialni"
  | .health => "zdravotni"
  | .advance => "zalohy"
  | .withholding => "srazky"
  | .savings => "sporeni"

/-- Od roku 2027 patri dan z malych prijmu do zaloh (§ 6 odst. 4). Povinny prispevek na sporeni plati od roku 2026. -/
def RemittanceKind.applies (p : Params) (k : RemittanceKind) : Bool :=
  !(k == .withholding && p.period.from2027) && !(k == .savings && p.year < 2026)

/-- Splatnost odvodu ze mzdy za dany mesic. -/
def RemittanceKind.dueJson (k : RemittanceKind) (p : Params) (month : Nat) (extra : List (String × Json) := []) : Json :=
  match k with
  | .social => deadlineJson (CzLaw.SocialniPojistne.Zamestnanec.premiumDueDay p.year month)
      ``CzLaw.SocialniPojistne.Zamestnanec.premiumDueDay "§ 9 odst. 1 zákona č. 589/1992 Sb." extra
  | .health => deadlineJson (CzLaw.ZdravotniPojistne.Zamestnanec.premiumDueDay p.year month)
      ``CzLaw.ZdravotniPojistne.Zamestnanec.premiumDueDay "§ 5 odst. 2 zákona č. 592/1992 Sb." extra
  | .advance => deadlineJson (CzLaw.Zdp.Mzdy.wageAdvanceDue p.year month) ``CzLaw.Zdp.Mzdy.wageAdvanceDue
      (if p.period.from2027 then "§ 38hb" else "§ 38h odst. 10") extra
  | .withholding => deadlineJson (CzLaw.Zdp.Mzdy.wageWithholdingDue p.year month) ``CzLaw.Zdp.Mzdy.wageWithholdingDue
      "§ 38d odst. 3" extra
  | .savings => deadlineJson (CzLaw.SporeniNaStari.PovinnyPrispevek.dueDay p.year month)
      ``CzLaw.SporeniNaStari.PovinnyPrispevek.dueDay "§ 3 odst. 3 zákona č. 324/2025 Sb." extra

/-- Splatnost ctvrtletniho pojisteni odpovednosti zamestnavatele. -/
def accidentDueJson (due : CzLaw.DanovyRad.Deadlines.Deadline) (extra : List (String × Json) := []) : Json :=
  deadlineJson due ``CzLaw.UrazovePojisteni.Zamestnavatel.dueDay "§ 12 odst. 3 vyhlášky č. 125/1993 Sb." extra

end CzTax
