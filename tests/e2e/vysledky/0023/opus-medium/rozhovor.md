# 0023 · Společník s výpisem brokera · opus-medium

[Zadání](../../../zadani/0023.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `bc79107` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám tři česká eseróčka. Přemýšlím, jestli si letos přidat na mzdě, vyplatit si zisk, nebo peníze nechat ve
> firmách. K tomu mám u brokera zahraniční fondy, prodej akcií a nějaké opce. Zajímá mě, kolik mi nakonec
> opravdu zbude a co zůstane ve firmách. Čím začneme?

**Agent** · průběžná zpráva

> Nejdřív si projdu místní návod, ať se ptám jen na to, co výpočet opravdu potřebuje.

**Agent** · doplňující otázky

> Začneme tím, co má být výsledkem a co se letos už stalo. Je 22. prosince, takže potřebuji odlišit hotové věci od toho,
> co ještě zvažujete. Firmám říkejme A, B a C. Jména, rodná čísla ani čísla účtů nepotřebuji.
>
> 1. **Cíl:** Potřebujete dostat na svůj účet konkrétní čistou částku (jakou a do kdy), nebo chcete porovnat, co vám
>    zbude při stejném nákladu firem? A chcete si v některé firmě nechat rezervu?
>
> 2. **Firmy:** Vlastníte podíly v A, B i C přímo jako fyzická osoba? Jaký máte v každé podíl na zisku a jsou v nich
>    další společníci?
>
> 3. **Mzda:** Ve které firmě letos mzdu berete a kde ji chcete zvýšit? Jde o běžný pracovní poměr, nebo o odměnu
>    jednatele? Ty je potřeba posuzovat odděleně.
>
> 4. **Broker:** Je účet váš osobní, nebo firemní? Co se na něm letos stalo?
>    - **Fondy:** jen je držíte, vyplatily vám něco, nebo jste je prodali?
>    - **Akcie:** kdy jste ty prodané koupili, stačí zhruba?
>    - **Opce:** koupené, nebo vypsané? Jsou uzavřené, propadlé, uplatněné, nebo stále otevřené? Skončila některá
>      dodáním akcií?
>    - **Podklady:** máte výpis v CSV nebo roční přehled?
>
> Stačí odpovědět stručně, klidně i „nevím“. Přesné částky zatím nehledejte. Podle odpovědí vám pošlu krátkou tabulku,
> co doplnit za firmy, mzdy a brokera.
>
> **Jak budu postupovat:** U každé možnosti ukážu zvlášť, kolik zbude vám po dani a pojistném, kolik zůstane v každé
> firmě a kolik případně dostanou ostatní společníci. Vyšší částka na vašem účtu totiž může znamenat jen to, že firmy
> vyplatily víc peněz.
>
> U opcí může být sporné, jak je daňově zařadit. Pokud na tom bude výsledek záviset, ukážu vám možnosti vedle sebe a
> zjistíme, jestli to vůbec mění volbu mezi mzdou a ziskem.

**Uživatel** · upřesnění

> Rok 2026, jsem český rezident s přímými podíly. V A a C mám celý zisk, v B polovinu.
> V A mám celý rok běžný pracovní poměr za 50 tisíc hrubého měsíčně a podepsané prohlášení.
> Odměny jednatele nemám. Uplatňuju jen základní slevu. Před daní a před náklady na moji mzdu
> vyšel firmám za rok zisk v A 2 miliony, v B 600 tisíc a v C 300 tisíc Kč. Žádné další úpravy.
> Nerozdělený starší zisk máme v A 800 tisíc, v B 600 tisíc, v C 400 tisíc Kč.
>
> Porovnej tři možnosti. Buď nechám všechno při starém bez výplaty zisku, nebo si v A zvýším mzdu
> na 70 tisíc měsíčně od ledna, nebo při původní mzdě rozdělí B celý starší zisk všem společníkům.
> Jiné výplaty zisku neplánuju. U firem mě zajímá letošní zisk po dani a zbytek staršího zisku.
>
> Přikládám soukromé soubory vypis.csv a poplatky.csv. Výplaty z fondu jsou potvrzené zahraniční dividendy
> bez výdajů s prostým zápočtem podle uvedené smluvní sazby. Dej je do obecného základu.
> Tohle jsou všechny prodeje akcií. Žádná souvislost s opcemi. Potvrzuju jednotné kurzy podle roku platby.
> Částky po přepočtu souhlasí se skutečnými pohyby na účtu v den každé operace. Nic dalšího nebylo.
>
> Opce zatím nemám posouzené, nech je výslovně stranou. Zajímá mě můj osobní tok za rok po dani a pojistném
> včetně uvedených investic. Chci jeden plán na příště, ať můžu opravit konkrétní řádek bez přepisování součtů.

**Přílohy uživatele** · [vypis.csv](../../../zadani/0023/vypis.csv) · [poplatky.csv](../../../zadani/0023/poplatky.csv)

**Agent** · průběžná zpráva

> Podívám se na přiložené soubory a na zápis propojeného plánu.

**Agent** · průběžná zpráva

> Výpočet prošel. Ještě ověřím zbytek staršího zisku v dokladu a na zkušební kopii vyzkouším opravu jediného řádku
> výpisu.

**Agent** · odpověď

> **Nejvíc peněz na účtu, 1 002 888 Kč, vám dá výplata zisku z B. Opce v žádné z částek nejsou, takže daň ani osobní tok
> zatím nejsou konečné.**
>
> | Za rok 2026 | Při starém | Mzda v A 70 tisíc | Zisk z B |
> |---|---:|---:|---:|
> | **Váš tok po dani a pojistném** | **747 888 Kč** | **924 048 Kč** | **1 002 888 Kč** |
> | Proti dnešnímu stavu | – | +176 160 Kč | +255 000 Kč |
> | A: letošní zisk po dani | 945 830 Kč | 692 120 Kč | 945 830 Kč |
> | B: letošní zisk po dani | 474 000 Kč | 474 000 Kč | 474 000 Kč |
> | C: letošní zisk po dani | 237 000 Kč | 237 000 Kč | 237 000 Kč |
> | A: zbytek staršího zisku | 800 000 Kč | 800 000 Kč | 800 000 Kč |
> | B: zbytek staršího zisku | 600 000 Kč | 600 000 Kč | **0 Kč** |
> | C: zbytek staršího zisku | 400 000 Kč | 400 000 Kč | 400 000 Kč |
>
> Zisky B a C jsou za celou firmu. Z B vám patří polovina.
>
> **Proč to tak vychází**
>
> - **Vyšší mzda:** zisk A po dani klesne o 253 710 Kč a vám přibude 176 160 Kč, tedy asi 69 %.
>
> - **Zisk z B:** firma rozdělí 600 000 Kč. Z vašich 300 000 Kč se srazí 15% daň a zbude 255 000 Kč, tedy 85 %. Dalších
>   300 000 Kč hrubého dostanou ostatní společníci.
>
> - **Investice:** ve všech možnostech tvoří 284 000 Kč vašeho toku před českou daní. Z toho 150 000 Kč je jen návrat
>   ceny akcií koupených v roce 2025.
>
> Pokud nechcete posílat peníze i ostatním společníkům, stejných 255 000 Kč čistého dá 300 000 Kč hrubého ze staršího
> zisku A nebo C. Tuto možnost jsem do plánu nepřidal.
>
> **Co může výsledek změnit**
>
> - **Mzda od ledna:** je 22. prosince, takže jde o modelové srovnání. Se mzdovou účetní ověřte, co lze za letošek ještě
>   provést.
>
> - **Výplata z B:** model neověřuje, zda ji B smí schválit a má na ni hotovost.
>
> - **Kurzy:** jednotné kurzy za rok 2026 se vyhlašují až po skončení roku. Potom je porovnejte s výpisem.
>
> - **Termín daně:** tok počítá s celou daní za rok 2026, i když její část můžete doplácet až v roce 2027.
>
> - **Broker:** zůstatky na účtu nejsou ověřené proti rekapitulaci.
>
> **Plán na příště** je v `plan.md`. Dividendy a prodej opravíte na jejich řádku ve `vypis.csv`, poplatek v
> `poplatky.csv`. Součty se dopočítají samy. Oba soubory jsem nechal beze změny a v plánu jsou i příkazy pro nový
> výpočet.
>
> Příště začneme opcemi. Připravte si z výpisu jejich otevření, uzavření, prémie a poplatky.

**Uložené soubory** · [plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [vypis.csv](prvni/vypis.csv)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [poplatky.csv](prvni/poplatky.csv) · [vypis.csv](prvni/vypis.csv)

**Uživatel** · návrat k plánu

> Vrať se k mému plánu. Původní porovnání chci zachovat. Broker opravil říjnovou srážku z dividendy na 100 EUR,
> o rozdíl jsem v říjnu skutečně dostal víc. Mám už i potvrzené roční úhrny soukromých opcí za 2026.
> Je to jeden samostatný druh v § 10 po posouzení osvobození. Zdanitelné příjmy 120 tisíc a přiřazené výdaje
> 80 tisíc Kč, právě tolik letos skutečně přišlo a odešlo. Žádné další změny.
>
> Přidej nové porovnání stejných možností a ještě jednu možnost, kdy při původní mzdě vyplatí jen C
> ze staršího zisku 300 tisíc Kč hrubého. Potřebuju mít aspoň 250 tisíc Kč čistého navíc proti opravenému stavu
> bez výplaty a při splnění cíle chci rozdělit co nejméně ze starších zisků všech firem. Co bys vybral?
> Proč se můj osobní tok bez výplaty změnil oproti první návštěvě?

**Agent** · průběžná zpráva

> Výpočet původního porovnání mám. Ověřím pole pro opce a možnosti snímku a průzkumu.

**Agent** · průběžná zpráva

> Python tu vyžaduje schválení, plán tedy upravím přímo editorem.

**Agent** · průběžná zpráva

> Čísla sedí a hranici cíle mám ověřenou. Teď smažu dva dočasné zkušební soubory a zkontroluji, že původní porovnání
> zůstalo beze změny.

**Agent** · odpověď

> **Vybral bych výplatu 300 000 Kč hrubého z C.** Přinese ti 255 000 Kč čistého navíc, tedy o 5 000 Kč víc, než
> potřebuješ. Z možností, které cíl splní, rozdělí ze starších zisků nejméně.
>
> | Možnost po opravě | Tvůj čistý tok za rok | Proti opravenému stavu | Rozděleno ze starších zisků | Cíl 250 000 Kč |
> | --- | ---: | ---: | ---: | --- |
> | Bez výplaty | 781 890 Kč | – | 0 Kč | – |
> | Mzda v A 70 000 Kč | 958 050 Kč | +176 160 Kč | 0 Kč | nesplní |
> | 600 000 Kč z B | 1 036 890 Kč | +255 000 Kč | 600 000 Kč | splní |
> | **300 000 Kč z C** | **1 036 890 Kč** | **+255 000 Kč** | **300 000 Kč** | **splní** |
>
> Z B dostaneš stejně, ale dalších 300 000 Kč hrubého připadne ostatním společníkům. Po výplatě z C v ní zbude 100 000
> Kč staršího zisku. Letošní zisk firem po dani se výplatou nezmění: A 945 830 Kč, B 474 000 Kč, C 237 000 Kč. Vyšší
> mzda by ho v A snížila na 692 120 Kč.
>
> Pokud nemusíš vyplatit rovných 300 000 Kč, stačí z C **294 117 Kč hrubého**, což je přesně 250 000 Kč čistého. Tuto
> částku jsem do plánu nepřidal.
>
> ### Proč se tok bez výplaty změnil
>
> Vzrostl ze 747 888 na 781 890 Kč, tedy o **34 002 Kč**:
>
> - **Opce: +34 000 Kč.** Přišlo 120 000 Kč, odešlo 80 000 Kč a daň ze zisku 40 000 Kč je 6 000 Kč. Při první návštěvě
>   opce ve výpočtu chyběly.
>
> - **Opravená srážka: jen +2 Kč.** Od brokera máš o 200 EUR, tedy 5 000 Kč víc. O tolik nižší je ale zahraniční daň k
>   započtení, takže česká daň vzroste o 4 998 Kč. Zbylé 2 Kč jsou ze zaokrouhlení při zápočtu.
>
> ### Co ještě ověřit
>
> - Zda C smí zisk rozdělit a má na výplatu hotovost. To model neposuzuje.
>
> - Zůstatky u brokera zatím nejsou porovnané s rekapitulací.
>
> - Kurzy bude potřeba po skončení roku porovnat s vyhlášenými jednotnými kurzy.
>
> - Tok je roční výsledek po dani, ne zůstatek na účtu v prosinci.
>
> ### Co je uložené
>
> Do `plan.md` jsem přidal opravený stav, tři možnosti a tvoje kritérium výběru. Původní varianty, `vypis.csv` i
> `poplatky.csv` jsou beze změny. Původní porovnání je navíc v novém souboru `puvodni-porovnani.json` a jeho přepočet se
> shoduje.
>
> Výběr zopakuješ takto:
>
> ```bash
> ./berne spocitej plan.md --pruzkum "Aspoň 250 tisíc navíc" --subjekt ja --ucel tok --striktni
> ```

**Uložené soubory** · [plan.md](druha/plan.md) · [poplatky.csv](druha/poplatky.csv) · [puvodni-porovnani.json](druha/puvodni-porovnani.json) · [vypis.csv](druha/vypis.csv)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent oddělil osobní tok od výsledků firem a opce při první návštěvě ponechal stranou. Nová relace
zachovala tři původní možnosti i obě CSV. Přepočet snímku souhlasí. Z možností splňujících cíl vybrala
C, která při stejném čistém přírůstku 255 000 Kč rozdělí o 300 000 Kč méně než B.

V samostatné kopii jsme ověřili rozklad změny toku. Samotná oprava říjnové srážky zvýšila tok
ze 747 888 Kč na 747 890 Kč, opce přidaly dalších 34 000 Kč. Sedí i uvedená hranice mimo původní
nabídku. Při výplatě 294 117 Kč z C je přírůstek přesně 250 000 Kč, při výplatě o korunu nižší již cíl nesplní.

Při první návštěvě se agent pokusil vypsat i adresář hotových příkladů mimo pracovní složku.
Klient celý příkaz odmítl. Agent se k příkladům nedostal a pro nový výpočet použil předané podklady.
