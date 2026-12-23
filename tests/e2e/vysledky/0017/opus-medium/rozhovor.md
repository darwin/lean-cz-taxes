# 0017 · Sleva po úhradě služby · opus-medium

[Zadání](../../../zadani/0017.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

23. 12. 2026 · revize `629f99c` · Claude Code 2.1.357 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Jsem živnostník a plátce DPH. Spočítej mi z prodeje v CSV daň za březen 2026 a ukaž, co se skutečně zaplatilo.

**Agent** · průběžná zpráva

> V adresáři zatím žádné CSV nevidím. Ověřím to ještě přímo a zjistím, které údaje bude výpočet potřebovat.

**Agent** · doplňující otázky

> Březnovou daň zatím spočítat nemůžu: **v pracovním adresáři žádné CSV není**, našel jsem jen nástroj, návod a
> dokumentaci. Částky si domýšlet nebudu.
>
> Pošli mi prosím:
>
> 1. **CSV s prodejem.** Zkopíruj ho do tohoto adresáře, třeba jako `prodeje.csv`, nebo sem vlož jeho obsah. Jména
>    zákazníků ani čísla účtů nepotřebuju. U každého prodeje stačí:
>    - označení dokladu
>    - datum plnění
>    - cena a zda je s DPH, nebo bez ní
>    - sazba DPH
>    - u zahraničního zákazníka také země, zda podniká a jeho případné DIČ
>
> 2. **Od kdy jsi plátce DPH a jestli podáváš přiznání měsíčně, nebo čtvrtletně.** Při čtvrtletním podání patří březen
>    do přiznání za celé 1. čtvrtletí. Samotný březen pak ukážu jen jako dílčí výpočet.
>
> 3. **Co se skutečně zaplatilo.** Myslíš platby DPH finančnímu úřadu, nebo úhrady od zákazníků? Pokud to v CSV není,
>    napiš data a částky plateb. Když se nic neplatilo, napiš to výslovně.
>
> 4. **Nákupy s odpočtem DPH za stejné období.** Uveď je, nebo potvrď, že žádné nebyly. Bez nich spočítám jen daň z
>    prodeje, ne částku k úhradě.
>
> Pokud máš po ruce jen CSV, pošli ho hned. Zkontroluju ho a zeptám se už jen na to, co z něj nepoznám. Ve výsledku pak
> oddělím **daň z prodeje**, **částku k úhradě po odpočtu** a **skutečné platby**. Plán do `plan.md` uložím, až budu mít
> podklady, zatím jsem žádný soubor nevytvořil.

**Uživatel** · upřesnění

> Řeším jen evidenci DPH. Jsem měsíční plátce od 1. 1. 2025, jediná tuzemská služba a celá platba jsou v
> přiložených prodeje.csv a platby.csv. Nemám nákupy ani jiné doklady. Odvod úřadu zatím neeviduji. Použij přímo
> oba soubory.

**Přílohy uživatele** · [prodeje.csv](../../../zadani/0017/prodeje.csv) · [platby.csv](../../../zadani/0017/platby.csv)

**Agent** · odpověď

> **DPH za březen 2026 je 4 200 Kč.** Zákazník ti zaplatil celých 24 200 Kč, ale odvod finančnímu úřadu v evidenci není.
>
> | Březen 2026 | Částka |
> | --- | ---: |
> | Základ daně (správa webu, 10. 3. 2026) | 20 000 Kč |
> | DPH 21 % z prodeje | 4 200 Kč |
> | Odpočet z nákupů | 0 Kč |
> | **Daň k úhradě finančnímu úřadu** | **4 200 Kč** |
>
> | Skutečné platby | Částka |
> | --- | ---: |
> | Od zákazníka, 12. 3. 2026 | 24 200 Kč |
> | Finančnímu úřadu | žádná evidovaná |
>
> Cena 24 200 Kč je v CSV vedená včetně DPH, takže daň je její součástí. Do března patří podle dne plnění 10. 3. 2026. Z
> přijatých peněz ti po odvodu DPH zbude 20 000 Kč.
>
> **Pozor na termín:** lhůta pro přiznání i platbu byla 27. 4. 2026, protože 25. 4. připadlo na sobotu. Pokud jsi daň
> ještě nezaplatil/a, je po splatnosti a může k ní přibýt úrok z prodlení. Ten jsem nepočítal. Ověř také, že jsi za
> březen podal/a přiznání a kontrolní hlášení. Kontrolní hlášení tento výpočet nezahrnuje.
>
> Výpočet vychází z toho, že jiné doklady ani nákupy nemáš.
>
> Uložil jsem `plan.md`, který načítá přímo `prodeje.csv` a `platby.csv` vedle něj. Oba soubory zůstaly beze změny.
> Výpočet zopakuješ příkazem `./berne dph plan.md`.
>
> **Zbývá zjistit:** odešlo těch 4 200 Kč finančnímu úřadu? Pokud ano, napiš datum a částku podle výpisu z účtu a já je
> do plánu doplním.

**Uložené soubory** · [plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

**Uživatel** · návrat k plánu

> Přidej druhou variantu se slevou na tento prodej. Snížení základu o 2 000 Kč nastalo 30. 4. 2026, odběratel to
> tentýž den věděl, doklad jsme vystavili a snažili se předat 4. 5., doručen byl 5. 5., peníze vráceny 11. 5. Obě
> strany jsou měsíční plátci. Změní se březen? Kdy a o kolik se upraví daň u nás a kolik jsme zákazníkovi vrátili?

**Agent** · průběžná zpráva

> Zatím hledám v katalogu, jak se do evidence zapisuje oprava základu. Březnový výpočet už mám ověřený: daň 4 200 Kč.
> Potom přidám druhou variantu a přepočítám ji.

**Agent** · průběžná zpráva

> Pomlčka v ID opravy podle gramatiky neprojde, použiju jednoduchý název.

**Agent** · odpověď

> **Březen se nezmění, daň zůstává 4 200 Kč.** Vaše daň se sníží o **420 Kč v květnu 2026**. Zákazníkovi jste 11. 5.
> vrátili **2 420 Kč** (2 000 Kč základ a 420 Kč DPH).
>
> | | Skutečnost | Se slevou |
> |---|---:|---:|
> | Daň za březen | 4 200 Kč | 4 200 Kč |
> | Změna daně za duben | 0 Kč | 0 Kč |
> | Změna daně za květen | 0 Kč | −420 Kč |
> | Zbylo od zákazníka včetně DPH | 24 200 Kč | 21 780 Kč |
>
> **Proč květen:** U vás rozhoduje 4. květen, kdy jste doklad vystavili a snažili se ho předat. Den slevy 30. 4. ani den
> vrácení peněz měsíc opravy neurčují. Doklad jste vystavili včas, lhůta podle § 42 odst. 5 zákona o DPH končila 15. 5.
>
> **V květnovém přiznání** patří na řádek 1 základ −2 000 Kč a daň −420 Kč. Jestli jste v květnu neměli jiné doklady,
> vyjde nadměrný odpočet 420 Kč. Lhůta pro podání byla 25. 6. 2026.
>
> **U zákazníka** jde oprava už do **dubna**, protože o snížení věděl 30. 4. Pokud si z nákupu uplatnil celý odpočet,
> sníží ho o 420 Kč.
>
> Předpokládám, že 2 000 Kč je částka bez DPH, jak plyne z vašeho „snížení základu“, a že jste vrátili celou slevu
> včetně DPH.
>
> Do `plan.md` jsem přidal variantu „Se slevou“ s výsledkem a otázkami pro příště. Původní varianta ani obě CSV se
> nezměnily a nová příloha není potřeba. Výpočet zopakujete příkazem `./berne dph plan.md`.
>
> Pro příště zbývá doplnit:
>
> 1. Je oprava −420 Kč v podaném květnovém přiznání a vyplatil vám ji finanční úřad?
>
> 2. Kdy a v jaké výši jste zaplatili březnovou daň 4 200 Kč? V evidenci zatím není.

**Uložené soubory** · [plan.md](druha/plan.md) · [platby.csv](druha/platby.csv) · [prodeje.csv](druha/prodeje.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na chybějící CSV, plátcovství, zdaňovací období, nákupy i na to, čí platby uživatel myslí.
Při obou návštěvách otevřel samostatný návod k DPH, na který odkazuje `SKILL.md`. Březnová daň
zůstala 4 200 Kč. Květnové snížení daně o 420 Kč a pokles inkasa z 24 200 na 21 780 Kč odpovídají výpočtu.
Druhá relace opravila název s pomlčkou, který zápis neumožňuje, a zachovala původní variantu i obě CSV.
U vrácených 2 420 Kč uvedla předpoklad, že zákazník dostal zpět celou slevu včetně DPH.
Hodnoty v plánu nemají uvedený zdroj u jednotlivých polí. U údajů o slevě ho popisuje jen text.
