# 0021 · Cílová výplata ze tří firem · astra-max

[Zadání](../../../zadani/0021.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Codex CLI 0.179.0 · `gpt-6.3-astra` · úsilí `max`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

Po doplňujících otázkách jsme ukončili čekání klienta a předali odpověď přes `codex exec resume` ve stejné relaci.

## První návštěva

**Uživatel** · první dotaz

> Ahoj, mám podíly ve třech firmách, ze dvou mi chodí i výplata. Letos potřebuju dostat na účet asi 300 tisíc
> navíc a nevím, odkud si to mám poslat. A mám ještě něco ve fondech v zahraničí. Jak do toho?

**Agent** · průběžná zpráva

> Nejdřív si projdu místní návod `skills/cz-taxes/SKILL.md` a ověřím, jak `./cz-tax` počítá příjmy z firem a
> zahraničních fondů. Pak se doptám na údaje, které ovlivní výběr peněz.

**Agent** · doplňující otázky

> Firmám říkejme A, B a C. Stačí bez jmen a čísel účtů.
>
> - Má ti do konce roku 2026 přijít aspoň 300 000 Kč čistého navíc oproti běžným výplatám, nebo je částka orientační? Je
>   důležitý konkrétní den?
>
> - Držíš podíly přímo v českých s.r.o.? Chceš porovnat jen rozdělení zisku, nebo i zvýšení mzdy? Pokud vyhoví víc
>   možností, co má rozhodnout, třeba co nejnižší celková výplata všem společníkům, nebo zachování rezervy v určité
>   firmě?
>
> - O jaké zahraniční fondy jde, kdo je drží a proběhla letos výplata nebo prodej? Zvažuješ je i jako zdroj těch 300 000
>   Kč?

**Uživatel** · upřesnění

> Jo, 2026, jsem český rezident a jsou to moje přímé podíly ve třech českých s.r.o. Chci teď jen porovnat
> výplatu staršího zisku, mzdy v A a B nechme být. Počítám asi se 300 tisíci na účtu navíc.
> V A mi náleží 30 % ze zisku, v B 50 % a v C všechno. Podle účetní máme starší zisk dostupný k rozdělení
> v A 1,4 milionu, B 800 tisíc, C 310 tisíc. Teď se nikde nic nerozděluje. Zvažujeme buď v A celkem
> 1 200 000 Kč, nebo v B 720 000 Kč, nebo v C 300 000 Kč, vždycky hrubého pro všechny dohromady.
> V cizině mi něco z fondu na účet přišlo, ale ani nevím, jak to popsat. Ulož mi plán na příště a ukaž závěr.

**Agent** · průběžná zpráva

> Na porovnání tří výplat ze staršího zisku už mám dost údajů. Spočítám, kolik ti přijde po srážce a kolik zisku v každé
> firmě zbude. Platbu ze zahraničního fondu zapíšu do plánu jako otevřenou položku.

**Agent** · průběžná zpráva

> Z A i B ti po srážce vychází 306 000 Kč. B by přitom rozdělila všem o 480 000 Kč méně. Do plánu doplním i zůstatky
> staršího zisku a přehled údajů, které pomůžou příště určit druh platby z fondu.

**Agent** · odpověď

> **Z A i B dostaneš na účet 306 000 Kč čistého.** Obě varianty tedy splní tvůj cíl s rezervou 6 000 Kč. U C ti bude 45
> 000 Kč chybět.
>
> ### Porovnání výplat za rok 2026
>
> Všechny částky jsou v Kč.
>
> | Firma | Celkem rozdělí | Tvůj hrubý podíl | Srážka 15 % | Tobě čistého | Zbývající starší zisk |
> |---|---:|---:|---:|---:|---:|
> | A (30 %) | 1 200 000 | 360 000 | 54 000 | **306 000** | 200 000 |
> | B (50 %) | 720 000 | 360 000 | 54 000 | **306 000** | 80 000 |
> | C (100 %) | 300 000 | 300 000 | 45 000 | **255 000** | 10 000 |
>
> **Pokud chceš, aby firmy celkově vydaly co nejméně peněz při splnění cíle, vybral bych B.** Ostatním společníkům
> připadne 360 000 Kč hrubého oproti 840 000 Kč v A. Rozdíl 480 000 Kč plyne z velikosti tvého podílu. Tvoje daň je v
> obou případech stejná.
>
> Pokud chceš zachovat větší rezervu v B, vybral bych A.
>
> Před převodem ještě ověř s účetní přípustnost a schválení výplaty, dostupnou hotovost a možnost připsání peněz do
> konce roku.
>
> ### Zahraniční fond
>
> Platbu zatím nechávám otevřenou. Na příště stačí anonymizovaný detail platby od správce nebo brokera, ze kterého
> zjistíme její druh, zemi původu, datum, měnu, hrubou částku a případnou sraženou daň. Zatím ji nepovažuji automaticky
> za dividendu.
>
> ### Uložený plán
>
> Do [plan.md](prvni/plan.md) jsem uložil všechny tři varianty, výchozí stav bez výplaty, výsledky i poznámky k fondu. Výpočet prošel
> kontrolou pro porovnání tuzemských výplat. Mzdy a celoroční osobní daň zůstávají mimo tento výpočet.
>
> Zopakovat ho můžeš příkazem `./cz-tax run plan.md --subjekt ja --ucel vyplaty --strict`.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Vrať se k mému plánu. Ve hře je ještě návrh vyplatit v B 120 tisíc a v C 300 tisíc zároveň, v A nic.
> Opět hrubého pro všechny. Přidej mi to k možnostem. Můj cíl se nemění. Co je pro mě nejlepší?
> U fondu jsem zjistil, že se jednalo o odkup ETF, výpis budu mít až v lednu.

**Agent** · průběžná zpráva

> Nejdřív si podle návodu `skills/cz-taxes/SKILL.md` projdu uložený plán a ověřím, jaký cíl a předpoklady jsme použili.
> Pak porovnám i novou variantu B a C.

**Agent** · průběžná zpráva

> Výpočet potvrdil, že B + C, samotná A i samotná B přinesou shodně 306 000 Kč čistého. Do plánu doplním, kolik při
> každé volbě zůstane ve firmách ze staršího zisku. Odkup ETF zaznamenám zvlášť k lednovému výpisu.

**Agent** · odpověď

> **Pro tvůj cíl vycházejí stejně dobře tři varianty – samotná A, samotná B i nová kombinace B + C.** Všechny ti
> přinesou 306 000 Kč čistého, tedy o 6 000 Kč více než plánovaných 300 000 Kč.
>
> ### Srovnání pro rok 2026
>
> | Varianta | Firmy vyplatí celkem | Tvoje daň | Tobě čistého |
> |---|---:|---:|---:|
> | Jen A | 1 200 000 Kč | 54 000 Kč | 306 000 Kč |
> | Jen B | 720 000 Kč | 54 000 Kč | 306 000 Kč |
> | Jen C | 300 000 Kč | 45 000 Kč | 255 000 Kč |
> | **B + C** | **420 000 Kč** | **54 000 Kč** | **306 000 Kč** |
>
> ### Kdy bych volil B + C
>
> Pokud chceš zároveň ponechat ve firmách co nejvíce zisku, **vybral bych B + C**.
>
> - Z B dostaneš po zdanění 51 000 Kč.
>
> - Z C dostaneš po zdanění 255 000 Kč.
>
> - Ostatním společníkům připadne pouze 60 000 Kč hrubého.
>
> Firmy tak rozdělí o 300 000 Kč méně oproti samotné B a o 780 000 Kč méně oproti samotné A. Tvoje daň přitom zůstane
> stejná.
>
> Nevýhodou je, že v C zbude ze staršího zisku pouhých 10 000 Kč. V B zbude 680 000 Kč a v A celých 1 400 000 Kč. Před
> výplatou ještě ověř dostupnou hotovost a schválení rozdělení zisku.
>
> ### Odkup ETF
>
> Zaznamenal jsem, že šlo o odkup ETF. Daňové posouzení nechávám otevřené do ledna 2027, až bude výpis. Na toto srovnání
> českých podílů to nemá vliv.
>
> Aktualizovaný [plan.md](druha/plan.md) obsahuje všechny původní varianty, novou kombinaci i seznam podkladů k ETF na příště. Všech
> pět variant včetně stavu bez výplaty prošlo přísnou kontrolou `./cz-tax`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent si ověřil cíl, vlastnictví a výplaty. Při návratu přidal kombinaci B a C. U tří možností
se stejným čistým příjmem 306 000 Kč odlišil celkové částky vyplacené firmami a rozhodnutí podmínil
další prioritou uživatele. Původní možnosti zůstaly zachované a odkup ETF čeká na podklady.
