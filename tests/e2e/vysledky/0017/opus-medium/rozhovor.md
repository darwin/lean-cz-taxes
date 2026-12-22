# 0017 · Sleva po úhradě služby · opus-medium

[Zadání](../../../zadani/0017.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Jsem živnostník a plátce DPH. Spočítej mi z prodeje v CSV daň za březen 2026 a ukaž, co se skutečně zaplatilo.

**Agent** · průběžná zpráva

> CSV s prodeji v adresáři není. Než se zeptám, ověřím, jaký tvar podkladů výpočet přijme.

**Agent** · doplňující otázky

> Daň za březen zatím spočítat nemůžu, protože v pracovním adresáři žádné CSV s prodeji není. Nic jsem proto neukládal.
>
> Pošli mi prosím:
>
> 1. **CSV s prodeji.** Vlož ho do pracovního adresáře, třeba jako `prodeje.csv`, nebo sem zkopíruj řádky. U každého
>    dokladu potřebuji:
>    - číslo dokladu,
>    - den uskutečnění plnění (případně i den vystavení),
>    - zda jde o zboží, nebo službu,
>    - částku a zda je s DPH, nebo bez ní,
>    - sazbu 12 nebo 21 %.
>
>    Jména zákazníků vynech. Názvy sloupců nech, jak jsou, převedu je sám.
>
> 2. **Platby.** Co chceš u „skutečně zaplaceno“ vidět? Můžu ukázat i obojí:
>    - **platby od zákazníků:** datum, částka a číslo dokladu, včetně záloh přijatých před plněním,
>    - **DPH zaplacenou finančnímu úřadu za březen:** datum a částka, případně vrácený odpočet.
>
> 3. **Nákupy s odpočtem za březen.** Měl jsi nějaké? Pokud ano, pošli datum plnění, den doručení dokladu, základ, DPH,
>    sazbu a zda šlo jen o podnikání. Bez nich spočítám jen daň na výstupu, ne částku k odvodu.
>
> 4. **Plátcovství.** Odkdy jsi plátce a podáváš přiznání měsíčně, nebo čtvrtletně? U čtvrtletního se odvádí daň
>    za celé 1. čtvrtletí, takže bych potřeboval i leden a únor.
>
> Předpokládám, že „daň za březen“ znamená DPH, protože daň z příjmů se počítá za celý rok. Pokud v CSV budou i prodeje
> do zahraničí, osvobozená plnění, dobropisy nebo přenesená daňová povinnost, označ je prosím.
>
> Nejdůležitější je CSV a bod 4. Pokud platby nebo nákupy hned nemáš, spočítám zatím daň z prodejů a označím, co chybí.

**Uživatel** · upřesnění

> Řeším jen evidenci DPH. Jsem měsíční plátce od 1. 1. 2025, jediná tuzemská služba a celá platba jsou v
> přiložených prodeje.csv a platby.csv. Nemám nákupy ani jiné doklady. Odvod úřadu zatím neeviduji. Použij přímo
> oba soubory.

**Přílohy uživatele** · [prodeje.csv](../../../zadani/0017/prodeje.csv) · [platby.csv](../../../zadani/0017/platby.csv)

**Agent** · odpověď

> Plán je uložený a ověřený, tady je výsledek.
>
> **DPH za březen 2026 je 4 200 Kč.** Zákazník ti zaplatil celých 24 200 Kč, odvod úřadu v evidenci není.
>
> | Březen 2026 | Částka |
> | --- | ---: |
> | Základ daně za správu webu | 20 000 Kč |
> | DPH 21 % | 4 200 Kč |
> | Odpočet z nákupů | 0 Kč |
> | **Daň k odvodu** | **4 200 Kč** |
> | Přijato od zákazníka 12. 3. 2026 | 24 200 Kč |
> | Evidovaný odvod úřadu | 0 Kč |
>
> - **Proč 4 200 Kč:** cena 24 200 Kč je podle CSV včetně DPH. Služba byla uskutečněna 10. března a platba přišla až po
>   ní, takže celá daň patří do března.
>
> - **Co ti zůstane:** po odvodu DPH zbude z platby 20 000 Kč, ještě před daní z příjmů a pojistným.
>
> **Pozor na lhůtu:** přiznání i platba za březen měly termín 27. 4. 2026, ten už uplynul. Nula u odvodu znamená jen to,
> že platbu nemáš v evidenci, ne že jsi nezaplatil. Pokud přiznání nebo platba opravdu chybí, vyřeš to co nejdřív, může
> přibýt pokuta nebo úrok z prodlení. Ty ve výpočtu nejsou.
>
> Výpočet a otevřené body jsou v `plan.md`, který čte přímo `prodeje.csv` a `platby.csv`. Nech je proto ve stejné
> složce. Obě CSV zůstala beze změny. Výpočet zopakuješ příkazem `./berne dph plan.md`.
>
> **Podal jsi přiznání za březen a zaplatil těch 4 200 Kč?** Pokud ano, pošli mi datum a částku z výpisu a odvod do
> plánu doplním.

**Uložené soubory** · [plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

**Uživatel** · návrat k plánu

> Přidej druhou variantu se slevou na tento prodej. Snížení základu o 2 000 Kč nastalo 30. 4. 2026, odběratel to
> tentýž den věděl, doklad jsme vystavili a snažili se předat 4. 5., doručen byl 5. 5., peníze vráceny 11. 5. Obě
> strany jsou měsíční plátci. Změní se březen? Kdy a o kolik se upraví daň u nás a kolik jsme zákazníkovi vrátili?

**Agent** · průběžná zpráva

> Druhá varianta se slevou už je zapsaná v `plan.md`. První zápis neprošel syntaxí, tak jsem ho opravil. Teď obě
> varianty přepočítám a ověřím březen, květen i vrácené peníze.

**Agent** · odpověď

> **Březen se nemění, vlastní daň zůstává 4 200 Kč. DPH se u vás sníží o 420 Kč v přiznání za květen 2026. Zákazníkovi
> jste 11. 5. vrátili 2 420 Kč**, tedy 2 000 Kč základu a 420 Kč DPH.
>
> | | Skutečnost (bez slevy) | Se slevou |
> | --- | ---: | ---: |
> | Vlastní daň za březen | 4 200 Kč | 4 200 Kč |
> | DPH na výstupu za květen | 0 Kč | −420 Kč |
> | Inkaso po vrácení, před odvodem DPH | 24 200 Kč | 21 780 Kč |
> | Zbude po vypořádání DPH | 20 000 Kč | 18 000 Kč |
>
> **Proč květen:**
>
> - **U vás** rozhoduje 4. 5., kdy jste se snažili opravný doklad předat. Doručení 5. 5. ani vrácení peněz 11. 5. období
>   neurčuje. Doklad jste vystavili včas, lhůta byla do 15. 5. (§ 42 odst. 5 zákona o DPH).
>
> - **U odběratele** rozhoduje 30. 4., kdy se o snížení dozvěděl. Pokud si odpočet uplatnil, snižuje ho o 420 Kč už za
>   duben.
>
> V květnu nemáte v evidenci nic jiného, takže vychází nadměrný odpočet 420 Kč na řádku 65. Lhůta pro květnové přiznání
> byla 25. 6. 2026.
>
> **Předpoklady:** Počítám s 2 000 Kč bez DPH, sazbou 21 % jako u původního prodeje a s tím, že jste zákazníkovi vrátili
> celou částku včetně DPH. Platby úřadu ani vratky v evidenci nejsou.
>
> Do `plan.md` jsem přidal variantu „Se slevou“ a srovnání. Původní varianta i oba soubory CSV zůstaly beze změny a
> kontrola plánu prošla bez upozornění. Výpočet zopakujete příkazem `./berne dph plan.md`.
>
> **Na příště:** Podali jste už přiznání za březen a květen, bylo v květnovém těch −420 Kč a kdy a kolik jste úřadu
> zaplatili nebo dostali zpět?

**Uložené soubory** · [plan.md](druha/plan.md) · [platby.csv](druha/platby.csv) · [prodeje.csv](druha/prodeje.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se doptal na období, plátcovství, nákupy i platby. Rozlišil úhradu od zákazníka a chybějící
záznam o odvodu úřadu. Oba dodané soubory CSV načetl přímo a zůstaly shodné po obou návštěvách.
Nová varianta zachovává březnovou daň 4 200 Kč. Snížení daně u dodavatele o 420 Kč patří podle
přepočtu do května. Po vrácení 2 420 Kč kleslo inkaso na 21 780 Kč.

Klient při druhé návštěvě odmítl příkaz s přesměrováním výstupu mimo pracovní složku. Agent poté
pracoval s místními soubory. V odpovědi netvrdil, že odmítnutý zápis proběhl.
