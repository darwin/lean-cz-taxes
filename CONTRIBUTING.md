# Jak pomoct s Alenkou

## Jak nahlásit chybu

**Hlášení na GitHubu je veřejné.** Bezpečnostní chybu proto pošlete
[soukromě](https://github.com/darwin/lean-cz-taxes/security) tlačítkem *Report a vulnerability*.
U ostatních chyb použijte některý ze [smyšlených příkladů](examples/README.md)
nebo vytvořte stejně malý scénář s vymyšlenými údaji. Ověřte, že se na něm chyba stále projevuje.
Pokud potřebujete pomoc agenta, můžete mu zadat následující úkol.

> Zkus problém zopakovat na příkladu z `examples/`. Připrav mi text hlášení se smyšlenými vstupy,
> příkazem, očekávaným a skutečným výsledkem. Vynech moje údaje, místní cesty i původní názvy souborů.
> Nic neodesílej.

1. Projděte [časté potíže](doc/faq.md#řešení-problémů) a [hranice modelu](doc/hranice-modelu.md).
   V [seznamu hlášení](https://github.com/darwin/lean-cz-taxes/issues) se podívejte, jestli už problém někdo popsal.
2. Přidejte výstup `./alenka --version`, operační systém a verzi Pythonu. Při potížích s instalací stačí
   první chyba a výsledek příslušného kroku [diagnostiky](doc/rychly-start.md#kontrola-instalace).
3. U výpočtu uveďte rok, variantu, účel a řádek, kde se výsledek poprvé liší. K očekávané hodnotě pomůže
   odkaz na veřejný příklad nebo číslo a verze formuláře. Uveďte i případné upozornění Alenky.
   Když nesedí podané přiznání, přidejte výpis příkazu [`epo prepocitej`](doc/epo.md#přepočet-bez-scénáře) bez volby `--detail`.
4. Před odesláním zkontrolujte celý text včetně chybových hlášení. **Nepřikládejte soukromé plány, výpisy,
   snímky výpočtu, zprávy HTML ani přiznání v XML nebo P7S.** I výběr ke sdílení může obsahovat částky a názvy variant.

## Jak poslat případ z praxe

Vychází vám u klienta jiná částka než Alence? Nebo jeho případ Alenka vůbec neumí?
[Založte hlášení](https://github.com/darwin/lean-cz-taxes/issues) typu **Případ z praxe** a popište ho
**anonymizovaným scénářem**. Potřebujete k tomu jen účet na GitHubu. Hlášení je veřejné a vaše mlčenlivost
pro něj platí, i když v něm není žádné jméno.

1. **Založte nový scénář** [ze šablony](doc/podklady.md#začněte-šablonou). Přeneste do něj jen údaje, na kterých
   rozdíl závisí. V kopii klientova scénáře by zůstaly názvy variant, zdroje a poznámky.
2. **Změňte všechny částky.** Leží-li některá u zákonné hranice, nechte ji na stejné straně.
3. **Vynechte, podle čeho by šlo klienta poznat.** Obor, obec, přesné datum nebo počet dětí uveďte jen tehdy,
   když ovlivní výsledek.
4. **Ověřte, že rozdíl zůstal.** Napište, co vyšlo vám a co Alence, na kterém řádku se výsledky poprvé liší
   a o které ustanovení, pokyn nebo rozsudek se opíráte.
5. Celý text před odesláním zkontrolujte [jako u hlášení chyby](#jak-nahlásit-chybu).

Pokud by klienta šlo poznat i potom, vymyslete jiný případ se stejnou otázkou. Samotný výkladový spor stačí
popsat slovy. Podívejte se nejdřív, jestli už není mezi [otevřenými otázkami](doc/otazky.md#rychlý-přehled).

## Jak navrhnout opravu

- Změnu připravte z větve `dev` a do ní také nasměrujte pull request. Výchozí větev `main` sleduje
  [poslední stabilní vydání](doc/vyvoj.md#příprava-vydání).
- V [průvodci vývojem](doc/vyvoj.md#struktura) najděte příslušnou část projektu. Podle
  [pravidel projektu](AGENTS.md) doplňte [test](tests/README.md), na kterém je chyba vidět.
- Při změně výpočtu uveďte období a dotčené pravidlo. Pokud se liší zákonný výpočet a úřední formulář,
  zachovejte [oba výsledky](model/CzFixes/README.md). Podklady do repozitáře patří jen pro smyšlené vstupy.
- Aktualizujte příslušný návod. Změnu viditelnou pro uživatele popište v prvním oddílu [přehledu změn](CHANGELOG.md).
  V návrhu opravy uveďte, co se změnilo a které [kontroly](doc/vyvoj.md#kontrola-při-vývoji) jste spustili.
