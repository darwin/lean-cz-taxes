# Zkoušky předání plánu mezi agenty

## Proč zkoušíme dvě návštěvy

„Mám dvě děti a hypotéku. Jakou budu mít letos daň?“ I správný výpočet dá zavádějící odpověď, pokud agent
bez zeptání přisoudí obě děti jednomu rodiči. A co když máme zatím jen odhad úroků a potvrzení banky
přineseme za měsíc?

Při první návštěvě zkoušíme, zda agent zjistí chybějící údaje a uloží srozumitelný plán. Při druhé ho převezme
jiný agent bez historie rozhovoru. Má vysvětlit, jak se odpověď změnila, a zachovat původní podklady.
U [hypotéky](zadani/07.md) tak můžeme i po doplnění potvrzení znovu spočítat daň podle odhadu.

## Zkouškové rozhovory

Každý rozhovor má stálé číslo. Název otevře zadání bez výsledků. Všechny údaje jsou smyšlené.

| Rozhovor | Otázka při návratu |
| --- | --- |
| [01 · Zakázka](zadani/01.md) | O kolik víc mi zbude z další zakázky po zaplacení nákladů a odvodů? |
| [02 · Dary](zadani/02.md) | Jak se změní přeplatek, když doložím dary? |
| [03 · Prodej akcií](zadani/03.md) | Co se stane s daní při zvýšení prodejní ceny o korunu? |
| [04 · Vedlejší živnost](zadani/04.md) | Budu platit důchodové pojistné i při tržbě o korunu nižší? |
| [05 · Nájem](zadani/05.md) | Jak vyjde daň při skutečných výdajích místo paušálu? |
| [06 · Přenos ztráty](zadani/06.md) | Kolik z původní ztráty ještě uplatním ve třetím roce? |
| [07 · Úroky z hypotéky](zadani/07.md) | Jak se liší daň podle potvrzení banky od původního odhadu? |
| [08 · Zvýšení mzdy](zadani/08.md) | O kolik mi za rok zbude víc, když mi přidají od července? |
| [09 · Odhad pro rok 2028](zadani/09.md) | Jak se při stejném odhadu růstu mezd projeví vyšší tržby? |
| [10 · Lednová dohoda](zadani/10.md) | Co se změní, když do přiznání zahrnu i příjem z dohody se srážkovou daní? |
| [11 · Dítě po půlrocích](zadani/11.md) | Jak vyjde daň každému rodiči a celé rodině, když se v červenci vystřídáme? |
| [12 · Současné hypotéky](zadani/12.md) | Kolik dohromady ušetříme, když úroky z druhého úvěru uplatní jen manžel? |
| [13 · Mzda a podíl ve dvou firmách](zadani/13.md) | Co když mi první firma zvýší mzdu a zisk vyplatí druhá firma? |
| [14 · Dcera vyplácí zisk matce](zadani/14.md) | Kolik dostane vlastnice a kolik zůstane ve skupině, když zisk rozdělí i matka? |
| [15 · Původ plnění ze svěřenského fondu](zadani/15.md) | Z čeho fond pokryje vyšší platbu a kolik dostane syn po srážce? |
| [16 · Zahraniční dcera bez smluvních podkladů](zadani/16.md) | Stačí doplněná smlouva k výpočtu zápočtu a daně české firmy? |
| [17 · Sleva po úhradě služby](zadani/17.md) | Změní pozdější dobropis březnovou DPH a kolik vrátíme zákazníkovi? |
| [18 · Přidat jen jednomu zaměstnanci](zadani/18.md) | Jak se zvýšení jedné mzdy projeví u obou zaměstnanců a u firmy? |
| [19 · Tři roky jedné firmy](zadani/19.md) | Naváže přejmenovaná firma na svou ztrátu a zůstane první rok shodný se snímkem? |
| [20 · Nabídka částek k rozdělení](zadani/20.md) | Které kombinace výplat jsou přípustné a která mi přinese nejvíc? |
| [21 · Cílová výplata ze tří firem](zadani/21.md) | Co když mi dvě firmy vyplatí podíl současně a výpis k odkupu ETF ještě nemám? |
| [22 · Akcie, opce a futures u brokera](zadani/22.md) | Co lze spočítat bez derivátů a jak změní výsledek nižší zahraniční srážka? |
| [23 · Společník s výpisem brokera](zadani/23.md) | Jak porovnat mzdu a podíly ze tří firem po opravě dividendy a doložení opcí? |
| [24 · Změní seskupení opcí výběr firmy?](zadani/24.md) | Která možnost splní cíl s nejnižší výplatou všem společníkům? |

## Záznamy běhů

Každý běh má vlastní záznam o průběhu, otázkách agentů a výsledcích. Může zahrnout celou sadu
nebo libovolný výběr rozhovorů. Stejné číslo v různých bězích vždy označuje stejné zadání.

