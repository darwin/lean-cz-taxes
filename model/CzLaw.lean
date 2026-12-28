import CzLaw.Basic
import CzLaw.Quote
import CzLaw.DanovyRad.Rounding.Quotes
import CzLaw.DanovyRad.Deadlines.Quotes
import CzLaw.DanovyRad.Deadlines.Theorems
import CzLaw.DanovyRad
import CzLaw.Dph.Registrace.Quotes
import CzLaw.Dph.Tuzemsko.Quotes
import CzLaw.Dph.Tuzemsko.Theorems
import CzLaw.Dph.MistoPlneni.Quotes
import CzLaw.Dph.PrijateSluzby.Quotes
import CzLaw.Dph.PoskytnuteSluzby.Quotes
import CzLaw.Dph.KontrolniHlaseni.Quotes
import CzLaw.Dph.Preneseni.Quotes
import CzLaw.Dph.Kraceni.Quotes
import CzLaw.Dph.Majetek.Quotes
import CzLaw.Dph.Pohledavky.Quotes
import CzLaw.Dph.NedobytnePohledavky.Quotes
import CzLaw.Dph.Zbozi.Quotes
import CzLaw.Dph.JednoSpravniMisto.Quotes
import CzLaw.Zdp.Dpfo.Params
import CzLaw.Zdp.Dpfo.Model
import CzLaw.Zdp.Dpfo.Theorems
import CzLaw.Zdp.Dpfo.Cliffs
import CzLaw.Zdp.Dpfo.Advances
import CzLaw.Zdp.Dpfo.Estimate
import CzLaw.Zdp.Dpfo.ForeignCredit
import CzLaw.Zdp.Dpfo.DividendChoice
import CzLaw.Zdp.Dpfo.RealEstate
import CzLaw.Zdp.Dpfo.Quotes
import CzLaw.ZdravotniPojistne.Osvc.Model
import CzLaw.ZdravotniPojistne.Osvc.Theorems
import CzLaw.ZdravotniPojistne.Osvc.Quotes
import CzLaw.ZdravotniPojistne.Obzp.Quotes
import CzLaw.SocialniPojistne.Osvc.Model
import CzLaw.SocialniPojistne.Osvc.Theorems
import CzLaw.SocialniPojistne.Osvc.Advances
import CzLaw.SocialniPojistne.Osvc.Quotes
import CzLaw.Zdp.PausalniRezim.Band
import CzLaw.Zdp.PausalniRezim.Model
import CzLaw.Zdp.PausalniRezim.Theorems
import CzLaw.Zdp.PausalniRezim.BreakEven
import CzLaw.Zdp.PausalniRezim.TradeBoundary
import CzLaw.Zdp.PausalniRezim.Quotes

import CzLaw.Zdp.Dppo.Quotes
import CzLaw.Zdp.Dppo.Theorems
import CzLaw.Zdp.Dppo.LegalForm
import CzLaw.Zdp.Odpisy.Theorems
import CzLaw.Zdp.Odpisy.Quotes
import CzLaw.Zdp.Mzdy.Quotes
import CzLaw.Zdp.Mzdy.Theorems
import CzLaw.SocialniPojistne.Zamestnanec.Quotes
import CzLaw.ZdravotniPojistne.Zamestnanec.Quotes
import CzLaw.UrazovePojisteni.Zamestnavatel.Quotes
import CzLaw.SporeniNaStari.PovinnyPrispevek.Quotes
import CzLaw.Dnv.Osvobozeni.Quotes
import CzLaw.Dnv.Priznani.Quotes
import CzLaw.Dnv.Vypocet.Quotes

namespace CzLaw

