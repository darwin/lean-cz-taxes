# Příbuzné projekty

[Dokumentace](README.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md) · [Návrhy zákonů](aviza.md)

Tady najdete otevřené projekty, které sledují změny českých předpisů, kontrolují odkazy mezi paragrafy,
porovnávají zákon s formulářem nebo počítají české daně a pojistné. U každého si můžete prohlédnout konkrétní příklad.

Zajímá vás právo v Leanu i v dalších zemích? Začněte na **[Lean Law Map](https://lszoszk.github.io/lean-law-map/)**.
Projekty můžete vybírat podle země i podle toho, zda kontrolují strukturu předpisů, počítají podle nich
nebo modelují právní argumentaci. Projekty, které počítají daně, [průběžně sledujeme](sledovani/README.md)
a vedeme si [přehled technik](sledovani/techniky.md), které jsme v nich našli.

## Co změnila novela?

Martin Suchan v projektu [Občanský zákoník v Gitu](https://github.com/martinsuchan/zakony) zachytil historii
českého občanského zákoníku od roku 1993. Znění z e-Sbírky převedl do Markdownu a změny řadí podle dne účinnosti.
Novely účinné od stejného dne sdílejí jednu větev.

Otevřete si [změny k 1. lednu 2026](https://github.com/martinsuchan/zakony/commit/0aa224ae00246c5084fe47fb976ccf2d30843cb6).
V § 172 odst. 1 hned uvidíte, kde do věty přibyla zmínka o státním zastupitelství.
Také v tomto projektu pracujeme s verzemi z e-Sbírky. U každého pravidla [kontrolujeme](overeni.md#citace),
zda citovaný úryvek najdeme ve [znění předpisu pro dané období](../sources/README.md).

## Kam vede odkaz na jiný paragraf?

V zákoně o daních z příjmů odkazuje [§ 23a odst. 5 písm. c)](../sources/esbirka/sb-1992-586/2026-01-01.md#-23a)
na § 34 odst. 4 a 5. Když ve znění k 1. lednu 2026 otevřete [§ 34](../sources/esbirka/sb-1992-586/2026-01-01.md#-34),
najdete jen čtyři odstavce.

- [thewulf7/lean-cz-law](https://github.com/thewulf7/lean-cz-law) u tohoto [nálezu](https://github.com/thewulf7/lean-cz-law/blob/ab64e72c22c7cb4bcf41c46dc742e37d7d1c45b5/CzLaw/Faults/DanglingRef/F0.lean#L113-L119)
  zaznamenává místo odkazu i to, který odstavec v osnově chybí.
- [lawcheck-cz](https://github.com/cepice/lawcheck-cz) porovnává [období účinnosti](https://github.com/cepice/lawcheck-cz/blob/8489810cdf15168dc46da27ce2776ac19f89097b/lean/Lawcheck.lean)
  odkazujícího a cílového ustanovení.
- [pavelkudrna83/lean-czech-law](https://github.com/pavelkudrna83/lean-czech-law) dohledává
  [novelu, která ustanovení zrušila nebo přečíslovala](https://github.com/pavelkudrna83/lean-czech-law/blob/cf9113933af2c4bd44343349ee5d99c6b40f278e/docs/metoda.md#L57-L84).

Někdy číslo odstavce sedí a změní se jeho obsah. V našem modelu sledujeme
[odkaz na strop daňového bonusu](otazky/otazka_dpfo_strop_bonusu.md).
V § 35c odst. 7 zůstal odkaz na maximum podle odstavce 3. Odstavec 3 dál existuje, ale maximum z něj zmizelo.

## Říká formulář totéž co zákon?

Jan Žáček v projektu [jan-zacek/lean-cz-law](https://github.com/jan-zacek/lean-cz-law) prověřuje jednotlivé zákony
od úředního textu přes formulář až po dopad na rozpočty. Patří mezi ně
[daň z nemovitých věcí](https://github.com/jan-zacek/lean-cz-law/blob/8c03ce69b82e4a26abbba5534b037ff04b8cc2f0/zakony/338-1992-dan-z-nemovitych-veci/README.md)
a [DPH](https://github.com/jan-zacek/lean-cz-law/blob/be77affdab55fdb9cdd0347b5ea95cfbb741694a/zakony/235-2004-dan-z-pridane-hodnoty/README.md),
které [počítáme](../README.md#co-model-pokrývá) i my. Jeho [modeloví poplatníci](../validation/priklady/zacek-nemovitosti.json)
i [příklady k DPH](../validation/priklady/zacek-dph.json) vycházejí v Alence stejně. Jen u lhůty pro přihlášku k registraci
se [odchylujeme od doslovného textu zákona](otazky/otazka_dph_lhuta_prihlasky.md), na který projekt upozorňuje. Jeho
[rozbor záporných součtů](https://github.com/jan-zacek/lean-cz-law/blob/be77affdab55fdb9cdd0347b5ea95cfbb741694a/zakony/235-2004-dan-z-pridane-hodnoty/README.md#n2-koeficient-pro-krácení-odpočtu-není-určen-když-je-čitatel-záporný-a-jmenovatel-nula) nám pomohl najít chybu v [krácení odpočtu](../CHANGELOG.md).

Má váš dům arkýř? [Pokyny k přiznání na rok 2027](https://adisspr.mfcr.cz/dpr/adis/idpr_pub/dne/dp6/doc/pokyny_dnedp6_2027.pdf#page=12)
ho počítají do zastavěné plochy bez výjimky. Projekt [upozorňuje](https://github.com/jan-zacek/lean-cz-law/blob/8c03ce69b82e4a26abbba5534b037ff04b8cc2f0/zakony/338-1992-dan-z-nemovitych-veci/README.md#n1-arkýře-ve-vzoru-přiznání),
že nová definice ve stavebním zákoně arkýře od 1. ledna 2027 vynechává. Původní platí podle
[§ 19c](../sources/esbirka/sb-1992-338/2027-01-01.md#-19c) dál jen pro stavby dokončené nebo užívané dřív.
Rozhoduje stav k 1. lednu, u novostaveb se proto rozdíl projeví až v přiznání na rok 2028.
Jak plochu zadat do Alenky, najdete v [návodu](nemovitosti.md#co-zadat).

Stali jste se během roku plátcem DPH? V prvním přiznání uvedete i prodeje z téhož roku před registrací. Pokyny je
z krácení odpočtu vyřazují, zákon ale [neříká](https://github.com/jan-zacek/lean-cz-law/blob/be77affdab55fdb9cdd0347b5ea95cfbb741694a/zakony/235-2004-dan-z-pridane-hodnoty/README.md#n5-zákon-neříká-zda-plnění-z-doby-před-registrací-snižují-odpočet), zda ho mají snížit.
Alenka se [drží pokynů](hranice-modelu.md#krácený-a-poměrný-odpočet), tedy výkladu výhodnějšího pro plátce.

## Kdy se výpočty rozejdou?

**Vedlejší živnost.** Živnostník podniká po celý rok 2026 jako vedlejší OSVČ a uplatňuje výdaje ve výši 60 % tržeb.
Kolik mu vyjde na důchodovém pojistném? Ve srovnání našeho modelu s českou částí
[Lexifiny](https://github.com/lexifina/lean-tax-models) a s projektem [osvc-kalkulacka](https://github.com/fertek/osvc-kalkulacka)
stačí koruna tržeb navíc, aby se všechny tři výsledky shodly.

| Tržby za rok 2026 | Alenka s korekcí podle EPO | osvc-kalkulacka | Lexifina |
| --- | ---: | ---: | ---: |
| 293 801 Kč | 0 Kč | 0 Kč | 18 877 Kč |
| 293 802 Kč | 18 877 Kč | 18 877 Kč | 18 877 Kč |

Rozdíl vzniká už při [zaokrouhlení výdajů](halere.md). Pojistné za rok 2026 zatím nejde ověřit v přehledu ČSSZ.
Verze programů a mezivýsledky najdete ve
[srovnání s Lexifinou](lexifina.md#kde-se-výsledky-rozcházejí)
a v [ověření proti otevřeným kalkulačkám](overeni.md#otevřené-kalkulačky-osvč-a-mezd).

**Dvě dohody o provedení práce.** Záleží na tom, zda obě odměny vyplácí stejný zaměstnavatel?
[OpenFisca Czechia](https://github.com/vlki/openfisca-czechia) v testech za leden 2026
[porovnává obě možnosti](https://github.com/vlki/openfisca-czechia/blob/9ed947e8c008ecc9abdbdc0dfb43564a75746a02/openfisca_czechia/tests/pracovni_prijmy_osob/scenare_vice_zamestnani.yaml#L33-L70)
pro odměny 7 000 a 6 000 Kč. Spusťte si [obdobný scénář](../examples/scenare/prace.md) se dvěma odměnami
po 6 000 Kč a porovnejte [lednovou výplatu s ročním výsledkem](vstup/prijmy.md#více-vztahů-a-dpč).
