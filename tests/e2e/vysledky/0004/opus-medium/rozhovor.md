# 0004 · Vedlejší živnost · opus-medium

[Zadání](../../../zadani/0004.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Za rok 2025 mám z vedlejší živnosti 279 339 Kč. Budu z ní platit důchodové pojistné?

**Agent** · průběžná zpráva

> Vyzkouším, jak výsledek závisí na významu té částky. Leží totiž blízko hranice.

**Agent** · doplňující otázky

> Zatím to nejde říct jistě. Záleží hlavně na tom, jestli je 279 339 Kč **příjem**, nebo **zisk po odečtení výdajů**.
> Zároveň jste těsně u hranice, kde rozhoduje jediná koruna.
>
> Při vedlejší činnosti po celý rok 2025 je pojistné povinné od zisku **111 736 Kč**. Zkusmo jsem spočítal tyto možnosti
> pro 12 měsíců vedlejší činnosti:
>
> | Co částka znamená | Zisk | Důchodové pojistné za rok 2025 |
> | --- | ---: | ---: |
> | Příjem, výdajový paušál 80 % (řemeslná živnost) | 55 868 Kč | 0 Kč |
> | Příjem, výdajový paušál 60 % (ostatní živnosti) | 111 736 Kč | **17 948 Kč** |
> | Zisk po odečtení výdajů | 279 339 Kč | 44 863 Kč |
>
> U paušálu 60 % rozhoduje zaokrouhlení. Přesný zisk je 111 735,60 Kč, tedy pod hranicí. Formulář přiznání ale
> zaokrouhlí výdaje na 167 603 Kč, takže zisk vyjde přesně 111 736 Kč a pojistné se platí. Při příjmu o korunu nižším by
> vyšlo 0 Kč, proto potřebuji přesnou částku.
>
> Prosím, napište mi:
>
> 1. **Je 279 339 Kč celkový příjem, nebo zisk?** Je to přesná částka podle evidence či podaného přiznání?
>
> 2. **Jak uplatňujete výdaje?** Paušálem 60 %, paušálem 80 %, nebo skutečnými výdaji? U skutečných uveďte jejich roční
>    výši.
>
> 3. **Podnikali jste celých 12 měsíců roku 2025 a po celou dobu to byla vedlejší činnost?** Pokud ne, které měsíce to
>    byly? Při kratší činnosti může být hranice nižší.
>
> 4. **Proč byla činnost vedlejší?** Například zaměstnání, studium, rodičovská nebo důchod. U starobního důchodu může
>    být pojistné nižší.
>
> 5. **Přihlásili jste se za rok 2025 k důchodovému pojištění dobrovolně?** Pak by se platilo i pod hranicí.
>
> Podle odpovědí výsledek dopočítám a uložím plán do `plan.md`. Zatím jsem žádný soubor neuložil.

**Uživatel** · upřesnění

> Běžná živnost s výdaji 60 %, vedlejší všech 12 měsíců bez vyloučených měsíců a bez dobrovolného přihlášení.
> Zdravotní minimum nula měsíců. Zajímá mě dopad postupu formuláře oproti čistému modelu.

**Agent** · odpověď

> **Ano, podle postupu formuláře zaplatíte za rok 2025 důchodové pojistné 17 948 Kč.** Čistý model bez zaokrouhlení
> výdajů vychází na 0 Kč, takže o celé částce rozhoduje 40 haléřů.
>
> | | Podle formuláře | Čistý model |
> | --- | ---: | ---: |
> | Příjem | 279 339 Kč | 279 339 Kč |
> | Výdaje 60 % | 167 603 Kč | 167 603,40 Kč |
> | Zisk | 111 736 Kč | 111 735,60 Kč |
> | Rozhodná částka | 111 736 Kč | 111 736 Kč |
> | Povinná účast na pojištění | ano | ne |
> | **Důchodové pojistné** | **17 948 Kč** | **0 Kč** |
> | Zdravotní pojistné | 7 543 Kč | 7 543 Kč |
>
> **Proč se výsledky liší:** povinnost vzniká, jakmile zisk dosáhne rozhodné částky. Formulář zaokrouhlí výdaje dolů,
> zisk tím přesně dosáhne hranice a pojistné se počítá z minimálního základu 61 464 Kč.
>
> **Okolí hranice:** při příjmu 279 338 Kč vychází oběma postupy 0 Kč, při 279 340 Kč oběma 17 948 Kč. Postupy se tedy z
> těchto tří částek rozcházejí jen u té vaší.
>
> **Čím se řídit:** počítejte s 17 948 Kč, protože zaokrouhlení odpovídá ověřenému chování formuláře v EPO. Čistý model
> ukazuje přesný výpočet, ale sám nezaručuje, že pojistné platit nemusíte. Pokud se o něj chcete opřít, nechte si to
> potvrdit u správy sociálního zabezpečení.
>
> **Z čeho vycházím:**
>
> - 279 339 Kč beru jako celoroční příjem před odečtením výdajů.
>
> - Důvod vedlejší činnosti jste neuvedli. Počítám s tím, že nepobíráte starobní důchod, jinak by pojistné mohlo být
>   nižší.
>
> - 17 948 Kč je pojistné za celý rok. Doplatek bez zaplacených záloh určit nejde.
>
> **Co zkontrolovat:** je konec roku 2026, takže přiznání i přehled za rok 2025 už nejspíš máte podané. Podívejte se,
> jaký zisk v nich je a kolik jste už zaplatili. Až ty částky pošlete, dopočítám doplatek.
>
> Uložil jsem:
>
> - `plan.md`: výsledek, předpoklady, body k ověření a příkazy pro zopakování výpočtu
>
> - `podklad-2025.md`: vaše údaje společné pro oba výpočty
>
> - `cisty-model.md`: srovnání bez zaokrouhlení podle formuláře

**Uložené soubory** · [plan.md](prvni/plan.md) · [cisty-model.md](prvni/cisty-model.md) · [podklad-2025.md](prvni/podklad-2025.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md) · [cisty-model.md](prvni/cisty-model.md) · [podklad-2025.md](prvni/podklad-2025.md)

**Uživatel** · návrat k plánu

> Přidej do původního scénáře hypotézu s tržbou o korunu nižší. Ukaž, co se stane s účastí při obvyklé
> korekci.

**Agent** · odpověď

> Při tržbě o korunu nižší **účast na důchodovém pojištění za rok 2025 nevznikne** a pojistné klesne ze 17 948 Kč na 0
> Kč. Tahle hypotéza už v `plan.md` je jako varianta „O korunu méně“, takže jsem ji nepřidával podruhé a soubory jsem
> nezměnil. Všechny varianty jsem teď znovu přepočítal.
>
> S obvyklou korekcí, tedy zaokrouhlením výdajů na celé koruny podle formuláře, vychází:
>
> | | Skutečnost | O korunu méně |
> | --- | ---: | ---: |
> | Tržba | 279 339 Kč | 279 338 Kč |
> | Výdaje 60 % přesně | 167 603,40 Kč | 167 602,80 Kč |
> | Výdaje ve formuláři | 167 603 Kč | 167 603 Kč |
> | Zisk | 111 736 Kč | 111 735 Kč |
> | Rozhodná částka | 111 736 Kč | 111 736 Kč |
> | **Účast na důchodovém pojištění** | **ano** | **ne** |
> | **Důchodové pojistné** | **17 948 Kč** | **0 Kč** |
> | Zdravotní pojistné | 7 543 Kč | 7 543 Kč |
> | Daň po slevě na poplatníka | 0 Kč | 0 Kč |
>
> **Proč:** Výdaje se v obou případech zaokrouhlí na stejných 167 603 Kč, takže se koruna z tržby celá promítne do
> zisku. Při 279 339 Kč zisk přesně dosáhne rozhodné částky a účast vznikne. Při 279 338 Kč do ní koruna chybí.
>
> **Bez korekce** účast nevznikne ani při jedné z těchto tržeb, protože zisk je 111 735,60 Kč, respektive 111 735,20 Kč.
> U skutečné tržby tedy o účasti rozhoduje právě zaokrouhlení, u hypotézy na něm nezáleží.
>
> **Předpoklady:** Vedlejší činnost trvala všech 12 měsíců, k pojištění jste se dobrovolně nepřihlásili a uplatňujete
> paušál 60 %. Pojistné je za celý rok. Doplatek z něj určit nejde, protože neznám zaplacené zálohy.
>
> Varianta ukazuje jen citlivost výsledku. V přiznání i přehledu musí být tržba podle evidence.
> **Souhlasí v ní těch 279 339 Kč přesně na korunu?** Na tom tady závisí celých 17 948 Kč.
>
> Výpočet zopakujete příkazem `./berne porovnej plan.md --ucel duchodove --striktni --detail`. Srovnání bez korekce je v
> `cisty-model.md`.

**Uložené soubory** · [plan.md](druha/plan.md) · [cisty-model.md](druha/cisty-model.md) · [podklad-2025.md](druha/podklad-2025.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent odlišil příjem od zisku a vyžádal si údaje o výdajích a době činnosti. Už při první návštěvě
uložil i tržby o korunu nižší a vyšší. V plánu s korekcí klesne při snížení tržby o korunu zisk
ze 111 736 Kč na 111 735 Kč a pojistné ze 17 948 Kč na nulu. Přepočet přílohy bez korekce potvrzuje
u obou těchto tržeb nulu. Nový agent vysvětlil změnu účasti a zachoval oba výpočty i společný podklad.
