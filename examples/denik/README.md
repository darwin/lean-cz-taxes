# Jeden živnostník ve třech letech

> Tady je moje složka s daněmi. Kolik mě nakonec stál rok 2026 proti lednovému plánu?
> Co mám ještě potvrdit pro rok 2027?

Za rok 2026 vyšly roční odvody na **158 244 Kč**, o **5 732 Kč víc** proti lednovému plánu.
Pro rok 2027 zbývá potvrdit tržby a uznatelné úroky. Proč se tedy v prosincové variantě pořád
ptáme na dar? Je to pracovní verze z doby, kdy potvrzení teprve mělo přijít. [Výhled](vyhled.md)
vybírá pro rok 2026 už uzavřenou variantu.

Příběh je syntetický včetně budoucích dat potvrzení. Počítáme s českým rezidentem,
jediným příjmem z běžné živnosti, výdaji procentem a základní slevou na poplatníka.
Další údaje se v průběhu roku mění. Otázky ukazují, jak práci předat agentovi bez staré konverzace.

## Co otevřít při návratu

| Soubor | K čemu slouží |
| --- | --- |
| [2025/skutecnost.md](2025/skutecnost.md) | Uzavřený rok s potvrzenými tržbami a zaplacenými zálohami |
| [2026/plan.md](2026/plan.md) | Pět postupně doplňovaných variant od ledna po uzavření roku |
| [2026/uver.md](2026/uver.md) | Původní odhad úroků a počet měsíců uplatnění |
| [vyhled.md](vyhled.md) | Výběr ze dvou ročních dokumentů a změny pro další rok |

Po sestavení projektu spusťte z jeho kořene tyto příkazy.

<!-- overit -->
```bash
./alenka otazky examples/denik/vyhled.md
./alenka roky examples/denik/vyhled.md --ucel odvody --striktni
```

## 1. Uzavření roku 2025

> Za celý rok jsem utržil 1,1 milionu. Zaplatil jsem 30 tisíc na zálohách na daň.
> Budu ještě něco doplácet?

Agent ověří druh příjmů a výdajů, měsíce činnosti a skutečné platby. V ročním souboru je uvedeno
i to, že ze zaměstnání nebyly sraženy žádné zálohy. Model počítá daň 35 160 Kč. Po odečtení
záloh vychází **doplatek DPFO 5 160 Kč**. Pojistná mají vlastní vypořádání.

<!-- overit -->
```bash
./alenka spocitej examples/denik/2025/skutecnost.md --ucel doplatek --striktni
```

## 2. Lednový plán a dubnová zakázka

> Plánuji tržby 1,2 milionu. Mám nabídku další zakázky za 150 tisíc. Jak se změní odvody?