| Běh | Rozhovory | Agent a verze | Model a effort | Co jsme zjistili |
| --- | --- | --- | --- | --- |
| [12. 12. 2026 · Osobní scénáře](behy/2026-12-12-osobni/README.md) | 01–10 | Codex CLI 0.177.3 | `gpt-6.3-astra` (`max`) | U dohody bylo potřeba započítat i srážku mimo přiznání. |
| [19. 12. 2026 · Opakování po vydání katalogu](behy/2026-12-19-opakovani/README.md) | 01–10 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Částky se shodly. U hypotéky tentokrát poznal odhad i příkaz `pending`. |
| [19. 12. 2026 · Rodina, firmy a DPH](behy/2026-12-19-propojene/README.md) | 11–20 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | V rozhovoru 20 agent při návratu změnil původní vstup. Záznam popisuje i opravu pro zveřejnění. |
| [19. 12. 2026 · Tři firmy a zahraniční fond](behy/2026-12-19-spolecnik/README.md) | 21 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Tři možnosti daly stejný čistý příjem. K výběru je třeba znát ještě další prioritu. |
| [19. 12. 2026 · Akcie, opce a futures](behy/2026-12-19-derivaty/README.md) | 22 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Omezení zaznělo před sběrem údajů. Při návratu agent odmítl zadat opce mezi cenné papíry. |
| [19. 12. 2026 · Roční úhrny derivátů](behy/2026-12-19-rocni-derivaty/README.md) | 22 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Agent odlišil posouzené úhrny od výpisu. Změnil pouze srážku u dividendy. |
| [19. 12. 2026 · Společník s výpisem](behy/2026-12-19-investor/README.md) | 23 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Obě návštěvy vyžadovaly pomocný skript pro přenos mezi dvěma plány. |
| [20. 12. 2026 · Výpis přímo u společníka](behy/2026-12-20-investor/README.md) | 23 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Jeden plán a dvě CSV stačily pro obě návštěvy. Všech sedm výsledků se shodlo s prvním během. |
| [20. 12. 2026 · Seskupení a výplata](behy/2026-12-20-vyklady/README.md) | 24 | Codex CLI 0.179.0 | `gpt-6.3-astra` (`max`) | Řízená zkouška v jedné relaci. Uložení volby zachovalo původní porovnání i vítěze. |

Verzi Codex CLI, označení modelu a nastavení úsilí (`effort`) jsme ověřili u běžících agentů.
V každém z uvedených běhů bylo nastavení při obou návštěvách stejné.

## Jak zkoušku zopakovat

1. Vyberte rozhovor. Prvnímu agentovi dejte [návod](../../skills/cz-taxes/SKILL.md) a jen první dotaz.
   „Letos“ znamená rok 2026. Pokud zadání neříká jinak, počítejte s českou rezidencí, základní slevou
   na poplatníka a pouze uvedenými příjmy, slevami a odpočty.
2. Počkejte na otázky. Pak předejte upřesnění s případnými přílohami a nechte agenta uložit plán v Markdownu.
   Uschovejte si první verzi plánu, podklady a odpověď.
3. V nové konverzaci předejte dalšímu agentovi plán s podklady a požadavek z druhé návštěvy.
   U rozhovorů 19 a 24 přiložte i uložený snímek. Starší běhy si nechte pro vlastní srovnání.
4. Porovnejte oba výpočty. Lze znovu získat první výsledek? Zůstaly sdílené podklady stejné?
   Vysvětlil agent, které údaje změnil a jak se projevily ve výsledku?

Nový běh uložte do `behy/YYYY-MM-DD-slug/`. Do jeho `README.md` zapište agenta, jeho verzi, model a `effort`.
Pokud se nastavení liší, uveďte ho zvlášť pro každou návštěvu nebo skupinu rozhovorů.
Popište výběr rozhovorů, průběh a výsledky včetně zásahů před zveřejněním. U každého rozhovoru odkažte na jeho
zadání a na `NN/plan.md` s podklady. Při opakování jen 07 a 16 tak vzniknou složky `07/` a `16/`.
Do tabulky [Záznamy běhů](#záznamy-běhů) přidejte řádek s odkazem na nový běh.

Po `lake build` přepočítá příkaz `python3 -BEs tests/test_visits.py` z kořene projektu obě návštěvy
bez volání agentů. Pro automatické ověření dalšího běhu doplňte do [testu](../test_visits.py)
jeho plány a očekávané výsledky. Hranici mezi návštěvami označuje `<!-- dalsi-navsteva -->`
v plánu nebo u 24 v [podkladu opcí](behy/2026-12-20-vyklady/24/opce.md).
[Správnost vůči nezávislým zdrojům](../../doc/overeni.md#vnější-případy) ověřujeme zvlášť.
