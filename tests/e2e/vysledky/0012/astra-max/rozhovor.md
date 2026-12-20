# 0012 · Současné hypotéky · astra-max

[Zadání](../../../zadani/0012.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Máme v domácnosti dvě hypotéky. Jak se nám vejdou zaplacené úroky do limitů a kolik dohromady zaplatíme na dani
> za rok 2026?

**Agent** · průběžná zpráva

> Nejdřív si přečtu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` počítá odpočet úroků za domácnost.
> Pak se zeptám na údaje potřebné pro výpočet.

**Agent** · doplňující otázky

> Koho mám zahrnout do součtu daně za rok 2026 a jaké měl každý příjmy? Stačí označení A a B, u zaměstnání roční hrubá
> mzda. Pokud jste nebyli ve společné domácnosti celý rok, uveďte i měsíce.
>
> U každé hypotéky zvlášť prosím napište
>
> - přesné datum obstarání bytové potřeby (při refinancování původní datum),
>
> - zaplacené úroky za rok 2026, kolik z nich splňuje podmínky odpočtu před limitem a za které měsíce jste úroky
>   platili,
>
> - kdo je dlužníkem a kdo odpočet uplatní (jeden z oprávněných dlužníků, nebo všichni rovným dílem).
>
> V jakém pořadí chcete úvěry do společného limitu započítat? Pokud pořadí ani rozdělení nemáte vybrané, můžu možnosti
> porovnat.

**Uživatel** · upřesnění

> Manželé Ota a Iva žijí ve stejné domácnosti a mají pouze mzdy 900 000 a 216 000 Kč hrubého za rok v tomto
> pořadí. Bez dětí. Obě bytové potřeby splňují podmínky, oba úvěry běžely celý rok. Nejdřív dům obstaraný 5. 5.
> 2019, dlužníkem je jen Ota, který uplatňuje všech 210 000 Kč úroků. Potom byt obstaraný 6. 2. 2023, oba jsou
> dlužníci, úroky celkem 170 000 Kč chtějí rozdělit napůl.

**Agent** · průběžná zpráva

> Podklady jsou úplné. Do `plan.md` zapíšu nejdřív dům a potom byt. Ověřím, kolik ze společného limitu zbude na byt a
> jak se jeho polovina projeví v dani každého z manželů.

**Agent** · průběžná zpráva

> Na byt po započtení domu zbývá 90 000 Kč, tedy 45 000 Kč pro každého. Do plánu jsem doplnil i rozpis, proč se
> zbývajících 80 000 Kč nevejde do limitů. Teď ověřím uložený výpočet za domácnost i za každého zvlášť.

**Agent** · odpověď

> Za rok 2026 zaplatíte dohromady na dani z příjmů **65 910 Kč**. Ze zaplacených úroků 380 000 Kč si můžete odečíst
> celkem **300 000 Kč**.
>
> ### Jak se vejdete do limitů
>
> | Hypotéka | Zaplacené úroky | Uznaný odpočet | Nad limit |
> |---|---:|---:|---:|
> | Dům (2019) | 210 000 Kč | 210 000 Kč | 0 Kč |
> | Byt (2023) | 170 000 Kč | 90 000 Kč | 80 000 Kč |
> | **Celkem** | **380 000 Kč** | **300 000 Kč** | **80 000 Kč** |
>
> Při souběhu starého a nového režimu počítám podle metodiky Finanční správy se společným limitem 300 000 Kč za
> domácnost. Pro novější byt navíc platí dílčí limit 150 000 Kč.
>
> Po započtení domu zbývá na byt 90 000 Kč. Tuto částku si rozdělíte napůl, tedy každý **45 000 Kč**.
>
> ### Výpočet daně
>
> | Položka | Ota | Iva |
> |---|---:|---:|
> | Hrubá roční mzda | 900 000 Kč | 216 000 Kč |
> | Odpočet úroků | 255 000 Kč | 45 000 Kč |
> | Základ po odpočtu | 645 000 Kč | 171 000 Kč |
> | Daň před slevou | 96 750 Kč | 25 650 Kč |
> | Využitá sleva na poplatníka | 30 840 Kč | 25 650 Kč |
> | **Výsledná daň** | **65 910 Kč** | **0 Kč** |
>
> Ivě základní sleva pokryje celou daň.
>
> Výsledných **65 910 Kč** je celoroční daňová povinnost. Případný doplatek či přeplatek závisí na zálohách sražených
> zaměstnavateli.
>
> Plán jsem uložil do [plan.md](prvni/plan.md) a ověřil místním výpočtem. Všechny potřebné údaje jsou přímo v něm.
>
> Výpočet můžete zopakovat příkazem `./cz-tax run plan.md --subjekt rodina --ucel dan --strict --detail`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Nech stejnou prioritu domu, ale zkus u druhého úvěru uplatnit všechny úroky jen u Oty. Kolik z odpočtu skutečně
> využijeme a kolik ušetříme dohromady proti původnímu rozdělení?

**Agent** · průběžná zpráva

> Použiju místní návod `skills/cz-taxes/SKILL.md` a příkaz `./cz-tax`. Nejdřív ověřím původní rozdělení úroků a prioritu
> domu, pak porovnám obě varianty.

**Agent** · průběžná zpráva

> Přepočet potvrdil, že po započtení domu zbývá na byt 90 000 Kč. Ota využije celou částku. Do plánu doplním i změnu
> daně u každého z vás, aby bylo vidět, jak vychází společná úspora 5 190 Kč.

**Agent** · odpověď

> **Za rok 2026 ušetříte dohromady 5 190 Kč**, pokud všechny uznatelné úroky uplatní Ota.
>
> ### Kolik úroků využijete
>
> | Úvěr | Zaplacené úroky | Odpočet Oty |
> |---|---:|---:|
> | Dům – první v pořadí | 210 000 Kč | 210 000 Kč |
> | Byt – druhý v pořadí | 170 000 Kč | 90 000 Kč |
> | **Celkem** | **380 000 Kč** | **300 000 Kč** |
>
> Zbývajících 80 000 Kč přesahuje limity domácnosti.
>
> ### Porovnání roční daně po slevách
>
> | Osoba | Původně | Nově | Změna |
> |---|---:|---:|---:|
> | Ota | 65 910 Kč | 59 160 Kč | −6 750 Kč |
> | Iva | 0 Kč | 1 560 Kč | +1 560 Kč |
> | **Dohromady** | **65 910 Kč** | **60 720 Kč** | **−5 190 Kč** |
>
> Výhoda vzniká tím, že Iva už při původním rozdělení nevyužila celou základní slevu na poplatníka. U Oty se přesunutých
> 45 000 Kč odpočtu projeví v dani naplno.
>
> **Výhodnější je tedy uplatnit oba úvěry u Oty.**
>
> Obě varianty jsem uložil do [plan.md](druha/plan.md) a ověřil jejich srovnatelnost. Výpočet můžete zopakovat příkazem
> `./cz-tax diff plan.md --subjekt rodina --ucel dan --strict --detail`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na dobu obstarání bydlení, pořadí úvěrů a rozdělení odpočtu. U obou možností
zůstalo na byt po úrocích z domu 90 000 Kč. Po přesunu odpočtu na Otu klesla daň domácnosti
z 65 910 Kč na 60 720 Kč. Agent vysvětlil změnu u obou manželů a původní variantu zachoval.
