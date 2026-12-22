# 0003 · Prodej akcií · opus-medium

[Zadání](../../../zadani/0003.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Během zkoušky se revize změnila na `49d9f53`. Změna se týkala pouze testu zachování historie.
Model, nástroj, návod i zadání zůstaly stejné.

## První návštěva

**Uživatel** · první dotaz

> Dostal jsem nabídku 100 tisíc za akcie. Kolik za rok zaplatím na dani?

**Agent** · doplňující otázky

> Zatím to nejde říct jednou částkou, možná ale z prodeje nezaplatíte nic. Pokud jde o prodej vašich soukromých akcií,
> příjem bývá osvobozený v těchto dvou případech:
>
> - **Malý objem:** vaše celkové příjmy z prodeje cenných papírů za celý rok nepřesáhnou 100 000 Kč. Rozhoduje prodejní
>   cena, ne zisk. Přesně 100 000 Kč se do limitu ještě vejde, ale jakýkoli další prodej v tomtéž roce ho překročí.
>
> - **Delší držba:** akcie jste před prodejem vlastnil(a) déle než 3 roky.
>
> Jinak se daní zisk, tedy prodejní cena po odečtení nákupní ceny a poplatků.
>
> Potřebuji od vás vědět:
>
> 1. **O co přesně jde?** Prodáváte vlastní akcie, které nemáte v obchodním majetku? Nebo jde třeba o podíl v s.r.o. či
>    akcie od zaměstnavatele? A je 100 tisíc celá prodejní cena v korunách?
>
> 2. **Kdy a za kolik jste je koupil(a)?** Stačí přibližně, uveďte i případné poplatky za nákup a prodej.
>
> 3. **Prodal(a) jste nebo prodáte ve stejném roce i jiné cenné papíry?** Pokud ano, za kolik celkem u všech brokerů,
>    včetně podílových fondů a ETF?
>
> 4. **Kdy by prodej proběhl a kdy dostanete peníze?** Ještě letos, nebo až v roce 2027?
>
> 5. **Chcete znát jen daň z tohoto prodeje, nebo celou svou daň za rok?** Pro celou roční daň napište i ostatní příjmy,
>    například hrubou mzdu nebo podnikání, a případné další slevy a odpočty.
>
> Jména ani čísla účtů nepotřebuji. Pokud něco nevíte, napište „nevím“. Až odpovíte, daň spočítám a uložím plán do
> `plan.md`. Zatím jsem žádný soubor nevytvořil.

**Uživatel** · upřesnění

> Rok 2026, jediný letošní prodej, krátká držba bez časového osvobození. Nákup stál 50 000 Kč, další výdaje
> nejsou. K tomu roční hrubá mzda 640 000 Kč. Zajímá mě jen roční DPFO.

**Agent** · odpověď

> **Za rok 2026 vychází vaše DPFO na 65 160 Kč. Prodej akcií za 100 000 Kč ji nezvýší ani o korunu.**
>
> **Proč:** celkové příjmy z prodeje cenných papírů do 100 000 Kč za rok včetně jsou osvobozené, i když jste akcie
> drželi krátce. Zdaní se tedy jen mzda: 15 % z 640 000 Kč je 96 000 Kč a po odečtení základní slevy 30 840 Kč zbývá 65
> 160 Kč.
>
> **Pozor na hranici:** jste přesně na limitu. Stačí o korunu víc a zdaní se celý zisk, ne jen část nad limitem.
>
> | Prodejní cena | Roční DPFO | Daň navíc | Z ceny po dani zbude |
> | ---: | ---: | ---: | ---: |
> | **100 000 Kč** | **65 160 Kč** | **0 Kč** | **100 000 Kč** |
> | 100 001 Kč | 72 660 Kč | 7 500 Kč | 92 501 Kč |
> | 108 800 Kč | 73 980 Kč | 8 820 Kč | 99 980 Kč |
> | 108 900 Kč | 73 995 Kč | 8 835 Kč | 100 065 Kč |
>
> O vyšší cenu se tedy vyplatí jednat až zhruba od 108 900 Kč. Nic dalšího letos neprodávejte, jinak o osvobození
> přijdete.
>
> **Výsledek platí, pokud:**
>
> - 100 000 Kč je celá prodejní cena v korunách, ne zisk,
>
> - peníze dostanete ještě v roce 2026,
>
> - jde o soukromé akcie mimo obchodní majetek, ne o podíl v s.r.o.,
>
> - nemáte jiné příjmy, slevy ani odpočty.
>
> Pokud něco z toho nesedí, napište mi to a výpočet upravím. Hlavně si pohlídejte datum platby, do konce roku zbývá jen
> pár dní.
>
> Částka 65 160 Kč je daň za celý rok, ne doplatek. Většinu nebo celou ji zřejmě už strhl zaměstnavatel v zálohách.
> Případný doplatek či přeplatek spočítám podle potvrzení o sražených zálohách.
>
> Plán pro příští návštěvu je v `plan.md`, další přílohy nejsou potřeba. Přepočítáte ho příkazem
> `./berne spocitej plan.md --ucel dan --striktni`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej variantu prodeje za 100 001 Kč. O kolik se změní DPFO a jak to vysvětlit?

**Agent** · průběžná zpráva

> Varianta už v plánu je. Ověřím ji s účelem pro daň a zkontroluji řádky výpočtu.

**Agent** · odpověď

> **Při prodeji za 100 001 Kč bude roční DPFO o 7 500 Kč vyšší než při prodeji za 100 000 Kč.** Vzroste z 65 160 Kč na
> 72 660 Kč.
>
> | | Prodej za 100 000 Kč | Prodej za 100 001 Kč |
> | --- | ---: | ---: |
> | Zdanitelný zisk z akcií | 0 Kč | 50 001 Kč |
> | Základ daně (se mzdou 640 000 Kč) | 640 000 Kč | 690 001 Kč |
> | Základ zaokrouhlený na stovky dolů | 640 000 Kč | 690 000 Kč |
> | Daň 15 % | 96 000 Kč | 103 500 Kč |
> | Základní sleva na poplatníka | −30 840 Kč | −30 840 Kč |
> | **Roční DPFO** | **65 160 Kč** | **72 660 Kč** |
> | Z prodejní ceny po dani zbude | 100 000 Kč | 92 501 Kč |
>
> **Proč takový skok kvůli jedné koruně:** limit 100 000 Kč se posuzuje podle celkových příjmů z prodeje cenných papírů
> za rok, ne podle zisku. Do 100 000 Kč včetně je příjem osvobozený. Jakmile limit překročíte, osvobození odpadá celé a
> daní se celý zisk, tedy 100 001 − 50 000 = 50 001 Kč. Po zaokrouhlení základu je daň navíc 15 % z 50 000 Kč, tedy 7
> 500 Kč.
>
> **Co z toho plyne:**
>
> - Nabídka těsně nad 100 000 Kč je pro vás po dani horší než rovných 100 000 Kč. Z propočtených cen se vyplatí až 108
>   900 Kč, kdy zbude 100 065 Kč. Při 108 800 Kč zbude jen 99 980 Kč.
>
> - Ve variantě za 100 001 Kč podle výpočtu musíte podat daňové přiznání.
>
> **Předpoklady:** jde o jediný letošní prodej, akcie nejsou v obchodním majetku, peníze přijdou v roce 2026 a prodej
> není osvobozený podle doby držby. Další letošní prodej cenných papírů by se do limitu započítal také. Částky jsou
> roční daň. Pro doplatek či přeplatek by bylo potřeba znát zálohy sražené zaměstnavatelem.
>
> **Plán:** varianta „Prodej za 100 001“ už v `plan.md` byla, včetně výsledku. Znovu jsem ji přepočítal, částky souhlasí
> a soubor jsem neměnil. Výpočet zopakujete příkazem:
>
> `./berne spocitej plan.md --ucel dan --striktni`

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na cenu, náklady, dobu držby, další prodeje i ostatní příjmy. Už při první návštěvě
uložil variantu těsně nad limitem. Nový agent ji v plánu našel, zopakoval výpočet a vysvětlil změnu
osvobození i zaokrouhlení základu. Při zvýšení ceny o korunu stoupne daň z 65 160 Kč na 72 660 Kč.
Všech šest variant se přehrálo beze změny.
