# CzTax – od vstupního JSON k výsledku

Knihovna [`CzTax`](../CzTax.lean) v Leanu 4 načte [roční vstup](../../doc/vstup.md), rozbalí odvozené
varianty a pro každou osobu sestaví výpočet z pravidel [`CzLaw`](../CzLaw/README.md). Ve výchozím
režimu zapojí i [korekce podle formulářů](../CzFixes/README.md). Ze stejného výsledku vzniká
tabulka příkazu [`alenka-model`](../Main.lean) i data pro [doklad s citacemi](../../doc/vystup.md#doklad-v-json).

Knihovna také načítá samostatné vstupy pro [DPPO](../../doc/dppo.md), [výplatu zisku](../../doc/plany.md#výplata-ze-sro),
[DPH](../../doc/dph.md) a [daň z nemovitých věcí](../../doc/nemovitosti.md). Evidence v Markdownu spočítají `alenka dph`
a `alenka nemovitosti`. [HealthReport.lean](HealthReport.lean) předává vyplněné řádky přehledu pro zdravotní pojišťovnu
knihovně [`CzForms`](../CzForms/README.md) a k nové záloze přidá částku podle zákona.

## Propojené subjekty

Příkaz `alenka-model propojene` v [Linked.lean](Linked.lean) rozbalí varianty a páruje výsledky podle ID.
[Inputs.lean](Linked/Inputs.lean) ověří deklarace a odkazy.
[Households.lean](Linked/Households.lean) rozdělí měsíce nároků a úroky mezi členy domácností.
[Payments.lean](Linked/Payments.lean) propojí příjemce s plátci a předá výsledek po mzdách do DPPO.
[Vat.lean](Linked/Vat.lean) přiřadí evidenci DPH jednotlivým plátcům a zkontroluje obě strany obchodu.
[International.lean](Linked/International.lean) přiřadí přeshraniční převod a srážku příjemci.
[Trusts.lean](Linked/Trusts.lean) sleduje role, zisk a jednotlivé zdroje ostatního majetku fondu.
[People.lean](Linked/People.lean) sestaví zaměstnání, zavolá roční výpočet a vrátí plátcům náklady.
[Remittances.lean](Linked/Remittances.lean) složí měsíční odvody firmy a porovná je s úhradami.
[Accident.lean](Linked/Accident.lean) vybere sazbu úrazového pojištění a sečte čtvrtletní základy zaměstnanců.
[Survey.lean](Linked/Survey.lean) ověří průzkum a rozvine nabídky nad stejným základem.
[Decision.lean](Linked/Decision.lean) vybere nejnižší výplaty splňující cíl a dokazuje optimalitu společných vítězů.
Z kořene repozitáře připravíte vstup příkazem `./alenka preloz examples/scenare/spolecnik.md`.

## Jak výpočet spustit

V adresáři `model/` spusťte `lake build`. Máte-li už [JSON s variantami](../../examples/varianty.json),
předejte ho přímo příkazu `alenka-model`. [Scénář v Markdownu](../../examples/scenare/osvc.md) nejprve přeloží
`alenka preloz`. S pomlčkou místo cesty k souboru čte `alenka-model` JSON ze standardního vstupu.

```bash
lake exe alenka-model ../examples/varianty.json
../alenka preloz ../examples/scenare/osvc.md | .lake/build/bin/alenka-model -
```

| Co chcete zjistit | Jaký výstup použít |
| --- | --- |
| Jak se liší jednotlivé řádky výpočtu? | Bez přepínače dostanete [tabulku](../../examples/varianty.txt) se sloupcem pro každou osobu. |
| Jaké hodnoty převzala varianta ze základu? | `alenka-model --data` vrátí rozbalený `vstup`, vypočtené částky a u odvozené varianty i `rozdilProtiZakladu`. |
| O která ustanovení se výsledek opírá? | `alenka-model --json` vrátí [doklad s citacemi a větami](../../tools/receipt.py). Pro přímý přístup k podkladům slouží `--bundle`. |
| Které vlastnosti ověřil Lean? | `alenka-model vety` vrátí celý katalog. Doklad obsahuje [výběr pro použitá pravidla](../../doc/vystup.md#věty-k-použitým-pravidlům). |

Pro kontrolu, zda jsou údaje pro zamýšlené srovnání úplné, použijte
[`alenka over` s volbami `--ucel` a `--striktni`](../../doc/scenare.md#stačí-údaje-pro-moji-otázku).
Například pojistné, které model pro daný vstup nepočítal, má v `castky` hodnotu `null`
a do součtu odvodů nevstoupí.

## Proč zbude jiná částka, když odvody zůstaly stejné?

Živnostník uplatňuje výdaje procentem z příjmů. V evidenci plateb našel dalších 10 000 Kč,
které už zaplatil. V [odvozené variantě](../../doc/vstup.md#varianta-ze-základu) proto opraví jen
`tok.zaplaceno`. Příjmy, způsob uplatnění výdajů i údaje pro pojistné převezme z plánu.
Příklad můžete uložit do souboru `Platby.lean` a spustit příkazem `lake env lean Platby.lean`.

<!-- overit -->
```lean
import CzTax

open Lean CzTax

def comparePayments : Except String (String × Int × Option Int) := do
  let input := json% {
    "rok": 2026,
    "varianty": [
      {"nazev": "Plán",
       "osvc": {"zivnost": 1500000, "vydaje": "pausal"},
       "pojistne": {"zdravotniMinimumMesicu": 12, "duchodoveHlavniMesicu": 12},
       "tok": {"prijato": 1500000, "zaplaceno": 1000000}},
      {"nazev": "Po opravě", "zaklad": "Plán", "tok": {"zaplaceno": 1010000}}
    ]}
  let (p, variants, _) ← parseVariants input
  let results ← variants.mapM (·.assess p)
  let [_, second] := results | throw "Očekávám dvě varianty."
  let some change := baseDifference results second | throw "Chybí základ."
  return change

#eval comparePayments
#guard comparePayments.toOption == some ("Plán", 0, some (-10000))
```

Funkce `baseDifference` vrátí název základu, změnu odvodů a změnu částky, která zbude.
Oproti plánu zůstaly odvody stejné a zbude o **10 000 Kč** méně.
Pokud by některá varianta neměla zadaný `tok`, na místě posledního údaje by bylo `none`.
Příkaz `#guard` ověří výsledek při každém běhu [`just check-docs`](../../doc/overeni.md#kontrola-dokumentace).

## Kde hledat v kódu

| Modul | Co v něm najdete |
| --- | --- |
| [`InputNames.lean`](InputNames.lean) | Převod názvů podle [katalogu polí](../../doc/gramatika/katalog-v1.json) před děděním včetně cest v průzkumech. |
| [`Input.lean`](Input.lean) | Kontrolu polí JSON, načtení částek, údajů poplatníka a parametrů odhadu. |
| [`Profile.lean`](Profile.lean) | Strukturu `Variant`, pojistné, paušální režim a zaplacené zálohy. |
| [`Employment.lean`](Employment.lean) | Mzdy, DPP a rozpis pracovních vztahů, souběhy a podklady pro pojistné. |
| [`Broker.lean`](Broker.lean) | Načtení výpisu brokera, [přepočty měn](Broker/Money.lean), [kontrola zůstatků](Broker/Cash.lean), [události derivátů](Broker/Contracts.lean) a přiřazení plateb k ročním částkám. |
| [`CreditInput.lean`](CreditInput.lean) | Přesné úhrny za stát z výpisu či ručního zápočtu, zachování potvrzených částek a příprava jednotlivých větví. |
| [`Inheritance.lean`](Inheritance.lean) | Dědění vstupu z varianty v `zaklad` a z předchozího roku řady podle pole `neprenasiSe` v [katalogu](../../doc/gramatika/katalog-v1.json). |
| [`Changes.lean`](Changes.lean) | [Změny proti základu](../../doc/scenare.md#změny-proti-základu) o částku, podíl nebo dobu. Druh změny, meze a přesnost určuje typ pole v katalogu. |
| [`ListChanges.lean`](ListChanges.lean) | [Změny v seznamu](../../doc/scenare.md#změny-v-seznamu). Najde vybrané řádky v základu, odmítne nejednoznačný výběr i dvojí změnu a k novému seznamu vrátí původ jeho částí. |
| [`Composition.lean`](Composition.lean) | [Skládání variant](../../doc/scenare.md#skládání-variant). Připojí k základu vlastní řádky dalších variant, sečte pevné posuny a rozpor vrátí jako střet, který musí rozhodnout uživatel. |
| [`Variants.lean`](Variants.lean) | `parseVariants` vybírá rok, rozbaluje `zaklad`, připravuje korekce a při spolupráci rozdělí jeden vstup mezi dvě osoby. Při neznámém klíči dohledá další překlepy v ročním vstupu podle [katalogu polí](../../doc/gramatika/katalog-v1.json) přiloženého při sestavení. |
| [`Assessment.lean`](Assessment.lean) | `Variant.assess` sestaví roční výsledek. `Assessment.totals` vrací odvody a částku, která po nich zbude, `baseDifference` je porovná se základem. |
| [`Rows.lean`](Rows.lean) | Názvy a hodnoty řádků pro tabulku i JSON. Jejich seznam vypíše `lake exe alenka-model radky`. |
| [`Format.lean`](Format.lean) | Zápis částek a zarovnání sloupců v textové tabulce. |
| [`Data.lean`](Data.lean) | `assessmentData` spojí částky, platby, hranice, skupiny pravidel a provedené korekce. |
| [`ViewInput.lean`](ViewInput.lean) a [`Views.lean`](Views.lean) | Ověření skupin a uložené volby po dědění, dosazení výkladu před korekcemi a opakování celého ročního výpočtu pro každou kombinaci. Příkaz `alenka-model pripustnost` vrátí chybu každé varianty zvlášť, aby jediná nepřípustná kombinace [průzkumu](../../doc/scenare.md#průzkum-celých-variant) nezastavila ostatní. |
| [`Proofs.lean`](Proofs.lean) | Katalog veřejných vět podle [rozhodnutí 0027](../../doc/rozhodnuti/0027-2026-12-20-vety-v-dokladu.md). |
| [`Certificate.lean`](Certificate.lean) | Zdrojový soubor pro [důkaz výpočtu](../../doc/vystup.md#důkaz-výpočtu). Ke vstupu varianty zapíše volání pravidel a výsledek z tabulky. |
| [`Epo.lean`](Epo.lean) | `alenka-model --epo` vrací částky z ročního výsledku pro [mapu řádků](../../tools/epo_fields.py). [Příkazy EPO](../../doc/epo.md) řeší výběr varianty, XML i návod. |
| [`Commands.lean`](Commands.lean) | Paušální zálohy, lhůty a výpočet `sro` včetně hledání mzdy. |
| [`Remittance.lean`](Remittance.lean) | Druhy mzdových odvodů a jejich splatnost společná pro `terminy` a propojenou firmu. |
| [`Company.lean`](Company.lean) | Vstup a výsledek `dppo` včetně úprav a odpisů společných s `sro`. |
| [`Vat.lean`](Vat.lean) | Evidence DPH a peněžní tok. Podmoduly načítají [doklady](Vat/Input.lean), [prodeje](Vat/Sales.lean), [nákupy](Vat/Purchases.lean), [služby](Vat/CrossBorder.lean) a [zboží přes hranice](Vat/Goods.lean), [prodej na dálku](Vat/Distance.lean), [podklady pro přenesení](Vat/Reverse.lean) a [opravy](Vat/Corrections.lean), počítají [odpočet z nezaplacených nákupů](Vat/Overdue.lean) a [daň z nezaplacených prodejů](Vat/BadDebt.lean) a sestavují [přiznání a souhrnná hlášení](Vat/Returns.lean) i [kontrolní hlášení](Vat/Statement.lean) a [přiznání OSS](Vat/OneStop.lean). |
| [`Property.lean`](Property.lean) | Evidence nemovitostí, rozdělení na výpočtové listy a jejich řádky v přiznání. |

Samotnou knihovnu sestavíte příkazem `lake build CzTax`. Jak na roční výpočet navazují
[přenosy mezi roky, doklad a zpráva](../../doc/vyvoj.md#od-scénáře-k-dokladu), ukazuje schéma projektu.
