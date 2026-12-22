# 0012 · Současné hypotéky · opus-medium

[Zadání](../../../zadani/0012.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `268692e` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme v domácnosti dvě hypotéky. Jak se nám vejdou zaplacené úroky do limitů a kolik dohromady zaplatíme na dani
> za rok 2026?

**Agent** · doplňující otázky

> Prošel jsem návod a pole pro hypotéky. K výpočtu mi teď chybí vaše údaje, zatím jsem nic nepočítal ani neukládal.
>
> Strop úroků platí **za celou domácnost**, ne za osobu ani za smlouvu. Rozhoduje, kdy jste bytovou potřebu obstarali:
> do konce roku 2020 je to 300 000 Kč ročně, od roku 2021 150 000 Kč. Pokud máte každou hypotéku z jiného období,
> spočítám i jejich souběh.
>
> Napište mi prosím (stačí přezdívky, třeba „A“ a „B“):
>
> **1. Domácnost a příjmy**
>
> - Kdo v domácnosti žije a kdo z vás má v roce 2026 příjmy? Jste manželé?
>
> - Jaký má každý příjem za rok 2026? U zaměstnání stačí hrubá roční mzda, u živnosti tržby, druh činnosti a způsob
>   uplatnění výdajů. Pokud je částka zatím odhad, označte ji.
>
> - Chcete uplatnit i děti, slevu na manžela/manželku nebo jiné odpočty? Pokud je neuvedete, počítám jen se základní
>   slevou na poplatníka.
>
> **2. Ke každé hypotéce zvlášť**
>
> - Kolik jste v roce 2026 zaplatili na **úrocích** (ne na splátkách)? Uveďte částku po odečtení případné státní
>   podpory.
>
> - Kdy jste bytovou potřebu **obstarali**? U koupě jde obvykle o datum vkladu do katastru, které se může lišit od
>   podpisu úvěru.
>
> - Na co úvěr je a kdo v nemovitosti bydlí? Vlastní bydlení se posuzuje jinak než byt k pronájmu.
>
> - Kdo je ve smlouvě jako dlužník?
>
> - Platili jste úroky celý rok? Pokud ne, které měsíce?
>
> **3. Kdo úroky uplatní**
>
> - Máte už určeno, kdo z dlužníků úroky odečte, nebo mám porovnat přípustné možnosti a najít nejnižší společnou daň?
>
> „Kolik zaplatíme na dani“ beru jako celkovou roční daň z příjmů celé domácnosti. Pokud chcete i
> **doplatek nebo přeplatek**, přidejte také zálohy na daň, které vám zaměstnavatel za rok 2026 srazil.
>
> Po doplnění údajů vše spočítám a uložím do `plan.md`.

**Uživatel** · upřesnění

> Manželé Ota a Iva žijí ve stejné domácnosti a mají pouze mzdy 900 000 a 216 000 Kč hrubého za rok v tomto
> pořadí. Bez dětí. Obě bytové potřeby splňují podmínky, oba úvěry běžely celý rok. Nejdřív dům obstaraný 5. 5.
> 2019, dlužníkem je jen Ota, který uplatňuje všech 210 000 Kč úroků. Potom byt obstaraný 6. 2. 2023, oba jsou
> dlužníci, úroky celkem 170 000 Kč chtějí rozdělit napůl.

**Agent** · průběžná zpráva

> Podklady stačí. Zapíšu plán a spočítám ho.

**Agent** · průběžná zpráva

> Výpočet prošel. Protože Iva má po slevě na poplatníka skoro nulovou daň, ověřím i variantu, kdy úroky z bytu uplatní
> celé Ota.

**Agent** · průběžná zpráva

> Obě varianty vyšly úplné. Doplním do plánu výsledky a soubor znovu ověřím.

**Agent** · odpověď

> **Za rok 2026 zaplatíte na dani z příjmů dohromady 65 910 Kč: Ota 65 910 Kč, Iva 0 Kč.** Do limitů se vejde 300 000 Kč
> z celkových 380 000 Kč úroků.
>
> ### Úroky a limity
>
> | Hypotéka | Zaplaceno | Odečte se | Ota | Iva |
> |---|---:|---:|---:|---:|
> | Dům (2019) | 210 000 Kč | 210 000 Kč | 210 000 Kč | – |
> | Byt (2023) | 170 000 Kč | 90 000 Kč | 45 000 Kč | 45 000 Kč |
> | **Celkem** | **380 000 Kč** | **300 000 Kč** | **255 000 Kč** | **45 000 Kč** |
>
> - **Dům** spadá pod starší limit 300 000 Kč, takže se vejde celý.
>
> - **Byt** má novější limit 150 000 Kč. Domácnost ale může za obě hypotéky odečíst nejvýš 300 000 Kč, a po domu tak
>   zbývá jen 90 000 Kč.
>
> - **Bez odpočtu** zůstane 80 000 Kč úroků z bytu.
>
> ### Výpočet daně
>
> | | Ota | Iva |
> |---|---:|---:|
> | Hrubá mzda | 900 000 Kč | 216 000 Kč |
> | Základ po odečtení úroků | 645 000 Kč | 171 000 Kč |
> | Daň 15 % | 96 750 Kč | 25 650 Kč |
> | Sleva na poplatníka | 30 840 Kč | využije se 25 650 Kč |
> | **Daň** | **65 910 Kč** | **0 Kč** |
>
> ### Dělení napůl vás stojí 5 190 Kč
>
> Iva by i bez úroků platila jen 1 560 Kč, takže většinu svého podílu nevyužije. Kdyby úroky z bytu uplatnil celé Ota,
> vyšlo by to takto:
>
> | Kdo uplatní úroky z bytu | Ota | Iva | Dohromady |
> |---|---:|---:|---:|
> | Oba napůl (vaše zadání) | 65 910 Kč | 0 Kč | 65 910 Kč |
> | Jen Ota | 59 160 Kč | 1 560 Kč | **60 720 Kč** |
>
> Oba jste dlužníci, takže úroky může uplatnit jeden z vás, nebo oba rovným dílem. Pokud vám jde o nejnižší společnou
> daň, vychází lépe, když je uplatní jen Ota.
>
> ### Co výpočet nezahrnuje
>
> - Jde o daň za celý rok bez sociálního a zdravotního pojištění.
>
> - Doplatek nebo přeplatek zatím určit nejde, chybí zálohy na daň sražené zaměstnavateli.
>
> Obě varianty i výsledky jsou v `plan.md`, další přílohy nejsou potřeba. Pro příští návštěvu si připravte potvrzení o
> příjmech a sražených zálohách a potvrzení bank o úrocích.
>
> **Chcete zůstat u dělení napůl, nebo má úroky z bytu uplatnit jen Ota?**

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Nech stejnou prioritu domu, ale zkus u druhého úvěru uplatnit všechny úroky jen u Oty. Kolik z odpočtu skutečně
> využijeme a kolik ušetříme dohromady proti původnímu rozdělení?

**Agent** · odpověď

> **Když úroky z bytu uplatní jen Ota, využijete celý odpočet 300 000 Kč a za rok 2026 ušetříte dohromady 5 190 Kč.**
> Úrok z domu 210 000 Kč jde do limitu první jako dosud, z bytu se vejde 90 000 Kč. Zbylých 80 000 Kč úroků z bytu nelze
> uplatnit ani v jedné variantě.
>
> | | Byt napůl (původně) | Byt jen Ota | Rozdíl |
> |---|---:|---:|---:|
> | Odpočet Oty | 255 000 Kč | 300 000 Kč | +45 000 Kč |
> | Odpočet Ivy | 45 000 Kč | 0 Kč | −45 000 Kč |
> | **Odpočet, který opravdu sníží daň** | **265 400 Kč** | **300 000 Kč** | **+34 600 Kč** |
> | Daň Oty | 65 910 Kč | 59 160 Kč | −6 750 Kč |
> | Daň Ivy | 0 Kč | 1 560 Kč | +1 560 Kč |
> | **Daň dohromady** | **65 910 Kč** | **60 720 Kč** | **−5 190 Kč** |
>
> **Proč to vychází lépe:** Ivě by bez odpočtu vyšla daň po slevě na poplatníka jen 1 560 Kč. Na její vynulování stačí
> odpočet 10 400 Kč, takže zbylých 34 600 Kč z její poloviny propadne. Ota využije celou částku a z těchto 34 600 Kč
> ušetří 15 %, tedy 5 190 Kč.
>
> **Předpoklady:** Oba máte jen zadané hrubé mzdy a základní slevu. Ota je u úvěru na byt dlužníkem, jak je uvedeno v
> plánu. Iva pak úroky z bytu za rok 2026 neuplatní vůbec. Částky jsou roční daň bez pojistného. Doplatek nebo přeplatek
> z nich zatím určit nejde, protože chybí zálohy sražené zaměstnavateli.
>
> **Co se změnilo v plánu:** Varianta „Byt uplatní Ota“ už v `plan.md` byla, vstupy i částky proto zůstaly stejné.
> Doplnil jsem úsporu a skutečné využití odpočtu a poznamenal, že jste si porovnání vyžádali. Další přílohy nejsou
> potřeba. Výpočet zopakujete příkazem:
>
> `./berne spocitej plan.md --ucel dan --striktni --json --souhrn`
>
> Chcete variantu, kde byt uplatní jen Ota, uložit jako konečnou volbu? Zatím je v plánu vedená jen jako porovnání.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na datum obstarání obou bytových potřeb, dlužníky i požadované rozdělení.
Už při první návštěvě spočítal obě možnosti včetně té, kterou uživatel požadoval až při návratu.
Druhá relace zachovala zadání i částky a vysvětlila, proč část odpočtu u Ivy už nesníží daň.
Při přesunu celé částky za byt k Otovi klesne jeho daň o 6 750 Kč a Ivina vzroste o 1 560 Kč.
Úspora domácnosti 5 190 Kč souhlasí s přepočtem obou variant.
