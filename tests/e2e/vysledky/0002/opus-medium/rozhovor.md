# 0002 · Dary · opus-medium

[Zadání](../../../zadani/0002.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Vydělal jsem v zaměstnání 600 tisíc. Budu doplácet daň?

**Agent** · doplňující otázky

> Zatím to nejde říct jistě, chybí mi zálohy na daň, které ti už strhl zaměstnavatel.
>
> Pokud je 600 000 Kč hrubá mzda za rok 2026, vychází tvoje roční daň po základní slevě na **59 160 Kč**. Rozhodne
> porovnání se sraženými zálohami:
>
> - **Nižší zálohy než 59 160 Kč:** rozdíl při podání přiznání doplatíš.
>
> - **Vyšší zálohy než 59 160 Kč:** máš přeplatek a můžeš o něj požádat v ročním zúčtování nebo v přiznání.
>
> Pokud jsi měl celý rok jednoho zaměstnavatele, podepsané prohlášení poplatníka a zhruba stejnou mzdu, doplatek obvykle
> nevzniká. Častější je při souběhu zaměstnání nebo když slevu omylem uplatnili dva zaměstnavatelé zároveň.
>
> Potřebuju od tebe vědět:
>
> 1. **Je 600 000 Kč hrubá mzda za celý rok 2026**, včetně prosince? Nebo je to čistá mzda, případně jiný rok?
>
> 2. **Kolik ti celkem strhli na zálohách na daň?** Najdeš to v potvrzení o zdanitelných příjmech nebo jako součet z
>    výplatních pásek. Sociální a zdravotní pojištění do toho nepočítej. Pokud prosincovou výplatu ještě nemáš, napiš
>    součet do listopadu a já prosinec označím jako odhad.
>
> 3. **Měl jsi jednoho zaměstnavatele, nebo víc?** Pokud víc, bylo to souběžně, nebo po sobě, a u koho jsi měl podepsané
>    prohlášení?
>
> Stačí částky, jména firem ani osobní údaje nepotřebuju. Plán zatím neukládám, připravím ho, až tyto údaje doplníš.

**Uživatel** · upřesnění

> Hrubá mzda za celý rok 2026, jediný příjem. Podle potvrzení na zálohách sraženo 62 000 Kč. Žádné jiné platby
> ani vyplacené bonusy.

**Agent** · odpověď

> **Doplácet nebudeš. Za rok 2026 ti vychází přeplatek 2 840 Kč.**
>
> | Položka | Částka |
> |---|---:|
> | Daň 15 % z hrubé mzdy 600 000 Kč | 90 000 Kč |
> | Základní sleva na poplatníka | −30 840 Kč |
> | **Roční daň** | **59 160 Kč** |
> | Sražené zálohy | 62 000 Kč |
> | **Přeplatek** | **2 840 Kč** |
>
> **Jak peníze získat:** přeplatek se nevrátí sám, musíš o něj požádat.
>
> - **Přes zaměstnavatele:** pokud jsi měl jednoho zaměstnavatele, nebo víc zaměstnavatelů postupně, a u každého
>   podepsané prohlášení poplatníka, požádej o roční zúčtování nejpozději 15. února 2027. Vyřídí ho poslední z nich.
>
> - **Přes daňové přiznání:** použij ho, pokud roční zúčtování nejde udělat, třeba kvůli souběhu zaměstnání.
>
> **S čím výpočet počítá:** jsi český daňový rezident, uplatňuješ jen základní slevu a mzda byla tvůj jediný příjem.
> Další slevy nebo odpočty by mohly přeplatek zvýšit.
>
> Podle potvrzení ještě zkontroluj, že obě částky zahrnují i prosinec. Pokud ne, výsledek se změní.
>
> **Uložený plán:** v `plan.md` jsou obě částky, jejich původ a předpoklady. Kontrola prošla bez chyb a nic povinného v
> něm nechybí, jen jsem poznamenal, že neznám datum vystavení potvrzení. Další přílohy nejsou potřeba. Výpočet zopakuješ
> příkazem:
>
> ```sh
> ./berne spocitej plan.md --ucel doplatek
> ```

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej možnost, že potvrzení o uznatelných darech ukáže 20 000 Kč. Kolik by činil přeplatek oproti prvnímu
> výpočtu?

**Agent** · průběžná zpráva

> Do plánu jsem přidal variantu „S dary“, teď ještě ověřuji výsledný přeplatek.

**Agent** · odpověď

> S uznatelnými dary 20 000 Kč by přeplatek za rok 2026 činil **5 840 Kč**, tedy o **3 000 Kč víc** než v prvním
> výpočtu.
>
> | | Skutečnost | S dary | Rozdíl |
> |---|---:|---:|---:|
> | Odpočet darů | 0 Kč | 20 000 Kč | +20 000 Kč |
> | Roční daň po slevě | 59 160 Kč | 56 160 Kč | −3 000 Kč |
> | Sražené zálohy | 62 000 Kč | 62 000 Kč | 0 Kč |
> | **Přeplatek** | **2 840 Kč** | **5 840 Kč** | **+3 000 Kč** |
>
> **Důvod:** dary sníží základ, ze kterého se daň počítá, o 20 000 Kč. Při sazbě 15 % to je o 3 000 Kč nižší daň.
>
> **Předpoklady:** celých 20 000 Kč je částka darů uznatelných za rok 2026. Ostatní údaje zůstávají stejné: hrubá mzda
> 600 000 Kč, základní sleva na poplatníka a žádné další příjmy ani odpočty. Dary jsou v plánu označené jako odhad,
> protože potvrzení zatím není doložené.
>
> **Změna v plánu:** do `plan.md` jsem přidal variantu „S dary“ s krátkým vysvětlením. První výpočet „Skutečnost“ zůstal
> beze změny. Obě varianty znovu spočítáte příkazem:
>
>     ./berne spocitej plan.md --ucel doplatek
>
> Až budete mít potvrzení o darech, pošlete mi prosím uvedenou částku a datum vystavení. Odhad pak nahradím doloženým
> údajem. V plánu stále chybí i datum vystavení potvrzení od zaměstnavatele, na výsledek ale nemá vliv.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent podmínil první odhad tím, že jde o hrubou mzdu za rok. Ověřil si to a vyžádal si sražené zálohy.
Přeplatek 2 840 Kč zůstal v plánu. Nová varianta s dary ve výši 20 000 Kč ho zvyšuje na 5 840 Kč.
Druhý agent vysvětlil rozdíl 3 000 Kč a odlišil očekávanou částku darů od doloženého údaje.
