# 0011 · Dítě po půlrocích · opus-medium

[Zadání](../../../zadani/0011.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> S manželem chceme vidět, kolik celkem zaplatíme na dani za rok 2026, když dceru uplatní on. Rodinu ulož zvlášť
> do rodina.md, budeme to používat opakovaně.

**Agent** · doplňující otázky

> Spočítám součet vaší roční daně po slevách a daňovém zvýhodnění na dceru. Soubory zatím nezakládám, protože mi chybí
> tyto údaje:
>
> 1. **Jaké příjmy budete mít vy a manžel každý za celý rok 2026?** U zaměstnání stačí hrubá mzda za rok. U podnikání
>    napište druh činnosti, tržby a zda uplatňujete výdaje paušálem, nebo ve skutečné výši. Uveďte i další zdanitelné
>    příjmy. Kdo příjem nemá, napište nulu. Odhady prosím označte.
>
> 2. **Je dcera vaše jediné vyživované dítě v domácnosti?** Pokud ne, kolik dětí máte a jako kolikáté v pořadí se
>    uplatňuje?
>
> 3. **Trvá nárok na dceru celý rok 2026?** Tedy žila s vámi po všech 12 měsíců a byla nezletilá, nebo do 26 let
>    studovala? Pokud ne, napište, od kdy do kdy. Uveďte také, jestli má průkaz ZTP/P.
>
> Manžel by dceru uplatnil za všechny měsíce nároku. Pokud to má být jinak, napište mi to. Jména ani rodná čísla
> nepotřebuji, v souborech použiju označení „já“, „manžel“ a „dcera“.
>
> Základní slevu na poplatníka započítám vám oběma. Jiné slevy a odpočty, třeba úroky z hypotéky nebo penzijní spoření,
> zahrnu, jen pokud mi je uvedete.
>
> Po doplnění uložím rodinu do `rodina.md` a výpočet pro rok 2026 do `plan.md`, který na ni naváže. Rodinu pak půjde
> použít i pro další výpočty.

**Uživatel** · upřesnění

> Jsme Lea a Petr, manželé, a s jedinou dcerou Julií žijeme ve společné domácnosti celý rok. Julie je první dítě,
> bez ZTP/P. Podmínky pro uplatnění plníme oba celý rok. Já mám hrubou mzdu za rok 114 000 Kč, Petr 720 000 Kč.
> Pouze zaměstnání, u každého jen základní sleva. Petr uplatní všech dvanáct měsíců. Zajímá nás součet po
> bonusech.

**Agent** · odpověď

> **Když Julii uplatní Petr na celý rok, zaplatíte za rok 2026 na dani dohromady 61 956 Kč.**
>
> | | Lea | Petr |
> |---|---:|---:|
> | Hrubá mzda | 114 000 Kč | 720 000 Kč |
> | Daň 15 % | 17 100 Kč | 108 000 Kč |
> | Základní sleva | −30 840 Kč | −30 840 Kč |
> | Zvýhodnění na Julii | – | −15 204 Kč |
> | **Daň po bonusu** | **0 Kč** | **61 956 Kč** |
>
> - **Lea:** vaše sleva je vyšší než daň, takže neplatíte nic. Nevyužitý zbytek slevy se nevyplácí ani nepřevádí na
>   Petra.
>
> - **Petr:** zvýhodnění na Julii využije celé jako snížení daně. Bonus proto nevzniká ani jednomu z vás.
>
> Částka je daň za celý rok, ne doplatek. Nezahrnuje sociální a zdravotní pojištění. Pro doplatek nebo přeplatek bych
> potřeboval zálohy na daň a případné bonusy z potvrzení od zaměstnavatelů. Podle potvrzení pak ověřte i roční mzdy.
>
> **Uložené soubory**
>
> - `rodina.md` obsahuje jen vás tři, manželství a údaje o Julii. Příjmy ani to, kdo ji uplatní, v něm nejsou, takže ho
>   můžete použít opakovaně. Pro jiný rok ověřte, že údaje stále platí.
>
> - `plan.md` rodinu načítá a obsahuje mzdy, volbu Petra, výsledek a body pro příští návštěvu.
>
> Kontrola plánu proběhla bez upozornění a nic v něm nechybí. Výpočet zopakujete příkazem:
>
> `./berne spocitej plan.md --ucel dan --striktni`

**Uložené soubory** · [plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [rodina.md](prvni/rodina.md)

**Uživatel** · návrat k plánu

> Co by se změnilo, kdyby Petr uplatnil jen leden až červen a já červenec až prosinec? Přidej takovou variantu a
> porovnej nás i domácnost.

**Agent** · průběžná zpráva

> Variantu s půlročním rozdělením už mám v `plan.md` a ověřil jsem i hranici pro bonus. Teď ji spočítám, porovnám s
> původní a výsledek dopíšu do plánu.

**Agent** · odpověď

> Při půlročním rozdělení by domácnost za rok 2026 zaplatila na dani **o 7 602 Kč víc**. Celé zvýšení by šlo za Petrem,
> vám by se daň nezměnila.
>
> | Roční daň po bonusu | Celý rok Petr | Petr 1–6, vy 7–12 | Změna |
> |---|---:|---:|---:|
> | Vy (Lea) | 0 Kč | 0 Kč | 0 Kč |
> | Petr | 61 956 Kč | 69 558 Kč | +7 602 Kč |
> | **Domácnost** | **61 956 Kč** | **69 558 Kč** | **+7 602 Kč** |
>
> **Proč to tak vychází**
>
> - **Petr** by místo celého zvýhodnění na Julii (15 204 Kč) uplatnil jen polovinu, tedy 7 602 Kč.
>
> - **Vy** byste svou polovinu nevyužila. Vaši daň 17 100 Kč pokryje už základní sleva na poplatníka 30 840 Kč.
>
> - **Bonus** by vám stát nevyplatil, protože na něj je letos potřeba příjem alespoň 134 400 Kč a vy máte 114 000 Kč. Od
>   této hranice byste dostala bonus 7 602 Kč a domácnost by při stejné Petrově mzdě vyšla v obou variantách nastejno.
>
> Z těchto dvou možností je tedy pro domácnost levnější, když Julii uplatní celý rok Petr.
>
> **Z čeho počítám:** mzdy 114 000 Kč a 720 000 Kč máme zatím jen podle vašeho sdělení. Jde o celoroční daň bez
> sociálního a zdravotního pojištění. Doplatek ani přeplatek z ní nepoznáte, protože nemáme sražené zálohy a případné už
> vyplacené bonusy.
>
> **Co je nového v plánu:** do `plan.md` jsem přidal variantu „Julii uplatní každý půl roku“, srovnávací tabulku a
> připomínku ohlídat hranici pro bonus. Původní varianta i `rodina.md` zůstaly beze změny. Srovnání zopakujete příkazem:
>
> `./berne porovnej plan.md --ucel dan --striktni`
>
> Příště se hodí potvrzení o příjmech od obou zaměstnavatelů. Ověříme podle nich mzdy a dopočítáme doplatek nebo
> přeplatek.

**Uložené soubory** · [plan.md](druha/plan.md) · [rodina.md](druha/rodina.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na příjmy obou manželů a nárok na dceru. Rodinu uložil odděleně a druhá návštěva ji
nezměnila. Při rozdělení měsíců se Petrova daň zvýší o 7 602 Kč, Lea při zadané mzdě bonus nedostane.
V samostatné kopii jsme ověřili i tvrzení o hranici pro bonus. Po změně samotné Leiny mzdy na 134 400 Kč
vychází domácnosti v obou variantách shodně 61 956 Kč.
