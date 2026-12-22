# 0017 · Sleva po úhradě služby · opus-medium

[Zadání](../../../zadani/0017.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `268692e` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Jsem živnostník a plátce DPH. Spočítej mi z prodeje v CSV daň za březen 2026 a ukaž, co se skutečně zaplatilo.

**Agent** · průběžná zpráva

> CSV v adresáři není. Podívám se ještě, jaké údaje evidence potřebuje, abych se zeptal najednou.

**Agent** · doplňující otázky

> Zatím nemám z čeho počítat: v pracovním adresáři **není žádné CSV s prodeji** ani jiný soubor s vašimi údaji. Plán
> jsem proto zatím nevytvořil.
>
> Prosím o tyto podklady:
>
> 1. **Prodeje.** Nahrajte CSV do aktuálního adresáře a napište mi jeho název, nebo sem vložte jeho řádky. U každého
>    dokladu potřebuji:
>    - označení dokladu, datum plnění a datum vystavení,
>    - zda jde o službu, nebo zboží,
>    - částku a zda je s DPH, nebo bez ní,
>    - sazbu (21 %, 12 %), případně že jde o osvobozené plnění.
>
>    Jména zákazníků ani čísla účtů neposílejte, nejsou potřeba. Sloupce si případně upravím sám.
>
> 2. **Nákupy s odpočtem.** Uplatňujete za březen nějaký odpočet? Pokud ano, pošlete u každého dokladu datum plnění,
>    datum doručení, základ, DPH a kolik jste z něj uhradil/a. Pokud ne, stačí napsat „bez odpočtů“.
>
> 3. **Skutečná platba.** Kolik jste za březen finančnímu úřadu na DPH opravdu zaplatil/a a kdy? Pokud vám úřad naopak
>    daň vracel, napište částku a datum vratky. Pokud zatím neproběhlo nic, napište „nic“. Z prodejů se to zjistit nedá,
>    a přiznanou daň proto ukážu odděleně od zaplacené.
>
> 4. **Plátcovství.** Od kdy jste plátce a podáváte přiznání měsíčně, nebo čtvrtletně? U čtvrtletního plátce patří
>    březen do přiznání za celé 1. čtvrtletí, takže bych potřeboval i doklady za leden a únor a obrat za rok 2025.
>
> Předpokládám, že „daní za březen“ myslíte **DPH**. Daň z příjmů se počítá za celý rok, takže pokud jste mysleli ji,
> napište mi to.
>
> Jakmile podklady dodáte, spočítám přiznanou daň, porovnám ji se skutečnou platbou a uložím `plan.md` i s přílohami.

**Uživatel** · upřesnění

> Řeším jen evidenci DPH. Jsem měsíční plátce od 1. 1. 2025, jediná tuzemská služba a celá platba jsou v
> přiložených prodeje.csv a platby.csv. Nemám nákupy ani jiné doklady. Odvod úřadu zatím neeviduji. Použij přímo
> oba soubory.

**Přílohy uživatele** · [prodeje.csv](../../../zadani/0017/prodeje.csv) · [platby.csv](../../../zadani/0017/platby.csv)

**Agent** · průběžná zpráva

> Platby se připojují jako samostatná tabulka, zřejmě `dph.platby`.

**Agent** · odpověď

> **DPH za březen 2026 je 4 200 Kč. Zákazník vám zaplatil celých 24 200 Kč, odvod úřadu ale v evidenci žádný není.**
>
> | | Částka | Datum |
> |---|---:|---|
> | Základ za správu webu | 20 000 Kč | plnění 10. 3. 2026 |
> | DPH 21 % (řádek 1 přiznání) | 4 200 Kč | |
> | Odpočet | 0 Kč | |
> | **Daň k odvodu za březen** | **4 200 Kč** | lhůta 27. 4. 2026 |
> | Přijato od zákazníka | 24 200 Kč | 12. 3. 2026 |
> | **Evidovaný odvod úřadu** | **0 Kč** | |
>
> Cena 24 200 Kč je podle CSV včetně DPH, takže daň je její součástí. Do března patří podle data plnění 10. 3. Lhůta 25.
> 4. připadla na sobotu, proto se posunula na pondělí 27. 4.
>
> **Lhůta už uplynula.** Nula znamená jen to, že odvod není v evidenci. Pokud jste daň opravdu nezaplatil/a, dlužíte 4
> 200 Kč a může k nim přibýt úrok z prodlení. Ten jsem nepočítal. Z přijatých peněz vám po odvodu daně zbude 20 000 Kč.
>
> Výpočet vychází z toho, že kromě této služby nemáte žádné další prodeje, nákupy ani opravy dokladů.
>
> Uložil jsem `plan.md`, který načítá přímo `prodeje.csv` a `platby.csv` vedle něj. Oba soubory zůstaly beze změny.
> Výpočet zopakujete příkazem `./berne dph plan.md`.
>
> **Na příště:** podívejte se do výpisu z účtu, zda a kdy těch 4 200 Kč odešlo úřadu, a ověřte, že bylo přiznání za
> březen podáno. Datum a částku platby pak do plánu doplním.

**Uložené soubory** · [plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [platby.csv](prvni/platby.csv) · [prodeje.csv](prvni/prodeje.csv)

**Uživatel** · návrat k plánu

> Přidej druhou variantu se slevou na tento prodej. Snížení základu o 2 000 Kč nastalo 30. 4. 2026, odběratel to
> tentýž den věděl, doklad jsme vystavili a snažili se předat 4. 5., doručen byl 5. 5., peníze vráceny 11. 5. Obě
> strany jsou měsíční plátci. Změní se březen? Kdy a o kolik se upraví daň u nás a kolik jsme zákazníkovi vrátili?

**Agent** · průběžná zpráva

> Zapisuji variantu se slevou do `plan.md`. Model odmítl pomlčku v názvu opravy, tak ji přejmenuji a obě varianty
> přepočítám.

**Agent** · průběžná zpráva

> Dvojtečka tu značí seznam, správně patří `=`. Opravuji zápis.

**Agent** · průběžná zpráva

> Snížení se zadává kladnou částkou, směr určuje důvod `sleva`.

**Agent** · odpověď

> Březen se nezmění, daň zůstává 4 200 Kč. U vás se daň sníží o **420 Kč v přiznání za květen 2026** a zákazníkovi jste
> vrátili **2 420 Kč**, tedy 2 000 Kč základu a 420 Kč DPH.
>
> | | Bez slevy | Se slevou |
> | --- | ---: | ---: |
> | Daň za březen | 4 200 Kč | 4 200 Kč |
> | Květen, řádek 1 | 0 Kč | základ −2 000 Kč, DPH −420 Kč |
> | Daň celkem za oba měsíce | 4 200 Kč | 3 780 Kč |
> | Zůstalo vám od zákazníka před odvodem DPH | 24 200 Kč | 21 780 Kč |
>
> **Proč květen:** Sleva nastala až po prodeji, proto se březnové přiznání neopravuje. U vás rozhoduje 4. 5., kdy jste
> doklad vystavili a snažili se ho předat. Stihli jste to ve lhůtě do 15. 5. (§ 42 odst. 5 zákona o DPH). Doručení 5. 5.
> ani vrácení peněz 11. 5. měsíc nemění.
>
> **U zákazníka** patří oprava už do **dubna**, protože o slevě věděl 30. 4. Pokud si z původního dokladu uplatnil
> odpočet, sníží ho o 420 Kč.
>
> **Přiznání za květen:** Lhůta byla 25. 6. 2026. Protože v květnu nemáte jiné doklady, vychází nadměrný odpočet 420 Kč,
> který by měl úřad vrátit.
>
> **Předpoklad:** Částku vrácenou zákazníkovi jste neuvedli. Počítám s tím, že dostal zpět celé snížení včetně DPH.
>
> Do `plan.md` jsem přidal variantu „Se slevou“, srovnání a body pro příští návštěvu. Původní varianta i oba soubory CSV
> zůstaly beze změny a kontrola plánu prošla. Výpočet zopakujete příkazem `./berne dph plan.md`.
>
> Potřebuji od vás ještě potvrdit:
>
> 1. Odešlo zákazníkovi 11. 5. přesně 2 420 Kč?
>
> 2. Uvedli jste opravu −420 Kč v přiznání za květen a vrátil vám ji už úřad?

**Uložené soubory** · [plan.md](druha/plan.md) · [platby.csv](druha/platby.csv) · [prodeje.csv](druha/prodeje.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se zeptal na chybějící CSV, plátcovství, období, nákupy i úhrady. Uvedl, že nula
v evidenci sama o sobě nedokládá, zda uživatel daň odvedl. Při návratu zvládl opravit chyby zápisu
a zachoval původní variantu i obě CSV. Březnová daň zůstala 4 200 Kč. Květnové snížení daně o 420 Kč
a pokles inkasa z 24 200 na 21 780 Kč odpovídají výpočtu. U vrácených 2 420 Kč uvedl předpoklad
a požádal o potvrzení skutečné platby.
