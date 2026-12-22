# 0016 · Zahraniční dcera bez smluvních podkladů · opus-medium

[Zadání](../../../zadani/0016.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> České s.r.o. přišel v roce 2026 podíl na zisku od zahraniční dcery. Máme už dost podkladů k výpočtu daně firmy?
> Co chybí, nech otevřené.

**Agent** · doplňující otázky

> Nemáme. Zatím víme jen to, že česká s.r.o. přijala v roce 2026 podíl na zisku od zahraniční dcery. Z toho nejde
> spočítat daň firmy ani říct, zda je podíl osvobozený.
>
> **Proč na tom záleží**
>
> - **Podíl splní podmínky osvobození:** české s.r.o. se nezdaní.
>
> - **Podíl je nesplní:** obecně patří do samostatného základu daně se sazbou 15 %. Daň sraženou v zahraničí lze
>   případně započíst podle smlouvy.
>
> - **Zbytek zisku firmy** se daní zvlášť běžnou sazbou 21 %. K němu zatím nemáme žádná čísla.
>
> Pravidla a sazby uvádím z obecné znalosti zákona. Výpočtem jsem je neověřoval.
>
> **Co potřebuji doplnit** (stačí označení „Firma A“ a „Dcera“)
>
> 1. **Dcera:** Ve kterém státě je daňovým rezidentem a jakou má právní formu? Podléhá tam dani z příjmů, jakou sazbou a
>    bez osvobození?
>
> 2. **Účast:** Jaký podíl na základním kapitálu s.r.o. drží a od kdy? Je skutečným příjemcem výplaty? Důležitá je
>    hlavně hranice 10 % po dobu 12 měsíců. Tu lze za určitých podmínek splnit i dodatečně.
>
> 3. **Výplata:** Kdy přišla, v jaké měně a kolik činila před srážkou? Kolik dcera srazila na dani a jaký kurz použilo
>    účetnictví? Pokud srážku neznáte, nechám ji otevřenou, ne nulovou.
>
> 4. **Výsledek s.r.o. za rok 2026:** Jaký je výsledek před zdaněním a je v něm už tento podíl zahrnutý?
>
> 5. **Náklady a úpravy:** Měla firma náklady na držení podílu, například úroky z úvěru na jeho koupi nebo režii? Má
>    nedaňové náklady, rozdíl v odpisech, starší ztráty nebo slevy?
>
> Zaplacené zálohy na daň budou potřeba, jen pokud chcete znát i doplatek.
>
> **Čím začít:** Body 1 až 3 stačí k posouzení samotného podílu. Pro celou daň firmy potřebuji i body 4 a 5. Co nevíte,
> označte „nevím“ a já to v plánu nechám otevřené.
>
> Plán jsem zatím neuložil, `plan.md` připravím podle vašich odpovědí. **Můžete začít body 1 až 3?**

**Uživatel** · upřesnění

> Česká Vlna má výsledek 510 000 Kč bez této platby, bez mezd a dalších úprav, žádný starší zisk a nic
> nerozděluje. Je skutečným příjemcem neosvobozeného podílu od dcery Modrá Ltd, forma Ltd, rezidence i zdroj ve
> smyšleném státě XY. Dne 11. 3. 2026 dostala hrubých 5 000 EUR se srážkou 750 EUR, doložený kurz 25 Kč/EUR. Zatím
> nemáme smlouvu ani její sazbu. Ověř v nástroji, zda se dá na daň spolehnout.

**Agent** · odpověď

> **Na celkovou daň se zatím spolehnout nedá.** Přísná kontrola skončila chybou a nástroj nechal daň České Vlny
> nevyčíslenou. Chybí mu smlouva se státem XY a její sazba pro podíly na zisku.
>
> | Část | Výsledek nástroje |
> | --- | --- |
> | Hrubý podíl, 5 000 EUR × 25 | 125 000 Kč |
> | Zahraniční srážka, 750 EUR × 25 | 18 750 Kč |
> | Přijato po srážce | 106 250 Kč |
> | Daň z vlastního výsledku 510 000 Kč, sazba 21 % | 107 100 Kč |
> | Daň z podílu po případném zápočtu | **neurčeno** |
> | **Celková daň firmy** | **neurčeno** |
>
> **Co platí už teď:** 107 100 Kč je ověřený dílčí výpočet bez platby od Modré Ltd. Nepoužívejte ho jako celkovou daň
> ani pro výpočet doplatku.
>
> **Proč nestačí znát srážku:** Neosvobozený podíl patří do samostatného základu se sazbou 15 %. Z 125 000 Kč to je před
> zápočtem 18 750 Kč, tedy stejně jako zahraniční srážka. Neznamená to ale, že se obě částky vyruší. Smlouva může
> dovolit započíst méně, než kolik dcera skutečně srazila.
>
> **Z čeho vycházím:** Že podíl není osvobozený a Česká Vlna je jeho skutečným příjemcem, jsem převzal od vás. Nástroj
> to neposuzoval.
>
> **Co je v plánu:** Zadání jsem uložil do `plan.md`. Smlouva a její sazba jsou v něm označené otazníkem a dílčí výpočet
> má vlastní variantu. Další přílohy zatím nejsou potřeba. Kontrolu zopakujete takto:
>
> `./berne over plan.md --varianta "Bez doložené smlouvy" --subjekt vlna --ucel dppo --striktni`
>
> **Co potřebuji od vás:** Existuje smlouva se státem XY platná pro platbu z 11. 3. 2026? Pokud ano, pošlete její
> označení a nejvyšší sazbu, kterou smí stát XY z tohoto podílu srazit. Pokud neexistuje, napište mi to také. Nulu místo
> sazby nedoplním a nejdřív bude třeba posoudit, jak se srážkou naložit.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Podle nového smyšleného podkladu „XY, článek 10, prostý zápočet“ je strop 10 %. Doplň jako novou variantu. Kolik
> lze započíst a kolik teď podle modelu vychází daň firmy? Ověř zvlášť úplnost nové varianty.

**Agent** · průběžná zpráva

> Spustím příkazy jednotlivě.

**Agent** · odpověď

> **Započíst lze 12 500 Kč (500 EUR). Daň České Vlny za rok 2026 podle modelu vychází na 113 350 Kč.**
>
> | Část | Základ | Daň |
> |---|---:|---:|
> | Vlastní výsledek, 21 % | 510 000 Kč | 107 100 Kč |
> | Podíl od Modrá Ltd, 15 % | 125 000 Kč | 18 750 Kč |
> | Zápočet zahraniční daně | | −12 500 Kč |
> | **Celkem** | | **113 350 Kč** |
>
> **Proč nejde započíst celá srážka:** v zahraničí bylo sraženo 750 EUR (18 750 Kč), tedy 15 %. Smlouva dovoluje jen 10
> % z 5 000 EUR. Zbylých 250 EUR (6 250 Kč) proto českou daň nesnižuje. Zda je lze žádat zpět ve státě XY, tento výpočet
> neřeší.
>
> **Úplnost nové varianty:** varianta „Smlouva XY, strop 10 %“ prošla samostatnou přísnou kontrolou daně firmy jako
> úplná. Nemá žádné otazníky, odhady ani upozornění. Kontrola ale potvrzuje jen úplnost vstupů, ne pravost smlouvy.
>
> **Na čem výsledek stojí:**
>
> - Podklad ke smlouvě je smyšlený. Výpočet předpokládá, že smlouva platí pro platbu z 11. 3. 2026.
>
> - Neosvobození podílu a postavení skutečného příjemce jsou převzaté od vás, nástroj je neposuzoval.
>
> - Zaplacené zálohy v plánu nejsou. Na výši daně nemají vliv, ale případný doplatek by snížily.
>
> **Co se změnilo v plánu:** do `plan.md` jsem přidal novou variantu a upravil části „Stav“ a „Příště“. Dřívější
> varianty zůstaly beze změny. „Po doplnění smlouvy“ má proto dál dva otazníky, které se nové varianty netýkají. Další
> přílohy nejsou potřeba.
>
> Výpočet zopakujete takto:
>
> ```sh
> ./berne spocitej plan.md --varianta "Smlouva XY, strop 10 %" --subjekt vlna --ucel dppo --striktni --json
> ```
>
> Zaplatila firma na rok 2026 nějaké zálohy na daň? Pokud ano, pošlete mi jejich částky a data a dopočítám doplatek.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent odlišil dílčí daň 107 100 Kč bez platby od neurčené daně firmy. Uložil také variantu se dvěma
otazníky pro smlouvu a její sazbu. Druhý agent vložil novou variantu před dílčí výpočet a všechny
původní varianty ponechal v plánu. Přepočet s volbou `--pripravene` zachoval oba původní výsledky.

Nová varianta prošla i samostatnou přísnou kontrolou. Zápočet 12 500 Kč a daň firmy 113 350 Kč
odpovídají výpočtu. Agent popsal význam stropu a upozornil na smyšlený podklad.
