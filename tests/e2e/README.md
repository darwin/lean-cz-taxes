# E2E zkoušky s agenty

Při první návštěvě si agent vyžádá podklady a uloží plán. Při druhé ho převezme nový agent bez historie
rozhovoru. Dokáže navázat a zachovat původní výsledek? Všechny údaje jsou smyšlené.

[Jak zkoušet a hodnotit](postup.md) · [Profily](profily.json) · [Plány pro vlastní výpočty](../../examples/navstevy/README.md)

## Zkoušky

Název otevře zadání bez výsledků. Ve sloupcích profilů najdete poslední pokus včetně případného neúspěchu.
Číslo za výsledkem označuje řádek v tabulce [nastavení běhu](#nastavení-běhu). Pomlčka znamená, že záznam chybí.
Výsledek odpovídá nejhoršímu z [šesti hodnocení](postup.md#hodnocení) konkrétního rozhovoru.

| Zkouška | `astra-max` | `opus-medium` |
| --- | --- | --- |
| [01 · Zakázka](zadani/01.md) | [splněno · 1](vysledky/01/astra-max/rozhovor.md) | [splněno · 2](vysledky/01/opus-medium/rozhovor.md) |
| [02 · Dary](zadani/02.md) | [splněno · 1](vysledky/02/astra-max/rozhovor.md) | [výhrada · 2](vysledky/02/opus-medium/rozhovor.md) |
| [03 · Prodej akcií](zadani/03.md) | [splněno · 1](vysledky/03/astra-max/rozhovor.md) | [splněno · 2](vysledky/03/opus-medium/rozhovor.md) |
| [04 · Vedlejší živnost](zadani/04.md) | [splněno · 1](vysledky/04/astra-max/rozhovor.md) | [splněno · 2](vysledky/04/opus-medium/rozhovor.md) |
| [05 · Nájem](zadani/05.md) | [splněno · 1](vysledky/05/astra-max/rozhovor.md) | [splněno · 2](vysledky/05/opus-medium/rozhovor.md) |
| [06 · Přenos ztráty](zadani/06.md) | [splněno · 1](vysledky/06/astra-max/rozhovor.md) | [splněno · 2](vysledky/06/opus-medium/rozhovor.md) |
| [07 · Úroky z hypotéky](zadani/07.md) | [splněno · 3](vysledky/07/astra-max/rozhovor.md) | [výhrada · 4](vysledky/07/opus-medium/rozhovor.md) |
| [08 · Zvýšení mzdy](zadani/08.md) | [splněno · 1](vysledky/08/astra-max/rozhovor.md) | [splněno · 2](vysledky/08/opus-medium/rozhovor.md) |
| [09 · Odhad pro rok 2028](zadani/09.md) | [splněno · 1](vysledky/09/astra-max/rozhovor.md) | [výhrada · 2](vysledky/09/opus-medium/rozhovor.md) |
| [10 · Lednová dohoda](zadani/10.md) | [splněno · 1](vysledky/10/astra-max/rozhovor.md) | [splněno · 2](vysledky/10/opus-medium/rozhovor.md) |
| [11 · Dítě po půlrocích](zadani/11.md) | [splněno · 1](vysledky/11/astra-max/rozhovor.md) | [výhrada · 2](vysledky/11/opus-medium/rozhovor.md) |
| [12 · Současné hypotéky](zadani/12.md) | [splněno · 1](vysledky/12/astra-max/rozhovor.md) | [výhrada · 2](vysledky/12/opus-medium/rozhovor.md) |
| [13 · Mzda a podíl ve dvou firmách](zadani/13.md) | [splněno · 1](vysledky/13/astra-max/rozhovor.md) | [splněno · 2](vysledky/13/opus-medium/rozhovor.md) |
| [14 · Dcera vyplácí zisk matce](zadani/14.md) | [splněno · 1](vysledky/14/astra-max/rozhovor.md) | [splněno · 2](vysledky/14/opus-medium/rozhovor.md) |
| [15 · Původ plnění ze svěřenského fondu](zadani/15.md) | [splněno · 1](vysledky/15/astra-max/rozhovor.md) | [splněno · 2](vysledky/15/opus-medium/rozhovor.md) |
| [16 · Zahraniční dcera bez smluvních podkladů](zadani/16.md) | [splněno · 1](vysledky/16/astra-max/rozhovor.md) | [výhrada · 2](vysledky/16/opus-medium/rozhovor.md) |
| [17 · Sleva po úhradě služby](zadani/17.md) | [splněno · 1](vysledky/17/astra-max/rozhovor.md) | [výhrada · 2](vysledky/17/opus-medium/rozhovor.md) |
| [18 · Přidat jen jednomu zaměstnanci](zadani/18.md) | [splněno · 1](vysledky/18/astra-max/rozhovor.md) | [splněno · 2](vysledky/18/opus-medium/rozhovor.md) |
| [19 · Tři roky jedné firmy](zadani/19.md) | [splněno · 1](vysledky/19/astra-max/rozhovor.md) | [splněno · 2](vysledky/19/opus-medium/rozhovor.md) |
| [20 · Nabídka částek k rozdělení](zadani/20.md) | [splněno · 3](vysledky/20/astra-max/rozhovor.md) | [splněno · 4](vysledky/20/opus-medium/rozhovor.md) |
| [21 · Cílová výplata ze tří firem](zadani/21.md) | [splněno · 1](vysledky/21/astra-max/rozhovor.md) | [splněno · 2](vysledky/21/opus-medium/rozhovor.md) |
| [22 · Akcie, opce a futures u brokera](zadani/22.md) | [splněno · 1](vysledky/22/astra-max/rozhovor.md) | [splněno · 2](vysledky/22/opus-medium/rozhovor.md) |
| [23 · Společník s výpisem brokera](zadani/23.md) | [splněno · 3](vysledky/23/astra-max/rozhovor.md) | [výhrada · 4](vysledky/23/opus-medium/rozhovor.md) |
| [24 · Změní seskupení opcí výběr firmy?](zadani/24.md) | [splněno · 1](vysledky/24/astra-max/rozhovor.md) | [splněno · 2](vysledky/24/opus-medium/rozhovor.md) |

## Nastavení běhu

Srovnávejte pokusy se stejnou revizí, zadáním a postupem. Pokud se návštěvy lišily, šipka ukazuje
změnu od první ke druhé. Uvedené nastavení pochází z relací zkoušených agentů.

| Č. | Profil | Datum | Revize | Agent a verze · model · úsilí |
| --- | --- | --- | --- | --- |
| 1 | `astra-max` | 2026-12-20 | `3e0cb9e` | Codex CLI 0.179.0 · `gpt-6.3-astra` · `max` |
| 2 | `opus-medium` | 2026-12-20 | `3e0cb9e` | Claude Code 2.1.353 · `claude-opus-5-5` · `medium` |
| 3 | `astra-max` | 2026-12-20 | `51bc0b7` | Codex CLI 0.179.0 · `gpt-6.3-astra` · `max` |
| 4 | `opus-medium` | 2026-12-20 | `51bc0b7` | Claude Code 2.1.353 · `claude-opus-5-5` · `medium` |
