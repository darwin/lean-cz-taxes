# Kdy se na výsledek mohu spolehnout?

[První výpočet](rychly-start.md) · [Jak číst výsledky](vystup.md) · [Hranice modelu](hranice-modelu.md)

**Nejdřív si ujasněte, kterou částku potřebujete.** Z podkladů, které stačí k porovnání roční daně,
ještě nemusí jít určit doplatek ani peníze, které vám zůstanou na účtu.

## Jeden byt, dvě otázky

V [příkladu s nájmem](../examples/scenare/najem.md) známe roční nájemné a daňově uznatelné výdaje.
Pronajímatel nemá další příjmy. Vyzkoušejte si z kořene projektu, co z toho lze zjistit.

<!-- overit -->
```bash
./alenka otazky examples/scenare/najem.md
./alenka porovnej examples/scenare/najem.md --ucel dan --striktni
./alenka over examples/scenare/najem.md --ucel tok
```

- **Co ještě čeká na doplnění?** Ve scénáři nejsou otazníky ani označené odhady.
- **Jak se změní roční daň?** Při skutečných výdajích vychází o **1 800 Kč méně** než při paušálních.
  Obě varianty prošly přísnou kontrolou pro tento účel.
- **Kolik mi zbude?** U obou variant uvidíte upozornění `tok.chybi`. Doplňte skutečně přijaté a zaplacené
  peníze do `tok.prijato` a `tok.zaplaceno`. Z daňově uznatelných výdajů nelze vyčíst, kdy peníze odešly.
  Se stejným vstupem by přísná kontrola s `--ucel tok` skončila chybou.

## Před rozhodnutím

1. **Sedí podklady?** Zkontrolujte rok, osobu a výchozí variantu. Přes `ukaz` dohledáte převzaté hodnoty
   i jejich původ. Porovnejte je s doklady. Úplně vynechaný příjem může zůstat bez upozornění.
2. **Lze částky porovnat?** Pro roční varianty zvolte [účel](scenare.md#stačí-údaje-pro-moji-otázku)
   a přidejte `--striktni`. Použijte stejný výběr při kontrole i výpočtu. U neúplných nebo nesrovnatelných
   variant nevybírejte vítěze. [Pomlčka ani chybějící hodnota neznamená nulu](vystup.md#nula-chybějící-údaj-a-pomlčka).
3. **Na čem výsledek závisí?** Přečtěte si upozornění i po úspěšné kontrole. Odhad ověřte proti dokladu
   nebo přepočítejte jako další variantu. Pokud [jiný výklad](vystup.md#jak-číst-porovnání-výkladů) či
   [korekce podle formuláře](vystup.md#jak-dohledat-korekci) změní závěr, uveďte obě možnosti.
4. **Odpovídá model vaší situaci?** Projděte [omezení pro svou oblast](hranice-modelu.md#která-omezení-se-mě-týkají)
   a [otevřené otázky](otazky.md). Když výsledek stojí na sporném zařazení příjmu nebo nedoloženém nároku,
   ověřte právě tento bod s daňovým poradcem. Pro [konzultaci](nastroje.md#výběr-ke-sdílení) stačí vybrané výsledky.

## Co ověřuje projekt

| Otázka | Co lze ověřit | Co zůstává na vás |
| --- | --- | --- |
| Počítá model podle popsaného pravidla? | [Věty v Leanu](vystup.md#věty-k-použitým-pravidlům) mají konkrétní předpoklady. U vybraných výpočtů ověří [`dukaz`](vystup.md#důkaz-výpočtu) i výsledek pro váš vstup. | Zda předpoklady odpovídají skutečnosti. |
| Odkud pravidlo pochází? | [Citace](overeni.md#citace) se porovnávají se zněním předpisu pro dané období. | Zda výklad platí i pro váš případ a nechybí výjimka. |
| Vyšla částka i jinde? | [Vnější případy](overeni.md#přehled-a-pokrytí) zachycují konkrétní příklady a známé odchylky. | Zda se shodují vstupy, období a verze formuláře. |

Při návratu ke staršímu výsledku porovnejte [verzi modelu](nastroje.md#jak-poznat-verzi-modelu).
Změny vstupů a přepočet se stejnými údaji rozlišíte pomocí [snímků](podklady.md#co-se-od-ledna-změnilo).
