# 19. 12. 2026 · Opakování osobních scénářů po vydání katalogu

[Zadání rozhovorů](../../README.md#zkouškové-rozhovory) · [Všechny běhy](../../README.md#záznamy-běhů)

**Obě návštěvy** · Codex CLI 0.179.0 · model `gpt-6.3-astra` · effort `max`

Po [revizi dokumentace](../../../../doc/revize-2026-12-19.md) jsme na rozhovorech **01–10** zopakovali
[původní zkoušku](../2026-12-12-osobni/README.md) s novými agenty. Ve všech deseti případech se shodly částky z první
i druhé návštěvy s [původní tabulkou](../2026-12-12-osobni/README.md#co-vyšlo). Při návratu zůstala zachována všechna
dříve zadaná data a všechny sdílené soubory. Největší rozdíl v zápisu ukázala hypotéka.

## Co ověřit při čtení plánů

| Nový plán | Co agent potřeboval upřesnit | Co ukázal návrat |
| --- | --- | --- |
| [01 Zakázka](01/plan.md) · [zadání](../../zadani/01.md) | Co už bylo zaplaceno a jaký paušál uživatel myslí? | Změní se tržba, přijaté peníze i zaplacené náklady. |
| [02 Dary](02/plan.md) · [zadání](../../zadani/02.md) | Je mzda hrubá a kolik už bylo sraženo? | Dary jsou podmínkou alternativy. Sražené zálohy se dědí. |
| [03 Prodej akcií](03/plan.md) · [zadání](../../zadani/03.md) | Jde o cenu, nebo zisk? Byly další prodeje? | I rozdíl jedné koruny změní výsledek. |
| [04 Vedlejší živnost](04/plan.md) · [zadání](../../zadani/04.md) | Kolik měsíců se započítá a jaké jsou výdaje? | Lze srovnat změnu účasti i [výpočet bez korekce](04/model.md) nad stejným podkladem. |
| [05 Nájem](05/plan.md) · [zadání](../../zadani/05.md) | Jde o nájem bytu a jak se určí výdaje? | Změna způsobu uplatnění výdajů nechá příjem beze změny. |
| [06 Přenos ztráty](06/plan.md) · [zadání](../../zadani/06.md) | Jaká část ztráty je ještě k dispozici? | V posledním roce se čerpá zbytek. Bez měsíce přehledu se nepřenášejí zálohy na pojistné. |
| [07 Úroky](07/plan.md) · [zadání](../../zadani/07.md) | Kdo uplatňuje děti a úroky a za jak dlouho? | Odhad zůstává ve [sdíleném podkladu](07/rodina.md), částka od banky má vlastní zdroj. |
| [08 Mzda](08/plan.md) · [zadání](../../zadani/08.md) | Jde o hrubou mzdu a stejných dvanáct měsíců? | Nová varianta nahrazuje celý seznam měsíců, včetně nezměněného pololetí. |
| [09 Výhled](09/plan.md) · [zadání](../../zadani/09.md) | Jak porostou parametry a ze kterých pravidel se vychází? | `pending` vrací prázdné odhady vstupů. `check` hlásí `rok.odhad` u obou variant. |
| [10 Dohoda](10/plan.md) · [zadání](../../zadani/10.md) | O jakou dohodu jde a bylo podepsáno prohlášení? | `dan-celkem` zachytí i srážku mimo přiznání. Výše vratky je samostatná otázka. |

V [původním podkladu](../2026-12-12-osobni/07/rodina-2026.md) se odhad poznal jen z průvodní věty. Nový zápis
`odpocty.uroky = ~36 000 Kč` jej ukáže i přes `pending`. První agent doporučil později přepsat
odhad přímo v podkladu. Tím by se změnil i původní plán. Při návratu dostal jiný agent výslovný
požadavek na zachování odhadu a skutečnost zapsal zvlášť. Tento postup jsme doplnili
do [návodu pro agenta](../../../../skills/cz-taxes/SKILL.md#při-první-i-další-návštěvě).

## Jak jsme postupovali

1. Agent dostal úvodní otázku a po svých dotazech stejné upřesnění jako při první zkoušce.
   Přístup k řešením a testům jsme v zadání vyloučili. U případů 04, 06, 08 a 10 se některé
   částky objevovaly i v běžné dokumentaci. Tyto případy proto převzali od začátku další agenti
   jen s návodem, gramatikou a příkazy projektu.
2. Další návštěvu vždy převzal nový agent bez historie rozhovoru. Dostal jen plán s podklady
   a navazující požadavek. Ve všech dvaceti záznamech postupu je použití [katalogu](../../../../doc/gramatika/v1.md).
   Zkouška sama neprokazuje, jak by agent uspěl bez něj.
3. Porovnali jsme odpovědi s výpočtem, rozbalené vstupy po návratu s první verzí a sdílené soubory
   po bajtech. Agenti přidali zápis na konec stávajícího bloku. U případu 06 rozšířili také nadpis
   o další rok a u 06 a 10 připsali otázku do prózy. Pro tuto publikaci jsme ponechali původní úvod,
   oddělili nový zápis do dalšího bloku a vložili mezi ně zadání druhé návštěvy a značku
   `<!-- dalsi-navsteva -->`.

Příkaz `python3 -BEs tests/test_visits.py` přepočítá obě části záznamů bez volání agentů.
[Původní i nové zápisy](../../../test_visits.py) porovnává se stejnými očekávanými výsledky.
Shoda měří opakovatelnost práce s modelem. [Ověření proti nezávislým podkladům](../../../../doc/overeni.md)
má jiné zdroje.