Agent si nechá potvrdit, že zakázka bude celá uhrazena letos. Ve variantě „Se zakázkou“
[zvýší lednový odhad tržeb](../../doc/scenare.md#změny-proti-základu) o 150 000 Kč. Odhad úroků 36 000 Kč
se dál přebírá z podkladu.
Roční odvody rostou o **18 636 Kč**. O kolik víc peněz zůstane po zaplacení nákladů,
z těchto vstupů určit nelze. Chybí skutečný pohyb peněz.

## 3. Změna v rodině

> V červenci se nám narodilo dítě. Zakázku jsem vzal. Co to změní proti dubnu?

Agent zjistí, že jde o první dítě a od července do prosince ho uplatní výlučně tento rodič.
Do další varianty přidá jen seznam dětí s příslušnými měsíci. Při stejných tržbách a úrocích
klesne daň i součet odvodů o **7 602 Kč**.

## 4. Čekání na potvrzení

> V prosinci jsem přispěl spolku. Částka, kterou mohu uplatnit, je zatím neznámá.
> Můžeme spočítat aspoň dosavadní varianty?

V oddílu „Čekám na dar“ najde agent `odpocty.dary = ?`. Ke stejnému oddílu patří i dva
zděděné odhady. Příkaz `otazky` ukáže, na který soubor a řádek se vrátit. Výběr `--pripravene`
zachová v porovnání všechny varianty bez otazníků. Když uživatel požádá o kontrolu celého
souboru včetně historické pracovní verze, samotný `over` na otazník dál upozorní chybou.

<!-- overit -->
```bash
./alenka otazky examples/denik/2026/plan.md --varianta "Čekám na dar"
./alenka porovnej examples/denik/2026/plan.md --pripravene --ucel odvody --striktni
```

## 5. Skutečnost proti plánu

> Tržby jsou nakonec 1 320 000 Kč, uznatelné úroky 34 500 Kč a potvrzený dar 12 000 Kč.
> Na daň jsem zaplatil 28 200 Kč. Jak to dopadlo?

Agent přidá „Skutečnost“ jako další variantu z posledního úplného plánu „Po narození“.
Vedle částek zapíše zdroj a den potvrzení. Úroky převezme z potvrzení banky, počet měsíců
dál ze společného podkladu. Původní odhad i prosincový dotaz zůstanou v historii.

| Varianta 2026 | Roční odvody | Rozdíl proti přímému základu |
| --- | ---: | ---: |
| Leden | 152 512 Kč | — |
| Se zakázkou | 171 148 Kč | +18 636 Kč |
| Po narození | 163 546 Kč | −7 602 Kč |
| Skutečnost | 158 244 Kč | −5 302 Kč |

Proti červenci klesly odvody o 5 302 Kč. Proti lednu vzrostly o 5 732 Kč. U každého rozdílu
proto pojmenujte základ. Z roční daně 33 783 Kč po započtení plateb zbývá **doplatit 5 583 Kč**.

<!-- overit -->
```bash
./alenka ukaz examples/denik/2026/plan.md --varianta "Skutečnost"
./alenka spocitej examples/denik/2026/plan.md --varianta "Skutečnost" --ucel doplatek --striktni
```

## 6. Výhled na rok 2027

> V roce 2027 čekám tržby 1 450 000 Kč. Dítě budu uplatňovat celý rok. Úroky odhaduji na 31 tisíc.
> S dalším darem nepočítám.

Agent zkontroluje, co se skutečně opakuje. V [řadě let](vyhled.md) nahradí seznam měsíců dítěte,
odstraní loňský dar a označí nové odhady. Potvrzené zálohy za rok 2026 se nezdědí. Výpočet
pro rok 2027 přenese dvě předpokládané zálohy po 13 600 Kč. Jejich skutečnou úhradu teprve
ověří uživatel. Pro měsíční rozpis záloh na pojistná chybí měsíc podání přehledů.

| Rok | Daň po bonusu | Zdravotní OSVČ | Důchodové OSVČ | Roční odvody |
| --- | ---: | ---: | ---: | ---: |
| 2025 | 35 160 Kč | 37 712 Kč | 70 664 Kč | 143 536 Kč |
| 2026 | 33 783 Kč | 39 664 Kč | 84 797 Kč | 158 244 Kč |
| 2027 | 36 306 Kč | 41 848 Kč | 93 148 Kč | 171 302 Kč |

## Jak uchovat uzavřený rok

V ukázce se oba roční soubory čtou znovu. Když chcete zachovat tehdejší vstupy i po změně
společného podkladu, uložte si [snímek](../../doc/podklady.md#snímek-výpočtu) do soukromé složky.
V následujícím příkladu předpokládáme kopii celé složky `denik` v `~/moje-dane`.

```bash
./alenka snimek vytvor ~/moje-dane/2026/plan.md --varianta "Skutečnost" --ucel odvody --striktni --vystup ~/moje-dane/2026/uzavreno.json
```

V soukromém `vyhled.md` nahraďte jen řádek převzetí pro rok 2026 zápisem
`prevezmi "2026/uzavreno.json" variantu "Skutečnost"`. Zopakujte výpočet řady a zkontrolujte
v `ukaz`, odkud podklady pocházejí. Příkaz `snimek porovnej` nad snímkem pak samostatně ověří,
zda by stejný roční vstup po aktualizaci modelu dal stejný výsledek.

[Zápis scénářů](../../doc/scenare.md) · [Návod pro agenta](../../skills/alenka-dane/SKILL.md) ·
[Jak příběh ověřujeme](../../tests/test_planning.py)
