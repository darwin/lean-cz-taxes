# Jak číst výsledky

[Dokumentace](README.md) · [První výpočet](rychly-start.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md)

Nejdřív si ujasněte, na kterou otázku hledáte odpověď. V [terminálu](scenare.md#výstup-v-terminálu)
má každá varianta nebo spolupracující osoba v přehledu `alenka spocitej` vlastní řádek.
Ve výpisu `--plain` a v tabulce `alenka-model` má vlastní sloupec. Částky jsou v Kč.

| Otázka | V dokladu hledejte | Jak výsledek číst |
| --- | --- | --- |
| Kolik vyšla daň za celý rok? | `castky.danPoBonusu` | Roční daň po započtení nároku na bonus, před vypořádáním plateb |
| Kolik činí daň včetně srážek mimo přiznání? | `kontrola.polozky[].hodnota` s `--ucel dan-celkem` | Přičte daň z dohod a mezd, která zůstala mimo přiznání. [Zahrnutí srážky do přiznání](vstup/prijmy.md#zahrnutí-srážky-do-přiznání) |
| Kolik zbývá doplatit? | `platby.doplatekDane` | Kladná částka je doplatek, záporná přeplatek. Pojistná mají vlastní vypořádání. |
| Kolik zaplatím příště? | `platby.zalohyDalsiObdobi` | Budoucí zálohy jsou oddělené od zaplacených záloh. Zkontrolujte i [lhůtu](nastroje.md#platební-kalendář). |
| Kolik mi vyplatí jednotliví zaměstnavatelé? | `prace.vyplaty[].ciste` | [Rozpis za měsíc a plátce](vstup/prijmy.md#více-vztahů-a-dpč) uvádí i daň, pojistné a náklad zaměstnavatele. |
| Kolik mě stojí daň a pojistné dohromady? | `castky.odvody` | Součet jen těch složek, které v dané variantě model spočítal |
| Kolik mi zbude? | `castky.tokPoOdvodech` | Přijaté peníze minus zaplacené peníze a roční odvody plus `prace.vraceno` |

Před porovnáním ověřte [úplnost pro vybranou otázku](scenare.md#stačí-údaje-pro-moji-otázku).
Například `./alenka over doc/vystup.md --ucel doplatek` u první varianty níže upozorní na chybějící zálohy.

## Stručný výsledek pro agenta

```bash
./alenka spocitej examples/scenare/osvc.md --ucel tok --striktni --souhrn --json
./alenka spocitej examples/scenare/dite.md --subjekt rodina --ucel dan --souhrn --json
```

Volba `--souhrn` s `--json` vrátí `cz-tax.summary/1` pro roční i propojený plán.
Přečtěte nejdřív `kontrola`. Odpovídá úplnému `spocitej --json` včetně vynechaných variant a upozornění.
Položky `vysledky` mají stejné pořadí jako `kontrola.polozky`. Rozhodující částka je `hodnota` pro daný účel.
Při `uplne = false` jde nanejvýš o dílčí výsledek. Pořadí vyvozujte jen ze srovnatelných položek.

- U odvozené varianty je `rozdil` změna vybrané částky proti `zaklad`. Nula znamená shodu.
  Při chybějícím či nesrovnatelném základu rozdíl chybí nebo je `null`. U [stejné roční mzdy](scenare.md#když-znám-jen-roční-mzdu)
  ho najdete i při neúplných odvodech.
  `zmenenaPole` označuje změny vstupů. U samostatné DPFO se spoluprací je najdete u hlavní osoby.
  Původní a nové hodnoty poskytne `porovnej --json`.
- U jednotlivce rozlišujte `castky`, `zakladDane` a `doplatky`. Při neúplných odvodech
  jsou v `castky` prázdné `odvody` i `tokPoOdvodech`. Podle situace se přidají podmínky, ID korekcí,
  jejich ověření a revize výkladů. V propojeném plánu jsou tyto údaje u členů v `osoby`.
- V průzkumu čtěte [`matice`](#průzkum-celých-variant), u cíle nejnižší výplaty `rozhodnuti`. Zkouší-li průzkum
  v propojeném plánu jen hodnoty polí, najdete navíc `volby`, `skupiny` a případné `chybyVoleb`.

Souhrn vynechává výpočetní řádky, původ polí, texty pravidel a důkazy. Pro jejich kontrolu použijte
plný doklad bez `--souhrn`. Oba výstupy mohou obsahovat soukromé údaje. Volba subjektu pouze vybírá,
koho porovnat. Souhrn nekombinujte s `--detail` ani `--vety`.

## Proč přeplatek nesnižuje roční daň

Tento návod lze přímo spustit. Zaměstnanec má roční hrubou mzdu 600 000 Kč.
Sledujeme jen daň a její vypořádání. Do druhé varianty doplníme údaj z potvrzení zaměstnavatele.

```alenka
verze 1
rok 2026
varianta "Jen mzda"
    zamestnani = 600 000 Kč

varianta "Znám sražené zálohy" z "Jen mzda"
    platbyDane.srazeneZalohy = 60 000 Kč
```

<!-- overit -->
```bash
./alenka spocitej doc/vystup.md --ucel dan --striktni
./alenka spocitej doc/vystup.md --ucel doplatek
./alenka porovnej doc/vystup.md --ucel dan --striktni
```

| Ve výstupu | Jen mzda | Znám sražené zálohy |
| --- | ---: | ---: |
| Daň po bonusu | 59 160 Kč | 59 160 Kč |
| Doplatek nebo přeplatek DPFO na řádku 91 | – | −840 Kč |

Na zálohách už zaměstnanec odvedl o 840 Kč více. Proto se ve druhé variantě objeví přeplatek.
Rozdíl roční daně je **0 Kč**. Kolik zbude, nelze porovnat, protože v obou variantách chybí `tok`.
Roční `zamestnani` navíc neobsahuje podklady k výpočtu pojistného zaměstnance.
Pro ně použijte [měsíční mzdy](vstup/prijmy.md#zaměstnání-a-dohody).

## Jak vznikl doplatek

V [uzavřeném plánu živnostníka](../examples/denik/2026/plan.md) vyjde roční daň po bonusu
33 783 Kč. Na zálohách už zaplatil 28 200 Kč. **Zbývá doplatit 5 583 Kč.**

<!-- overit -->
```bash
./alenka spocitej examples/denik/2026/plan.md --varianta "Skutečnost" --ucel doplatek --striktni
```

V terminálu uvidíte vedle výsledku i rozpis. V [HTML zprávě](nastroje.md#zpráva-o-variantách)
ho najdete pod **Jak vyšel výsledek** v tabulce **Vypořádání DPFO**. Přes **Ukázat podklady** zjistíte
zdroj a datum potvrzení, pokud jste je uvedli. Rozpis se zobrazí jen tehdy, když z podkladů
lze doložit celé saldo. Případné doplatky zdravotního a důchodového pojistného se řeší zvlášť.

## Kdy zbude víc peněz

[Živnostník](../examples/scenare/osvc.md) v obou variantách získal 1 500 000 Kč a zaplatil 1 000 000 Kč.
Ve variantě se skutečnými výdaji činí odvody 164 124 Kč. Zbývá tedy **335 876 Kč**.
Při výdajovém paušálu se v daňovém výpočtu změní výdaje, ale zaplacený milion pořád patří do `tok.zaplaceno`.

Zkontrolujte, které složky pojistného mají částku. Když porovnáváte různé varianty,
potřebujete stejný rozsah výpočtu. Výsledek přiřazuje odvody k roku, jehož se týkají.
[Platební kalendář](nastroje.md#platební-kalendář) odpoví, kdy budou skutečně splatné.

U [dvou DPP](../examples/scenare/prace.md) porovnejte lednové výplaty s tím, kolik zbude za celý rok.
V `castky.odvody` je i daň ponechaná mimo přiznání (`danDppMimoPriznani` a `danMzdyMimoPriznani`).
U sociálního pojištění zaměstnance rozlišujte vypočtený přeplatek `prace.preplatek` a přijatou
vratku `prace.vraceno`. Víc zbude jen po vratce, která opravdu přišla. [Co zadat do příjmů](vstup/platby.md#přijaté-a-zaplacené-peníze)

## Nula, chybějící údaj a pomlčka

| Kde | Zápis | Význam |
| --- | --- | --- |
| Vstup | `0` | Znáte hodnotu a je nulová. Například nula měsíců zdravotního minima stále vyvolá výpočet pojistného OSVČ. |
| Markdown | `?` | Čekáte na údaj. [Volba `--pripravene`](scenare.md#výběr-ročních-variant) umožní spočítat ostatní varianty. |
| Markdown | `~36 000 Kč` | Odhad, se kterým se počítá. `otazky` ho uvede mezi údaji k potvrzení. |
| Vstup | vynechané pole | Může se zdědit, použít [výchozí hodnotu](vstup.md#výchozí-hodnoty) nebo vynechat část výpočtu. |
| Odvozená varianta | `odeber tok` | Odstraní zděděný objekt. V JSON změn tomu odpovídá `"tok": null`. |
| Výstup | pomlčka nebo `null` | Údaj se neuplatní nebo ho nelze určit. V seznamu změn může na jedné straně pole chybět. |
| Výstup | `0` | Vypočtená nula, například nulový rozdíl odvodů výše |

## Od otázky k podkladu

1. `over` ověří zápis a přípustnost vstupů. Správnost částek ověřujete vy.
2. `ukaz` dohledá soubor a řádek každého zadaného pole před případnou korekcí.
3. `porovnej --detail` porovná změněná pole i výsledky s přímým základem. U samostatných variant použijte `spocitej`.
4. `spocitej --json` přidá doklad. U řady let začněte `roky --json` a projděte i `prenosy`, `ztraty` a `poznamky`.
5. Pro další návštěvu můžete [uložit snímek](podklady.md#snímek-výpočtu) včetně vstupu a verze modelu.

<!-- overit -->
```bash
./alenka over examples/scenare/domacnost.md --ucel dan --striktni
./alenka ukaz examples/scenare/domacnost.md
./alenka porovnej examples/scenare/domacnost.md --ucel dan --striktni
./alenka spocitej examples/scenare/domacnost.md --ucel dan --striktni --json
```

U [prodeje cenných papírů](pribehy.md#2-zaměstnání-děti-hypotéka-a-prodej-cenných-papírů)
uvidíte pod `puvod` stejné úroky i děti, ale dvě ceny. V `radky` si všimněte osvobozených příjmů
a dílčího základu § 10. Příkaz `porovnej` ukáže u druhé ceny zvýšení daně o 7 500 Kč.
Na srovnání všech odvodů chybějí měsíční mzdy.

## Co předat dalšímu programu

| Potřebujete | Příkaz | Co dostanete |
| --- | --- | --- |
| Zadání | `./alenka preloz scénář.md` | Vstupní JSON, včetně odkazů na základy |
| Zadání k další úpravě v češtině | `./alenka preloz scénář.md --ceske-nazvy` | Stejné zadání s českými názvy polí a voleb |
| Původ vstupu | `./alenka ukaz scénář.md --json` | Rozbalená pole a jejich zdrojová místa |
| Částky bez citací | `model/.lake/build/bin/alenka-model --data vstup.json` | Výsledky i rozbalený `vstup` |
| Vysvětlení | `./alenka spocitej scénář.md --json` nebo `model/.lake/build/bin/alenka-model --json vstup.json` | Roční doklad včetně pravidel |
| Porovnání výkladů | `./alenka vyklady scénář.md --ucel dan --obe-korekce --json` | [Větve, rozdíly a roční doklady](#jak-číst-porovnání-výkladů) |
| Přepočet po aktualizaci | `./alenka snimek porovnej snímek.json --json --souhrn` | [Rozdíly proti uloženému výsledku](podklady.md#stručné-porovnání-pro-agenta) |
| Čitelný souhrn | `./alenka zprava scénář.md` | Zpráva v Markdownu, s `--html` v HTML |

Bez volby `--ceske-nazvy` (anglicky `--czech-names`) dostane váš skript vždy původní klíče.
Například `jq '.varianty[0].broker.udalosti | length'` funguje i pro scénář zapsaný s `investicniVypis`.
V českém překladu použijte `.varianty[0].investicniVypis.udalosti`. Obě podoby přijímá přímo `alenka-model`.

Příkaz `ukaz` zobrazí českou cestu k hodnotě. V `ukaz --json`, ve snímku i v dokladu hledejte hodnotu
a její původ pod stejnou [vnitřní cestou](gramatika/v1.md#názvy-polí-a-voleb), například `broker.zaklad`.
Při chybě můžete v `chyby[].pole` najít vnitřní cestu a v `zadano` odlišný zápis z podkladu.

## Doklad v JSON

Roční doklad získáte příkazem `./alenka spocitej examples/scenare/osvc.md --json` nebo pro vstup v JSON příkazem
`model/.lake/build/bin/alenka-model --json examples/varianty.json`. Vzniká lokálně nad zdrojovými soubory repozitáře a
celý se vypíše na standardní výstup.

Příkaz `alenka spocitej --json` přidává k dokladu modelu [kontrolu rozsahu](scenare.md#stačí-údaje-pro-moji-otázku).
Nejdřív si přečtěte `kontrola.ucel`, `kontrola.srovnatelne` a `kontrola.upozorneni`.
Součty a rozdíly v dokladu zahrnují jen vypočtené složky. Pro srovnání zvolené veličiny použijte
`porovnej` se stejným účelem. Přímo volané `alenka-model --json` vrací samotný doklad.

Zkontrolujte `rok` a vyberte položku z `varianty` podle `nazev`. Každá položka propojuje výsledek
s pravidly, větami a výklady pomocí společných slovníků v kořeni dokladu.

| Ve variantě | Co tam najdete |
| --- | --- |
| `castky` | Daň po bonusu, daň mimo přiznání, obě pojistná OSVČ, OBZP, pojistné zaměstnance ze mzdy a dohod, součet odvodů a při zadání `tok` i částka, která po nich zbude (`tokPoOdvodech`) |
| `platby` | Zálohy, měsíční platby a vypořádání podle vyplněných vstupů |
| `prace` | U měsíčního rozpisu mzdy či dohod obsahuje `vyplaty` po měsících a plátcích, sociální základy, případný přeplatek a posouzení [slev na pojistném](vstup/prijmy.md#slevy-na-sociálním-pojistném). Samotné roční `zamestnani` tento objekt nevytvoří. |
| `radky` | Objekt s částkami podle názvů řádků. Klíče jako `dilci zaklad § 6` vypíše `model/.lake/build/bin/alenka-model radky`. |
| `zaklad`, `rozdilProtiZakladu` | U odvozené varianty název přímého základu a o kolik se od něj liší odvody a částka, která zbude |
| `hranice` | [Zákonné hranice](nastroje.md#rezervy-do-zákonných-hranic), jejich hodnota a rezerva varianty |
| `deklarace` | Jména použitých deklarací. Pod stejným jménem v `pravidla` najdete druh citace, ustanovení, znění, ELI uzlu a doslovný text. |
| `vyklady` | Stálé identifikátory výkladů. V kořenovém `vyklady` vedou k textu komentáře a jeho umístění v kódu. |
| `pouziteVyklady` | U [zápočtu, skupin a kontraktů](#jak-číst-porovnání-výkladů). Popis hypotézy, původ volby, vstupy a jejich přiřazení. |
| `korekce` | Jen skutečně provedené úpravy. Při shodě je seznam prázdný. |

Nevypočtenou částku poznáte podle `null`. [Známá nula](#nula-chybějící-údaj-a-pomlčka) zůstává číslem. V `radky` jsou celé částky čísla, zlomky mají
celočíselný `citatel` a `jmenovatel`. Volání `alenka-model --data` je vrací jako text z tabulky. U stejného uzlu
použitého ve více letech odkazuje doklad na znění účinné pro daný rok. Přechodná ustanovení si ponechávají vlastní
znění.

### Věty k použitým pravidlům

Zvolte jméno z `deklarace`. Pod stejným klíčem ve `vetyKPravidlum` najdete seznam jmen vět.
Prázdný seznam znamená, že žádná veřejná věta zahrnutá do dokladu toto pravidlo přímo nezmiňuje.
U každého jména ve `vety` najdete soubor, řádek a sloupec od jedničky, modul, knihovnu, druh,
rozsah a dotčené deklarace. `parametryRoku` vypisují přímo zmíněné sady parametrů včetně jiných let.
Pole `soubor` u vět a komentářů v `vyklady` udává cestu od [kořene projektu Lake](../model/README.md).
Například `CzLaw/Zdp/Dpfo/Employee.lean` najdete v repozitáři pod `model/CzLaw/Zdp/Dpfo/Employee.lean`.
Výpis `--vety` a zpráva uvádějí u vět celou cestu včetně `model/`.

Například u `CzLaw.Zdp.Dpfo.compute` najdete [dvě odlišné věty](../model/CzLaw/Zdp/Dpfo/Employee.lean).
Obě pracují se zaměstnancem se základní slevou v roce 2026.

| Jméno na konci cesty | `druh` | Co ověřil Lean |
| --- | --- | --- |
| `employee_first_tax` | `priklad` | Při příjmu 205 700 Kč vyšlo 15 Kč. |
| `employee_pays_from` | `obecna` | Pro každý příjem od 205 700 Kč je vypočtená daň kladná. |

U obecné věty ověřte předpoklady ve výroku. Konkrétní příklad má uzavřený výrok bez vstupních parametrů.
U [odhadu roku](vstup/roky.md#rok-bez-vyhlášených-parametrů) popisují věty výpočet podle převzatých pravidel, ne zákon
platný v odhadovaném roce. Věty závislé na číslech vyhlášených let v jeho dokladu nejsou.
U obou platí meze uvedené v `rozsahDukazu`. Pole `rozsah` u věty rozlišuje čtyři případy.

| `rozsah` | Co můžete z věty vyvodit |
| --- | --- |
| `cistyModel` | Vlastnost samotného `CzLaw`. Po korekcích se výsledek může změnit. |
| `korekce` | Vlastnost úpravy v `CzFixes` nebo konkrétní příklad zahrnující i výpočet po ní. |
| `vyklad` | Důsledek zvolené hypotézy v `CzViews` před korekcemi. Právní oporu ověřte zvlášť. |
| `vyber` | Výběr ze zadaných nabídek v `CzTax` za předpokladu dodaných výsledků. |

Čtení vstupu v `CzTax` vlastní důkaz nemá. U varianty vždy projděte i skutečně provedené `korekce`.
Například [zaokrouhlení výdajů](halere.md) může změnit účast na pojistném. Seznam vět sám o sobě
nepotvrzuje správnost zadaných údajů ani částku konkrétní varianty. Tu ověří [důkaz výpočtu](#důkaz-výpočtu).

Společný přehled pro všechny varianty získáte i v textu. Stejný oddíl obsahuje
[zpráva](nastroje.md#zpráva-o-variantách). U výkladů, korekcí a rozhodnutí se mohou objevit také
věty o dané vrstvě bez přímé vazby na některou z použitých deklarací.

<!-- overit -->
```bash
./alenka spocitej examples/scenare/osvc.md --vety
./alenka vyklady examples/scenare/kontrakty.md --ucel dan --vety
```

### Důkaz výpočtu

Částky počítá přeložený program. Příkaz `dukaz` je nechá spočítat znovu jádrem Leanu, tedy stejným programem, který
ověřuje [věty modelu](overeni.md#věty).

<!-- overit -->
```bash
./alenka dukaz examples/scenare/osvc.md
```

Pro každou roční variantu sestaví větu, že funkce modelu dá pro daný vstup právě výsledek z tabulky. Když jádro některou
rovnost nepotvrdí, příkaz skončí chybou druhu `dukaz` a nic neuloží.

| Část výpočtu | V důkazu |
| --- | --- |
| Daň z příjmů po slevách, bonusu a zápočtu zahraniční daně | ano |
| Paušální režim včetně podmínek § 7a | ano |
| Roční zdravotní a důchodové pojistné OSVČ | ano |
| Měsíční mzdy a dohody, roční zúčtování u plátce, OBZP | ne |
| Zálohy, doplatky, součet odvodů, částka, která zbude, a rozdíly variant | ne |
| Čtení scénáře, převod výpisu brokera, dosazení výkladu a korekcí | ne |

Které nepotvrzené části varianta opravdu používá, vypíše příkaz za slovy **bez důkazu**, v JSON jako `mimoDukaz`.
Použité korekce najdete v `korekce` a potvrzené částky s názvy vět v `potvrzeno`.

Důkaz začíná u vstupu zapsaného v Leanu. Neříká, že vstup odpovídá skutečnosti ani že model čte zákon správně. Přidejte
`--vystup dukaz.lean` a zkontrolujte v uloženém souboru, co stojí za `def vstup1`. Soubor nese částky ze scénáře,
patří proto mimo veřejný repozitář. Se stejnou verzí modelu ho v adresáři `model/` kdykoli znovu ověří
`lake env lean` s celou cestou k souboru.

Příkaz potřebuje Lake v `PATH` a sestavený model. Propojené plány, řady let, DPH ani nemovitosti zatím nepřijímá.

### Jak číst porovnání výkladů

U [celých korun pro zápočet](vstup/prijmy.md#porovnání-celých-korun) má každá větev `zapocet`
za oba základy a `shodneVyklady` se stejnými částkami. `rozdilZapoctu` v `rozdily` měří změnu zápočtu
i při shodě vybraného ukazatele. V `pouziteVyklady` najdete podrobnosti.

- `staty` ukazuje přesné úhrny, pevné částky a celé Kč dosazené za každý dotčený stát a základ.
- `zapocty` uvádí `koeficientPct`, `ceskyStrop`, `uznatelnaDan` a `zapocetPredOmezenim` za jednotlivé státy.
  Jejich součet může ještě omezit česká daň v příslušném základu. Zlomky mají `citatel` a `jmenovatel`.
- `shodneVyklady` zachovává i předpoklady ostatních postupů sloučených do dané větve.
  [Mez rozdílu](../model/CzViews/README.md#celé-koruny-u-zahraničního-zápočtu) platí za stát před souhrnným omezením.

U [skupin derivátů](vstup/ostatni.md#porovnání-dvou-skupin) má roční výsledek navíc `pouziteVyklady`.
U každé hypotézy uvádí ID, revizi, předpoklady, nepočítané možnosti, zdroje a vazbu na pravidla.
V `vstupy` najdete obě původní skupiny. V `skupiny` je jejich přiřazení, příspěvek k základu
a neuplatněné výdaje. U Markdownu obsahuje `puvod` i místa zadání částek a případné uložené volby.

U [kontraktů](kontrakty.md) mají `vstupy` ID události a kontraktu, rok přidělení a druh.
V `skupiny` je i osvobození. `tokKontraktu` zachycuje pohyby před daní. `akcie` sledují dávku
od připsání po prodej. `drivejsiPosouzeni` uchová původní zacházení s prémií odděleně od volby.

V [ročním porovnání kontraktů](kontrakty.md#porovnání-dopadu-na-daň) může být i větev s
`bezKontraktu = true`. Má ID `bez-kontraktu` a `revize` je `null`. Neobsahuje žádný použitý výklad.
Pokud je takový základ jediný, u ostatních srovnatelných větví najdete v `protiZakladu` jeho název
a rozdíl zvoleného ukazatele. Pole `rozdily` dál porovnává výklady nebo korekce uvnitř jedné varianty.
Při neúplném výpisu vrací `vyklady --json` dílčí přehled v `neuplneKontrakty` a `celkem` zůstává
neurčené. S `--striktni` se porovnání zastaví s chybou.
V porovnání více let odkazují indexy `rozdilyCelkem` do `celkem` a roční rozdíly do `vetve`.

V [porovnání](scenare.md#porovnání-výkladů) čtěte nejprve `kontrola` a `vetve`. U každé větve najdete
variantu, výklad, režim korekcí a stav. Při `spocteno` je `hodnota` výsledkem pro zvolený účel.
Při `neuplne` zůstává neurčená, při `mimoRozsah` je místo dokladu uveden důvod.
Čísla `doklad` a `sloupec` jsou indexy od nuly do `doklady[doklad].varianty[sloupec]`.

V `rozdily` odkazují `pred` a `po` do `vetve`. `osa` říká, zda se změnil výklad nebo režim korekcí.
I při rozdílu 0 Kč zkontrolujte `zmenaZtrat` a `ztraty` v obou větvích. Při čerpání starší ztráty
se může lišit zůstatek pro další rok. Dopad na daň v příštím roce záleží na dalších příjmech.

U [společníka](propojene-scenare.md#změní-výklad-výběr-firmy) odkazuje `doklad` na celý plán pro zvolený
výklad a režim korekcí. Ve variantě podle `sloupec` pokračujte přes `osoby.<id>.doklad` do `doklady` tohoto
plánu. Vazby na původní místa zadání leží v `osoby.<id>.puvodVykladu` a `odvozeno`. Stejný roční výpočet
osoby tak může použít více výplatních variant s různými zdroji. U průzkumu nad seznamy hodnot
najdete v plánu `skupiny`. Nepřípustnou kombinaci poznáte podle stavu `nepripustne` a pole `duvod`.

Pro `nejnizsiVyplata` čtěte `zavery` zvlášť za každý režim korekcí. `shodaCastek` a `shodaPoradi` porovnávají,
kolik osobě zbude v základu i u kandidátů, `shodaVitezu` množiny nejlepších možností. `spolecni` je jejich průnik.
`jedinySpolecny` má hodnotu jen při stejném jediném vítězi ve všech větvích. Při `remiza` zkontrolujte
i rozdíly, při `rozdil` je průnik prázdný, při `nesplnitelne` aspoň v jedné větvi nikdo nedosáhl cíle.
`neuplne` znamená, že pro společný výběr chybí podklady nebo podporovaná větev.

Každý plán v `doklady` obsahuje vlastní `rozhodnuti` s tím, kolik zbude v základu, s hranicí, seznamem firem, výsledky
a důvody vyřazení v `kandidati` i se všemi `vitezove`. U příkazu `spocitej` s tímto průzkumem najdete
`rozhodnuti` přímo v kořeni výsledku.

### Průzkum celých variant

[Průzkum](scenare.md#průzkum-celých-variant) variant i hodnot polí přidá do `spocitej --json` a `over --json`
objekt `matice`. Úplné výsledky kombinací najdete pod stejnými názvy mezi ostatními variantami.

| Pole | Co v něm najdete |
| --- | --- |
| `ucel`, `subjekt` | Porovnávanou veličinu a u propojeného plánu i to, komu patří. |
| `kombinace` | Všechny kombinace v pořadí tabulky. `kdyby` a `volba` vyjmenují zapnuté varianty a hodnoty polí, prázdný seznam znamená beze změny. `hodnota` je porovnávaná částka, `nejlepsi` označí nejlepší volby v téže situaci. |
| `kombinace[].chyba` | Důvod, proč kombinaci nejde spočítat. `hodnota` u ní chybí. |
| `kombinace[].hlavicka` | Zápis, kterým z kombinace uděláte variantu scénáře. Chybí, pokud taková varianta už existuje. |
| `nejvyssiZtrata` | Pro každou volbu největší rozdíl proti nejlepší volbě v téže situaci. `null` znamená, že ji nejde porovnat ve všech situacích. |
| `rozhoduje`, `rozhodnuti` | Okolnosti, na kterých nejlepší volba závisí, a volby pro každou jejich podobu. Prázdné `rozhoduje` znamená, že jedna volba vychází nejlépe vždy. Bez úplných výsledků obě pole chybějí. |
| `prispevky` | O kolik výsledek změní každá změna. `sama` platí bez ostatních změn, `null` znamená, že samostatně vyzkoušet nejde. `nejmene` a `nejvice` jsou krajní hodnoty společně s jinými změnami, `spolu` je vyjmenuje. Hodnoty polí se porovnávají s první z nich, tu uvádí `proti`. U jediné otázky pole chybí. |

Zkouší-li průzkum [propojeného plánu](scenare.md#propojený-plán) jen hodnoty polí, má každá kombinace ve `varianty`
i své `volby` a nepřípustná také `chyba`. Výsledek pak navíc obsahuje `skupiny` podle `seskupitPodle`. Hledají nejlepší
kombinace vždy podle `cil`, i když `--ucel` vybere do `matice` jinou částku, a vrátí všechny shodné. Kombinaci
s neposouzenou zahraniční platbou počítají mezi `nepripustne` a vybírají ze zbytku. `matice` v takové situaci nejlepší
volbu neurčí. Zůstane-li `nejlepsi` prázdné, čtěte `duvod`.

### Jak dohledat korekci

V kořeni dokladu udává `korekce` zvolený režim. U jednotlivých změn ve variantě hledejte následující údaje.

- `id`, `radek` a `duvod` určují, která korekce se uplatnila a proč.
- `presne` a `podleFormulare` zachycují hodnotu před změnou a po ní. V [příkladu s výdaji](halere.md)
  znamená `{"citatel":838017,"jmenovatel":5}` částku 167 603,40 Kč.
- `doklad` odkazuje na [záznam formuláře](../validation/formulare/). `overenoProObdobi` je seznam doložených roků,
  `overeno` se týká právě počítaného roku.

Ve starších [snímcích](podklady.md#snímek-výpočtu) zůstává původní cesta k souboru.
Při přepočtu proto můžete vidět změnu pole `doklad` i při shodě všech částek.

Částky jsou v Kč. U řádku 326 odkazují `stat` a `polozka` na prvek `zapocetZahranicniDane`
s indexem od nuly. Každá změna popisuje jediný krok po předchozích úpravách. Celý výpočet bez všech úprav získáte volbou
[`"zadne"`](vstup.md#korekce-podle-formulářů). Pole `omezeniKorekci` zůstává pro kompatibilitu prázdné. Příkaz
`model/.lake/build/bin/alenka-model korekce` vypíše seznam pravidel, záznamů a ověřených období.

### Paušální režim a zálohy

V [příkladu s prvním pásmem](pribehy.md#1-stejné-podnikání-tři-způsoby-výpočtu) vychází
`castky.odvody` na 109 928 Kč podle ročních základů. Součet měsíčních záloh `platby.pausalniZalohy`
činí 109 944 Kč. Pro zůstatek po jejich úhradě použijte v `radky` položku
`penezni tok pri radne uhrade stejneho pasma`. S účelem `tok` na rozdíl upozorní i `porovnej` a průzkum.
V JSON uvádí `pausalni.pasmo` předpoklad vstupu do pásma a `pausalni.uhrada` rozdíl při řádné úhradě.
Místo nich najdete `pausalni.nesplneno`, když podmínky § 7a splněné nejsou a varianta se zdanila běžně. Důvod je
ve `zprava`.
U domácnosti se vysvětlení týká záloh konkrétního člena. Pořadí podle toho, kolik zbude, vychází vždy z ročních odvodů.

Při změně pásma během vypořádání najdete částky obou použitých pásem. Například u živnostníka
s tržbami 1,6 milionu Kč, který platil zálohy prvního pásma a oznámil druhé pásmo, doklad propojí
měsíční zálohy s částkami prvního pásma a roční povinnost s částkami druhého pásma.

[Zpět do reference](vstup.md) · [Katalog výpočtů](../skills/alenka-dane/references/vypocty.md)

## Co obsahuje snímek

[Snímek výpočtu](podklady.md#snímek-výpočtu) lze přepočítat bez původních souborů. Formát `cz-tax.snapshot/1` obsahuje přeložené zadání, rozbalené
vstupy, zvolený rozsah a roční doklady. Ukládá relativní jména podkladů a jejich otisky. Při zadání
[zdrojů, dat potvrzení nebo odhadů](scenare.md#odhady-a-chybějící-údaje) obsahuje i `udaje` v pořadí variant nebo let. Příkaz `snimek porovnej` ukáže změnu
původu i při stejné částce. Z ročního Markdownu lze uložit jedinou variantu pomocí `--varianta "Název"` nebo
[vybrat varianty pomocí `--pripravene`](scenare.md#výběr-ročních-variant). Snímek neobsahuje binárku starého modelu.

Pro [propojený plán](scenare.md#propojený-plán) se použije `cz-tax.snapshot/linked/1`.
Zachová i vazby mezi ID, výběr subjektů, případný průzkum a převody. I při výběru jediného člověka
jsou ve snímku také podklady ostatních.
[Propojená řada let](scenare.md#propojená-řada-let) má vlastní schéma `cz-tax.snapshot/linked-years/1`.
Zahrnuje vybraná roční zadání, přenosy i doklady. Při přepočtu nepotřebujete ani vložené snímky.

[Samostatná evidence DPH](dph.md#doklady-z-csv) má schéma `cz-tax.snapshot/vat/1`. Uložte ji příkazem
`./alenka snimek vytvor evidence.md --vystup evidence.json`. Snímek obsahuje i hodnoty načtené z CSV a otisk každé
tabulky. Příkaz `./alenka snimek porovnej evidence.json` je přepočítá. Snímek vyžaduje
samotnou evidenci. Obsahuje-li varianta doplňující údaje pro `--formy`, příkaz `snimek vytvor` ji odmítne. Pro snímek
vyberte samostatnou variantu obsahující jen `dph`. Do řady let lze přes `prevezmi` převzít DPH jako součást propojeného
plánu.

V `model` najdete revizi Gitu a příznak změn sledovaných zdrojů (bez Gitu `null`), verzi Leanu,
samostatné otisky SHA-256 sestaveného `alenka-model`, zdrojů a manifestu. Otisk zdrojů zahrnuje i šablony
HTML, styly a skripty zpráv v `tools/`. Změna vzhledu tak může změnit `model.kod` při shodě výsledků.
V `predpisy` jsou otisky přiložených
souborů JSONL pro znění citovaná v dokladech. Otisk celého snímku pomůže odhalit poškození souboru.
Kdokoli s přístupem k zápisu ho může přepočítat, původ autora tedy nezaručuje.

V [terminálu](scenare.md#výstup-v-terminálu) ukáže `snimek porovnej` počty změn podle oblasti a rozdíly částek. Volba `--detail` doplní jednotlivá pole
a řádky. Volba `snimek porovnej --json` vrací rozdíly strojově. Kód `0` znamená dokončené porovnání i při rozdílech. Při
poškozeném snímku nebo neplatném vstupu skončí příkaz s chybou.

## Výsledky propojeného plánu

[Propojený vstup](vstup.md#propojený-roční-vstup) počítá pro každou variantu skupiny `osoby`, `domacnosti`,
`firmy`, `fondy` a `hypoteky` podle ID. `udaje` jsou skutečné rozbalené hodnoty, `prevody` zaznamenávají
obě strany téže platby. Každé `osoby.<id>.doklad` odkazuje od nuly do seznamu `doklady`.
Tam najdete roční `vstup` včetně měsíčních vztahů, `castky`, `platby`, `radky` a korekce.
Opakovaný vstup téže osoby sdílí jeden doklad. `platci` překládá ID zaměstnavatelů na čísla v rozpisu mezd.
Bez podkladů k roční DPFO je doklad `null`. Evidence dítěte sama nevytváří přiznání.
`osoby.<id>.zapocet` sčítá uplatněný zápočet v obecném i samostatném základu. Pokud není celočíselný,
vrací se přesný zlomek s poli `citatel` a `jmenovatel`. Rozpis obou částí najdete v `radky` ročního dokladu. U
spolupracujících manželů je `vstup` zadáním osoby před rozdělením příjmů, rozdělené částky najdete v `radky`.

U [osoby s výpisem](propojene-scenare.md#jak-připojit-soukromý-výpis) najdete v `doklady[i].broker` také
`tokPodleVypisu`. Ukazuje dividendy po srážce, tržby, nákupy a poplatky daného roku před českou daní.
Hodnota `osoby.<id>.tokBrokera` odpovídá potvrzenému toku z těchto operací. Může se od přepočtu lišit.
Bez potvrzení jsou tato hodnota a `tokPoOdvodech` neurčené. Pole `zahraniciPoSrazce` patří jen ke zkratce
`zahranicniDividenda`. Zahraniční srážka snižuje `tokPoOdvodech`, do českých `odvody` nepatří. Firma od výsledku v
`poDani` odečítá vlastní daň i srážky z přijatých podílů. V `odvozeno` dané varianty dohledáte vstupy pro jednotlivé
zápočty a prodeje, v `puvod` jejich umístění v podkladech.

U [dvou hypoték](../examples/rozhovory.md#0012--dvě-hypotéky) zůstane ze 170 000 Kč úroků za byt po započtení
domu v `hypoteky.byt.poLimitu` částka 90 000 Kč. Rozdíl 80 000 Kč přesahuje strop. Pole `podily` rozdělí
zbývajících 90 000 Kč mezi žadatele. V `neuplatneno` je jen zbytek po tomto dělení na celé koruny,
v obou variantách tedy nula. Dopad odpočtu na daň každého z manželů ověřte v jeho dokladu.

`mzdoveMesice` rozepíše měsíční náklady firmy a mzdy podle ID. S `rozpisOdvodu` přibude `mzdoveOdvody` s
[platbami, splatností a porovnáním s úhradami](propojene-scenare.md#měsíční-odvody-firmy). `platby` zahrnují i plánované výplaty,
v `prevody` najdete jen uskutečněné. `urazovePojisteni` firmy rozepisuje
[čtvrtletní platby a základy](propojene-scenare.md#úrazové-pojištění-zaměstnanců). `kontrolyDrzby` se vztahují k již vyplaceným podílům.
U vlastní DPPO čtěte `evidenceZtrat` a `vyuctovani`. U fondu ukazuje `zustatky` zbývající část každého
vkladu. [Při přenosu do dalšího roku](vstup/roky.md#přenosy-podle-id) ověřte stavy označené `kPotvrzeni`.

V `ukaz --json` a `spocitej --json` ukazuje `odvozeno` každé varianty, ze kterých polí vznikl například
osobní odpočet úroků. U cest `dum.uroky` a `dum.uplatnuje` v [plánu manželů](../examples/scenare/uroky.md)
hledejte v `puvod` potvrzení banky a volbu rozdělení. U polí přepsaných průzkumem platí `puvodVoleb`.

`porovnej` ukazuje změny proti přímému základu, včetně nul. Kladné číslo je zvýšení dané veličiny.
Pomlčka či `null` znamená, že částka nebo rozdíl není k dispozici. Změna členů vyřadí součet
domácnosti z porovnání. Pro konkrétní otázku zvolte `--subjekt ID` a `--ucel`.

| Účel | Co ukazuje |
| --- | --- |
| `dan` | Daň osoby po bonusu nebo součet za započtené členy domácnosti. |
| `dan-celkem` | Česká daň včetně částek mimo přiznání a srážek z uvedených výplat. |
| `vyplaty` | Přijaté podíly a plnění po srážkách. Případná další roční daň příjemce se zde neodečítá. |
| `tok` | Kolik zbude po dani a pojistném. Mzdy a výplaty jsou zahrnuté jednou. Nedoložené další příjmy či pojistné mohou srovnání vyloučit. |
| `dppo`, `vysledek` | Daň firmy nebo českého fondu a letošní výsledek po dani. Vyplacený starší zisk se sleduje zvlášť. |

Další osobní účely jsou `odvody`, `doplatek`, `zdravotni` a `duchodove`. Výchozí `auto` zvolí pro každý
subjekt jeden účel přes všechny jeho přípustné varianty. U osob a domácností má přednost dostupný `tok`,
potom `dan` a nakonec `vyplaty`. U firem a fondů má přednost dostupná `dppo`, jinak se použijí `vyplaty`.
Stačí, aby přednostní údaj byl dostupný v jedné variantě. V jiné může pak chybět. Subjekt průzkumu se měří veličinou
jeho cíle, tedy `tok`, nebo `dan` u `nejnizsiDan`. V propojené řadě se volba opakuje pro každý rok. Pro jednoznačné
srovnání uveďte ID, účel a `--striktni`.

<!-- overit -->
```bash
./alenka over examples/scenare/spolecnik.md --json
```

V tomto příkladu zůstane `kontrola.ucel` rovno `auto`. V `kontrola.polozky` se u `jan` sleduje `tok`,
u `atelier` a `dilna` se sleduje `dppo`. Vyberete-li například `--ucel tok`, přidejte `--subjekt jan`.
Firmy svůj výsledek po dani uvádějí pod jiným účelem.

U více vybraných firem ukazuje `skupinaFirem` převody uvnitř výběru, platby přes jeho hranici a srážky.
Nepřičítejte jednotlivé podíly k součtu, který už je obsahuje.

Průzkum přidá k výsledkům [`matice`](#průzkum-celých-variant).
Příkaz `zprava --html` vypíše HTML na standardní výstup. Přesměrováním do nového soukromého souboru
získáte stránku s výběrem variant a základu srovnání. Průzkum má i tady
[přepínače a tabulku kombinací](nastroje.md#zpráva-o-průzkumu).
Při změně základu se rozdíly vztahují k právě zvolené variantě. Další možnosti přidáte do
[zdrojového scénáře](scenare.md#propojený-plán) a zprávu připravíte znovu.
