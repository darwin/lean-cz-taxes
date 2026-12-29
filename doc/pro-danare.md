# Alenka pro daňové poradce

[Dokumentace](README.md) · [Instalace](rychly-start.md#instalace) · [Ukázky zpráv](galerie.md)

Alenka je volně dostupný program, který z krátkého textového scénáře spočítá daň i pojistné a ukáže, co s nimi udělá
změna. **Ať je váš postup jakýkoli, můžete ji použít jako další kontrolu.** Hodí se, když klientovi radíte, a potom
ještě jednou těsně před podáním. Tady jsou tři smyšlené případy z jedné sezony.

- **Leden.** [Levnější režim](#leden-má-klientka-vstoupit-do-paušálního-režimu) vyjde klientku za dva roky
  o 42 726 Kč dráž.
- **Březen.** [Stejná faktura](#březen-komu-zavolat-kvůli-chybějící-faktuře) ušetří jednomu klientovi přes 50 tisíc
  a jinému nic.
- **Před podáním.** [V přiznání](#před-podáním-co-v-přiznání-chybí) sedí všechny součty, a přesto by klientka zaplatila
  o 3 000 Kč víc.

**Údaje klientů zůstávají u vás.** Alenka počítá na vašem počítači, nic neodesílá a nepodává. Jméno ani rodné číslo
k výpočtu nepotřebuje. Pokud za vás příkazy spouští AI agent, může zadané údaje vidět
i [jeho poskytovatel](s-agentem.md#první-návštěva). Než mu svěříte údaje klienta, posuďte, jestli to vaše mlčenlivost
dovoluje.

Příkazy z článku spouštějte [po instalaci](rychly-start.md#instalace) v hlavní složce projektu. Alenka běží na macOS
a Ubuntu a nainstalovat ji může [i agent](../README.md#s-vlastním-agentem). Postup pro Windows
[zatím nemáme](../backlog/backlog_tech_windows_wsl.md), prohlédnout si ale můžete [ukázky zpráv](galerie.md).

## Leden: má klientka vstoupit do paušálního režimu?

> Programuji na volné noze. V roce 2026 jsem dostala 1 750 000 Kč a letos čekám totéž. Vyplatí se mi paušální režim?

Zatím klientka uplatňuje výdaje 60 %. Ve druhém pásmu by za rok 2027 ušetřila 32 894 Kč. Oznámení o vstupu ale musí
podat **do 11. ledna 2027**, na rozmyšlenou tedy nemá moc času.

Než jí vstup doporučíte, zeptejte se, kolik jí zákazníci na konci roku dlužili. Bude-li mít za rok 2027 paušální daň,
musí nezaplacené faktury zdanit už za rok 2026 a výdaje 60 % od nich neodečte (§ 23 odst. 8). U 200 000 Kč to na dani
a pojistném dělá 75 620 Kč.

| Daň a obě pojistná | Zůstane u výdajů 60 % | Vstoupí do druhého pásma | Rozdíl |
| --- | ---: | ---: | ---: |
| Za rok 2026 | 233 830 Kč | 309 450 Kč | +75 620 Kč |
| Za rok 2027 | 233 830 Kč | 200 936 Kč | −32 894 Kč |
| **Za oba roky** | 467 660 Kč | 510 386 Kč | **+42 726 Kč** |

Zvýšení za rok 2026 zaplatí jen jednou, kdežto úspora se může opakovat každý rok. Při stejné úspoře se jí vstup vyplatí,
když v režimu zůstane aspoň tři roky.

<!-- overit -->
```bash
python3 -B tools/flat_regime.py examples/pausalni-rezim.json
./alenka porovnej examples/scenare/pausalni-rezim.md --ucel odvody --striktni --detail
```

První příkaz porovná možnosti pro [rok 2027](../examples/pausalni-rezim.json) a připomene lhůtu i nezaplacené faktury.
Druhý spočítá, co vstup změní [za rok 2026](../examples/scenare/pausalni-rezim.md). Volba `--ucel odvody` znamená daň
a obě pojistná, `--detail` je rozepíše a `--striktni` ohlásí chybu, když k výpočtu něco chybí.

Při rozhovoru s klientkou myslete ještě na pár věcí:

- **Slevy ani odpočty v režimu neuplatní.** Počítáme jen se základní slevou na poplatníka. Kdyby klientka uplatňovala
  i dvě děti, vyšlo by jí druhé pásmo dráž už za samotný rok 2027.
- **Odhad nemusí vyjít.** Pro samotný rok 2027 zůstane druhé pásmo nejlevnější, i kdyby příjmy klesly o 221 251 Kč
  nebo stouply o 250 000 Kč.
- **Faktury nemusí být už v řádném přiznání.** Až po konci roku 2027 se ukáže, jestli klientka splnila podmínky
  paušální daně. Za rok 2026 pak stačí podat dodatečné přiznání a zaplatit daň
  [do termínu přiznání za rok 2027](vstup/prijmy.md#změna-způsobu-uplatnění-výdajů). Podávají se i opravné přehledy
  pro ČSSZ a zdravotní pojišťovnu.
- **Úhradu starých faktur počítáme do pásma.** [Zákon to výslovně neřeší](otazky.md#47-staré-faktury-zaplacené-v-paušálním-režimu--2a),
  do druhého pásma by ale klientka patřila i bez ní.
- **Ostatní podmínky vstupu** ověřte sami. Alenka třeba nezjistí, [jestli je klientka plátkyní DPH](hranice-modelu.md#paušální-režim).
- **Na zálohách** zaplatí za rok 2027 o 4 Kč víc, než uvádí tabulka, protože se
  [zaokrouhlují každý měsíc](otazky.md#10-roční-pojistné-v-paušálním-režimu).

## Březen: komu zavolat kvůli chybějící faktuře?

Pět klientů uplatňuje za rok 2026 skutečné výdaje a každému chybí faktura k platbě 100 000 Kč. Nikdo z nich není
plátcem DPH. Zavoláte nejdřív tomu, kdo vydělal nejvíc?

| Klient | Základ § 7 bez faktury | Ušetří na dani | na zdravotním | na důchodovém | Celkem |
| --- | ---: | ---: | ---: | ---: | ---: |
| E-shop vedle práce | 180 000 Kč | 15 000 Kč | 6 750 Kč | 28 908 Kč | **50 658 Kč** |
| Zubní ordinace | 2 000 000 Kč | 23 000 Kč | 6 750 Kč | 16 060 Kč | **45 810 Kč** |
| Knihkupectví | 700 000 Kč | 15 000 Kč | 6 750 Kč | 16 060 Kč | **37 810 Kč** |
| Květinářství | 300 000 Kč | 14 160 Kč | 0 Kč | 0 Kč | **14 160 Kč** |
| Keramická dílna | 200 000 Kč | 0 Kč | 0 Kč | 0 Kč | **0 Kč** |

**Nejvíc ušetří klient s nejmenším základem z podnikání.** E-shop vede zaměstnanec se mzdou 600 000 Kč. Slevu
na poplatníka vyčerpal už na ní, takže na dani ušetří celých 15 000 Kč. Základ z podnikání mu navíc klesne
pod rozhodnou částku 117 521 Kč a odpadne celé důchodové pojistné. Stačí k tomu doložit 62 480 Kč.

**Keramické dílně faktura neušetří nic.** Daň jí pokryje sleva na poplatníka a obě pojistná platí z minimálního základu.

U plátce DPH přičtěte ještě odpočet, o který bez dokladu přijde.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/chybejici-faktury.md --ucel odvody --striktni
```

[Ve scénáři](../examples/scenare/chybejici-faktury.md) má každý klient dvě varianty, bez faktury a s ní. Příkaz vypíše
celkovou úsporu a s volbou `--detail` i rozpis na daň a pojistné. U zaměstnance k tomu
[stačí roční mzda](scenare.md#když-znám-jen-roční-mzdu) z potvrzení. Ke scénáři vlastního klienta přidáte fakturu
dvěma řádky.

```alenka
varianta "S fakturou" z "Bez faktury"
    osvc.skutecneVydaje += 100 000 Kč
```

Až podle dokladu posoudíte, jestli lze výdaj uplatnit a jestli nepatří do odpisů. Předem ale víte, u koho má smysl ho
shánět.

## Před podáním: co v přiznání chybí?

Uložte přiznání fyzických osob z daňového softwaru nebo z EPO jako XML do jedné složky
a [přepočítejte je najednou](epo.md#přepočet-bez-scénáře).

```bash
./alenka epo prepocitej ~/priznani-2026/*.xml
```

Alenka vezme údaje, které jste do přiznání zadali, a ostatní řádky spočítá znovu. U šedesáti klientů může výpis
skončit třeba takhle.

```text
Souhrn  Sedí 59 z 60 přiznání.
Nesedí  soubor 42
```

Jména ani částky v něm nejsou. Název souboru a přesné rozdíly ukáže `--detail`.

**Na vynechaný údaj ale přepočet nepřijde.** Programátorka z ledna vám v únoru poslala potvrzení o daru 20 000 Kč.
Do [scénáře](../examples/scenare/dar-v-podkladech.md) jste ho zapsali, do [přiznání](../examples/epo-bez-daru.xml) už ne.

```bash
./alenka epo prepocitej examples/epo-bez-daru.xml
./alenka epo over examples/scenare/dar-v-podkladech.md examples/epo-bez-daru.xml
```

První příkaz hlásí **Sedí**, součty v přiznání totiž souhlasí. Druhý
[porovná přiznání se scénářem](epo.md#kontrola-xml). Upozorní, že na ř. 46 v přiznání chybí údaj, a ukáže, jak se to
přes základ a daň přeneslo až do doplatku. Tady jsou z výpisu tři řádky. Sloupec EPO ukazuje, co je v přiznání.

| Řádek | Položka | Scénář | EPO |
| --- | --- | ---: | ---: |
| 46 | Uplatněné dary | 20 000 Kč | — |
| 56 | Zaokrouhlený základ | 680 000 Kč | 700 000 Kč |
| 91 | Doplatek (+) / přeplatek (−) | 71 160 Kč | 74 160 Kč |

Bez druhé kontroly by klientka zaplatila o 3 000 Kč víc. Scénář ale sestavujte vždycky z podkladů. Kdybyste ho opsali
z přiznání, chyba by se přenesla i do něj.

## Kdy výsledku věřit

- **Žádný daňový poradce Alenku zatím neposoudil.** Vyzkoušejte ji proto nejdřív na případech, které už máte
  spočítané. [Dejte nám vědět](#vyšlo-vám-něco-jiného), jak to dopadlo.
- **Program i jeho pravidla píše umělá inteligence.** U vybraných výpočtů počítač matematickým důkazem ověří,
  že výsledek plyne ze zapsaných pravidel. Jestli pravidla odpovídají zákonu a případu vašeho klienta,
  [musíte posoudit vy](spolehlivost.md#co-ověřuje-projekt).
- **Pravidla se opírají o doslovné citace.** Jejich znění [porovnáváme s předpisy v e-Sbírce](overeni.md#citace).
- **Vyzkoušeli jsme na ní zadání Komory daňových poradců.** Z příkladů na daň z příjmů fyzických osob, které padly
  u zkoušek v roce 2025, jsme porovnali 60 hodnot. Liší se jediná, protože klíč uvádí daň před zaokrouhlením.
  V záznamech z [jara](../validation/priklady/kdp-zkousky-2025-jaro.json)
  a [podzimu](../validation/priklady/kdp-zkousky-2025-podzim.json) najdete i části zadání, které Alenka neumí.
- **Sporná místa vypisujeme.** U každé [výkladové otázky](otazky.md#rychlý-přehled) uvádíme, co jsme zvolili
  a co by změnilo jiné čtení zákona.
- **S některými klienty nepomůže.** Neumí třeba nerezidenty, vynětí zahraničních příjmů ani dodatečná
  přiznání. Projděte si předem [omezení podle situace](hranice-modelu.md#která-omezení-se-mě-týkají).

## Vyšlo vám něco jiného?

Napište nám to [na GitHub](https://github.com/darwin/lean-cz-taxes/issues). Stačí krátký scénář se změněnými částkami
a řádek, na kterém se rozcházíme. Hlášení je veřejné, proto si nejdřív přečtěte,
[jak případ anonymizovat](../CONTRIBUTING.md#jak-poslat-případ-z-praxe). Stejně nám pomůže váš názor na sporný výklad
nebo popis situace, kterou Alenka neumí.

## Jak vést vlastní případ

1. **Založte scénář** přes `./alenka zaloz` [ze šablony](podklady.md#začněte-šablonou) v soukromé složce. Místo jména
   klienta použijte třeba číslo spisu. Neznámé údaje zapište jako `?`, odhady s `~` a u částek uveďte zdroj.
   Příkaz `otazky` sestaví seznam, co si od klienta vyžádat.
2. **Než něco doporučíte,** zapište to jako druhou variantu a spusťte `porovnej` s volbami `--ucel` a `--striktni`.
   Účelem řeknete, na co se ptáte, třeba `odvody` nebo `doplatek`. Když
   [na to údaje nestačí](scenare.md#stačí-údaje-pro-moji-otázku), příkaz místo výsledku vypíše, co chybí.
3. **Klientovi pošlete** [výběr ke sdílení](nastroje.md#výběr-ke-sdílení) a připište podmínky svého závěru.
   Běžnou zprávu v HTML neposílejte, jsou v ní i skryté podklady.
4. **Do spisu** uložte scénář a [snímek výpočtu](podklady.md#snímek-výpočtu). Až se k případu vrátíte s novější verzí
   Alenky, poznáte, jestli výsledek změnily nové údaje, nebo nová verze.

S agentem můžete začít třeba takhle.

> Přečti si `skills/cz-taxes/SKILL.md`. Klient zvažuje od ledna 2027 paušální režim. Vyptej se mě na údaje, které
> k tomu potřebuješ, i na faktury, které mu na konci roku 2026 nikdo nezaplatil. Porovnej oba roky dohromady.

## Další otázky z praxe

| Co řešíte | Co můžete klientovi ukázat |
| --- | --- |
| Který rodič uplatní dítě? | [Daň obou rodičů i celé domácnosti](propojene-scenare.md#kdo-uplatní-klárku) při různých mzdách. |
| Proč se pojistné liší od našeho výpočtu? | [Vliv zaokrouhlení výdajů v EPO](halere.md) na účast vedlejší OSVČ na důchodovém pojištění. |
| Kolik DPH lze odečíst z opravy střechy? | [Rozdíl mezi nájmem kanceláří a ordinací](../examples/scenare/dph-najem.md) včetně ročního vypořádání. |
| Ze které s.r.o. vyplatit zisk? | [Příjem společníka a zůstatek v každé firmě](propojene-scenare.md#ze-které-firmy-vyplatit-zisk) pro různé kombinace výplat. |
| Jak se na dani projeví seskupení obchodů s deriváty? | [Výpočet pro oba výklady](../examples/scenare/vyklady.md) odděleně od vlivu zaokrouhlení ve formuláři. |
