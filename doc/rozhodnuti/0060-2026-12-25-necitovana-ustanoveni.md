# Rozhodnutí 0060 – Evidence necitovaných ustanovení

Datum: 2026-12-25 · Stav: přijato

## Kontext

[Kontrola citací](0006-2026-12-09-citace-pravidel.md) i [kontrola odkazů](0037-2026-12-22-odkazy-ustanoveni.md) začínají
u toho, co model cituje. O paragrafu, na který nikdo nenarazil, neřeknou nic. První průchod takových paragrafů našel
výpočty bez citace jejich opory, například zaokrouhlení základu daně firmy podle § 20 odst. 11 zákona o daních z příjmů,
a omezení, o kterých dokumentace mlčela, například dary firmy.

Myšlenku evidovat i neposouzená ustanovení jsme převzali z [příbuzných projektů](../sledovani/techniky.md) (T03).

## Rozhodnutí

1. [Kontrola](../overeni.md#necitovaná-ustanovení) prochází všechna znění předpisů z manifestu a je součástí `just check`.
2. Každý paragraf předpisu, který modelujeme jako celek, má citaci, nebo záznam v
   [evidenci](../../validation/ustanoveni.json) se stavem a důvodem.
3. Záznam o omezení uvádí oddíl [hranic modelu](../hranice-modelu.md) a kontrola ověří, že oddíl paragraf zmiňuje.
   Evidence tak dokumentaci pro uživatele nenahrazuje.
4. U citovaných paragrafů posuzujeme necitovaná místa, která se objevila nebo změnila od roku 2026. Otisk váže posouzení
   na přečtený text.
5. Předpisy, ze kterých potřebujeme jen vyjmenovaná ustanovení, mají jeden společný důvod.

## Zamítnuté alternativy

Posuzovat každý necitovaný odstavec a bod by znamenalo tisíce záznamů, které by nikdo nečetl. Změny před rokem 2026
by přidaly stovky nálezů hlavně z velké novely zákona o DPH k roku 2025. Přednost mají znění, podle kterých se teprve
počítá. Automatické zařazení podle nadpisu paragrafu by evidenci naplnilo, ale nikdo by při něm text nečetl.

## Dopady

Nové znění předpisu přinese nálezy, dokud je někdo neposoudí. Kontrola ověří, že posouzení existuje, za jeho správnost
odpovídá autor. Nepozná pravidlo, které přibylo do paragrafu bez citace, ani neúplnou citaci uvnitř starého textu.
