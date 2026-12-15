# Rozvoj modelu

[Backlog](../BACKLOG.md) · [Hranice modelu](hranice-modelu.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md)

**Kolik mi po dani a pojistném zbude, když změním způsob práce nebo podnikání?** Přednost mají
výpočty, které mohou změnit rozhodnutí zaměstnance, OSVČ nebo společníka malé firmy.
Počet pokrytých paragrafů měří šíři záběru. Přínos každé etapy ověříme na konkrétním
srovnání, ke kterému dnes chybí část výpočtu.

## Proč v tomto pořadí

### A. Mzdy a dohody

U dvou [dohod o provedení práce](vstup/prijmy.md#dohody-o-provedení-práce) po 6 000 Kč
v jednom měsíci roku 2026 model u jediného plátce hlásí účast na pojištění, u dvou různých
plátců ji nehlásí. K porovnání čistých odměn ještě chybí [výše pojistného z dohod](hranice-modelu.md#pojistné-zaměstnance).
Proto začínáme rozlišením zaměstnavatelů a pracovních vztahů v rámci měsíce.

Výsledek etapy ověříme na souběhu mzdy, dohody a podnikání. Ukážeme čistou částku zaměstnance
i náklad zaměstnavatele. U ročního maxima sociálního pojištění ověříme, že se při výpočtu
zbývajícího základu pro OSVČ započítal každý základ ze zaměstnání právě jednou.

### B. Daň z příjmů běžné s.r.o.

Náklad na mzdu využijeme při [porovnání OSVČ se s.r.o.](plany.md#osvč-nebo-sro).
Vycházíme z výsledku hospodaření, který dodá firma. Model má vysvětlit, jak úpravy základu,
odpisy a ztráty ovlivní daň firmy a jak se zaplacené zálohy promítnou do vyúčtování.

Porovnáme stejnou firmu při výplatě zisku a při ponechání části zisku ve firmě.
Zvlášť ukážeme základ daně, zisk po dani, doloženou částku k rozdělení a peníze, které
společník skutečně dostal. Vyšší základ daně může vzniknout i bez dalšího příjmu peněz.

### C. Tuzemská DPH

Dosavadní [výpočet obratu](hranice-modelu.md#obrat-pro-registraci-k-dph) pomáhá určit den
vzniku plátcovství. Dopad na OSVČ i firmu zjistíme až z jednotlivých plnění, záloh, odpočtů a oprav.
Potřebujeme proto sledovat, ke kterému dokladu a období každá částka patří.

U zakázky, během níž se dodavatel stane plátcem, porovnáme zachování konečné ceny pro zákazníka
se zachováním ceny bez daně. Na prosincové faktuře zaplacené v lednu ověříme, že výpočet
rozlišuje období přiznání a den platby a že se DPH z peněžního toku neodečte dvakrát.

## Jak propojit výpočty

Zachováme samostatné výpočty v [CzLaw](../CzLaw/README.md). U osoby skládáme měsíční mzdy
do ročního výsledku, u firmy potřebujeme začátek a konec jejího období a u DPH rozhodné dny
jednotlivých plnění. Do společného scénáře budeme předávat výsledné částky s údajem,
komu patří, za jaké období a z čeho vznikly.

- **Účetnictví vede firma.** Do modelu přebíráme doložené údaje potřebné pro výpočet.
  Pokud chybí rozhodný údaj, [kontrola úplnosti](scenare.md#stačí-údaje-pro-moji-otázku)
  má pojmenovat mezeru. Potvrzená nula a neznámá částka mají různé důsledky pro porovnání.
- **Úpravy nezávislé na mzdě stačí spočítat jednou.** [Hledání mzdy](plany.md#hledání-mzdy)
  může projít desítky tisíc částek. Pro každou mzdu znovu určíme její náklad,
  navazující daň firmy a čistý příjem společníka. Vedle [běžných měření](vyvoj.md#kontrola-při-vývoji)
  proto porovnáme čas výpočtu stejné firmy s hledáním mzdy i bez něj.
- **Důkaz v Leanu platí za uvedených předpokladů.** Zda vstup odpovídá danému
  případu a zda jsme zachytili podstatné výjimky, prověřujeme také na
  [vnějších příkladech](overeni.md#vnější-případy). Omezení zapisujeme do [hranic modelu](hranice-modelu.md).

## Jak vybrat další rozšíření

Po tuzemské DPH znovu posoudíme přínos a náklady dalších oblastí. U každého návrhu si položíme čtyři otázky.

1. Mezi kterými **variantami** se člověk rozhoduje a který výsledek mu dnes chybí?
2. Dokáže potřebné údaje získat z **dokladů**, které má k dispozici?
3. Která ustanovení výpočet dokládají a s jakým **nezávislým výsledkem** ho porovnáme?
4. Co bude při [přidání dalšího roku](vyvoj.md#jak-přidat-zdaňovací-období)
   potřeba aktualizovat a jak ověříme, že starší scénáře stále vycházejí správně?

První možností je **daň z nemovitých věcí** pro běžný byt, dům nebo pozemek. Místní koeficient
bychom nejdřív převzali jako doložený vstup pro konkrétní místo a rok. Automatický výběr
z obecních vyhlášek by měl vlastní náklady na získávání a údržbu dat. O něm i o specializovaných
režimech mezd, DPPO a DPH rozhodneme podle konkrétních případů. Spotřební a energetické
daně i ostatní odvody zatím zůstávají [tématy k rozplánování](../BACKLOG.md#plánováno).
