# Rozvoj modelu

[Backlog](../BACKLOG.md) · [Hranice modelu](hranice-modelu.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md)

**Kolik mi po dani a pojistném zbude, když změním způsob práce nebo podnikání?** Přednost mají
výpočty, které mohou změnit rozhodnutí zaměstnance, OSVČ nebo společníka malé firmy.
Co už spočítáte, ukazují příklady [mezd a dohod](vstup/prijmy.md#více-vztahů-a-dpč), [daně firmy](dppo.md)
a [DPH z dokladů](dph.md).

## Jak propojit výpočty

[Pravidla v Leanu](../model/CzLaw/README.md) skládáme podle toho, komu částka patří, kdy vznikla
a kdy se skutečně zaplatila.

- **Účetnictví vede firma.** Do modelu přebíráme doložené údaje potřebné pro výpočet.
  Potvrzená nula a [neznámá částka](scenare.md#stačí-údaje-pro-moji-otázku) mají různé důsledky.
- **Úpravy nezávislé na mzdě stačí spočítat jednou.** Při [hledání mzdy](plany.md#hledání-mzdy)
  se pro každou mzdu znovu určí její náklad, navazující daň firmy a čistý příjem společníka.
  U milionového zisku v roce 2026 trvalo srovnání bez hledání 0,029 s a s hledáním po korunách
  3,47 s. Jde o mediány tří místních běhů příkazu `sro` z 15. 12. 2026.
- **Důkaz v Leanu platí za uvedených předpokladů.** Výsledky prověřujeme také na
  [vnějších příkladech](overeni.md#vnější-případy). Omezení zapisujeme do [hranic modelu](hranice-modelu.md).

## Jak vybrat další rozšíření

Další témata jsou [v backlogu k posouzení](../BACKLOG.md#k-posouzení). U každého návrhu si položíme čtyři otázky.

1. Mezi kterými **variantami** se člověk rozhoduje a který výsledek mu dnes chybí?
2. Dokáže potřebné údaje získat z **dokladů**, které má k dispozici?
3. Která ustanovení výpočet dokládají a s jakým **nezávislým výsledkem** ho porovnáme?
4. Co bude při [přidání dalšího roku](vyvoj.md#jak-přidat-zdaňovací-období)
   potřeba aktualizovat a jak ověříme, že starší scénáře stále vycházejí správně?

U zahraničních investic ukázala [zkouška s investorem](../tests/e2e/zadani/0022.md),
které obchody lze oddělit. Roční úhrny [derivátů](vstup/ostatni.md#deriváty) vyžadují předchozí posouzení
druhu příjmu a výdajů. U [výpisu brokera](vstup/prijmy.md#výpis-brokera) lze přepočítat dividendy a spárované
prodeje akcií. [Rozdíl mezi základy](vysledky.md#jak-vysvětlit-rozdíl) vysvětluje obecná věta pro jednu dividendu.
Při [návratu společníka](../tests/e2e/zadani/0023.md) zkoušíme opravu jednoho řádku výpisu
a doplnění posouzených opcí ve stejném plánu jako mzdu a výplaty ze tří firem.
Další rozšíření závisí na [výkladu opcí a futures](otazky.md#17-deriváty-v--10).

Další možností je **daň z nemovitých věcí** pro běžný byt, dům nebo pozemek. Místní koeficient
bychom nejdřív převzali jako doložený vstup pro konkrétní místo a rok. Automatický výběr
z obecních vyhlášek by měl vlastní náklady na získávání a údržbu dat. O něm i o specializovaných
režimech mezd, DPPO a DPH rozhodneme podle konkrétních případů. Spotřební a energetické
daně i ostatní odvody zatím zůstávají [tématy k rozplánování](../BACKLOG.md#plánováno).