/-- Citace temat v poradi exportu cele knihovny. -/
def allQuotes : List Quote := [
  DanovyRad.Rounding.quotes,
  DanovyRad.Deadlines.quotes,
  Zdp.Dpfo.quotes,
  ZdravotniPojistne.Osvc.quotes,
  SocialniPojistne.Osvc.quotes,
  Zdp.PausalniRezim.quotes,
  ZdravotniPojistne.Obzp.quotes,
  Dph.Registrace.quotes,
  Dph.Tuzemsko.quotes,
  Dph.MistoPlneni.quotes,
  Dph.PrijateSluzby.quotes,
  Dph.PoskytnuteSluzby.quotes,
  Dph.KontrolniHlaseni.quotes,
  Dph.Preneseni.quotes,
  Dph.Kraceni.quotes,
  Dph.Majetek.quotes,
  Dph.Pohledavky.quotes,
  Dph.NedobytnePohledavky.quotes,
  Dph.Zbozi.quotes,
  Dph.JednoSpravniMisto.quotes,
  Zdp.Odpisy.quotes,
  Zdp.Mzdy.quotes,
  Zdp.Dppo.quotes,
  SocialniPojistne.Zamestnanec.quotes,
  ZdravotniPojistne.Zamestnanec.quotes,
  UrazovePojisteni.Zamestnavatel.quotes,
  SporeniNaStari.PovinnyPrispevek.quotes,
  Dnv.Vypocet.quotes,
  Dnv.Osvobozeni.quotes,
  Dnv.Priznani.quotes
].flatten

/-- Hodnoty ciselnych deklaraci `law_rule`, ktere `tools/check_quotes.py` hleda v jejich citacich. -/
def lawValues : List (String × List SourceValue) := law_values%

/-- Definice, jejiz komentar zacina paragrafem, tvrdi, ze ustanoveni pocita, a patri mezi pravidla s citaci. -/
def claimsProvision (name : Lean.Name) : Lean.CoreM Bool := do
  let env ← Lean.getEnv
  unless env.find? name matches some (.defnInfo _) && !env.isProjectionFn name do return false
  return ((← Lean.findDocString? env name).getD "").trimAsciiStart.startsWith "§"

/-- Kazda deklarace `law_rule` ma citaci a vypocet ma citaci druhu rule. Predpoklad roku bez
vyhlasenych parametru pravidlem neni: nesmi nest `law_rule` ani citaci. -/
def checkLawRules : Lean.CoreM Unit := do
  let env ← Lean.getEnv
  for lib in [`CzFixes, `CzViews, `CzForms, `CzTax] do
    if env.header.moduleNames.any lib.isPrefixOf then throwError "CzLaw nesmi zaviset na {lib}"
  let mut covered : Lean.NameSet := {}
  let mut supported : Lean.NameSet := {}
  for q in allQuotes do
    if q.ids.isEmpty || q.text.trimAscii.isEmpty then
      throwError "Prazdny seznam deklaraci nebo prazdna citace: {q.path}"
    for id in q.ids do
      unless env.contains id do throwError "Neznama deklarace v citaci: {id}"
      covered := covered.insert id
      if q.kind.isRule then supported := supported.insert id
  for (name, _) in env.constants.toList do
    if (`CzLaw.Zdp.Dpfo.Assumption).isPrefixOf name || name == `CzLaw.Zdp.Dpfo.Params.estimate then
      if lawRule.hasTag env name || covered.contains name then
        throwError "Predpoklad {name} nesmi nest law_rule ani citaci"
    if (`CzLaw).isPrefixOf name && lawRule.hasTag env name then
      unless covered.contains name do throwError "Chybi citace pro {name}"
      -- Struktura a jeji pole nesou data, vystaci si s podminkou vstupu. Vypocet potrebuje oporu.
      unless supported.contains name || Lean.isStructure env name || env.isProjectionFn name do
        throwError "Chybi citace druhu rule pro {name}"
    else if (`CzLaw).isPrefixOf name && (← claimsProvision name) then
      throwError "Definice {name} pocita ustanoveni bez law_rule"

run_cmd Lean.Elab.Command.liftCoreM checkLawRules

end CzLaw
