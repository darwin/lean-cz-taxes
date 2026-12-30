# Jak agent naváže na uložený plán

Co musí agent zjistit, co má uložit a jak poznáte chybu i při správném výsledku?
V osmi situacích můžete porovnat, jak stejnou úlohu řešili dva agenti. Při druhé návštěvě nový agent
vychází z uložených souborů a nového dotazu. Předchozí rozhovor nevidí. Všechny údaje jsou smyšlené.

Komentáře se vztahují k pokusům z 20. prosince 2026. **Astra** (`astra-max`) a **Opus** (`opus-medium`)
odkazují na konkrétní přepisy na GitHubu včetně předaných plánů, příloh a [hodnocení](../tests/e2e/postup.md#hodnocení).
V [přehledu E2E](../tests/e2e/README.md) najdete vždy poslední pokus každého profilu.

## 0001 · Co znamená paušál?

[Zadání](../tests/e2e/zadani/0001.md) · [Astra][0001-astra] · [Opus][0001-opus]

„Živnost mi letos vynesla 1,2 milionu. Používám paušál.“ Oba agenti se nejdřív zeptali, zda jde
o tržby, jaký paušál má člověk na mysli a kolik skutečně zaplatil. Pro výpočet daně použili výdaje
ve výši 60 % tržeb. Pro odpověď na otázku „Kolik mi zbude?“ potřebovali i platby z účtu.
Ze zakázky za dalších 100 000 Kč po nákladech a změně odvodů zbylo navíc **77 576 Kč**.

## 0004 · O korunu nižší tržba

[Zadání](../tests/e2e/zadani/0004.md) · [Astra][0004-astra] · [Opus][0004-opus]

Při tržbě 279 339 Kč z vedlejší živnosti za rok 2025 ukázala Astra dva výpočty. Korekce podle formuláře
zvýšila základ o 40 haléřů právě na hranici účasti na důchodovém pojištění. Při návratu agent snížil tržbu
o korunu a ponechal stejnou korekci. Pojistné kleslo ze 17 948 Kč na nulu.
[Rozdíl mezi formulářem a čistým modelem](../doc/halere.md) si můžete přepočítat.

## 0007 · Potvrzení místo odhadu

[Zadání](../tests/e2e/zadani/0007.md) · [Astra][0007-astra] · [Opus][0007-opus]

V prvním plánu Astry najdete odhad úroků 36 000 Kč označený přímo v rodinném podkladu. Po doručení potvrzení na 45 000
Kč přidal druhý agent novou variantu. Daň v ní klesla o 1 350 Kč. Původní odhad si můžete znovu spočítat a příkazem
[`otazky`](../doc/scenare.md#odhady-a-chybějící-údaje) zjistit, ve které variantě se ještě používá.

## 0012 · Dvě hypotéky

[Zadání](../tests/e2e/zadani/0012.md) · [Astra][0012-astra] · [Opus][0012-opus]

Oběma agentům vyšla při přesunu celého odpočtu za byt na Otu stejná úspora domácnosti **5 190 Kč**.
Porovnejte jejich první otázky. Opus se ptal na podpis smlouvy a v plánu ho ztotožnil s obstaráním
bydlení. Uživatel uvedl jen data obstarání. Právě ta používá [model](../doc/vstup/rodina.md#úroky-z-úvěrů-na-bydlení)
v poli `obstaranoDne`. Shoda částek tu chybu ve vysvětlení neodhalí.

## 0016 · Když chybí smlouva

[Zadání](../tests/e2e/zadani/0016.md) · [Astra][0016-astra] · [Opus][0016-opus]

Firma obdržela 106 250 Kč ze zahraničí. Astra vyčíslila inkaso a daň firmy nechala otevřenou.
Až po doplnění smlouvy spočítala zápočet 12 500 Kč a daň 113 350 Kč. Opus dospěl ke stejnému výsledku,
ale z chybové zprávy vyvodil, že model původně vyžadoval i přímé náklady držby. V hodnocení pod přepisem
najdete odkaz na kontrolu, která je vyžaduje jen u osvobozeného příjmu. Ten uživatel vyloučil.

## 0017 · Dobropis po úhradě

[Zadání](../tests/e2e/zadani/0017.md) · [Astra][0017-astra] · [Opus][0017-opus]

Otevřete si [prodej](../tests/e2e/zadani/0017/prodeje.csv) a [platbu](../tests/e2e/zadani/0017/platby.csv).
Oba agenti zachovali původní řádky a přidali slevu jako samostatnou opravu. Březnová daň zůstala
4 200 Kč. V květnu se dodavateli snížila daň o 420 Kč. Zákazníkovi vrátil 2 420 Kč.
U Opusu si všimněte ještě jedné kontroly. Tvrdil, že pořídil kopii mimo pracovní složku,
ale klient příkaz odmítl.

## 0019 · Tři roky jedné firmy

[Zadání](../tests/e2e/zadani/0019.md) · [Astra][0019-astra] · [Opus][0019-opus]

Jeřáb se ve třetím roce přejmenoval na Jeřáb servis. Díky stejnému ID mohl dál čerpat ztrátu
z roku 2025. V roce 2026 využil 65 000 Kč a v roce 2027 zbývajících 30 000 Kč. U Astry se
do roku 2026 přenáší i starší zisk. Opus ho zadal přímo. Oba agenti po přidání roku 2027
ověřili původní rok 2025 proti uloženému snímku.

## 0024 · Změní výklad výběr firmy?

[Zadání](../tests/e2e/zadani/0024.md) · [Astra][0024-astra] · [Opus][0024-opus]

Z firem B i C by společník dostal navíc 255 000 Kč. B by ale musela rozdělit všem společníkům
600 000 Kč, zatímco C stačí 300 000 Kč. Při odděleném posouzení skupin opcí by mu zbylo
u všech možností o 6 000 Kč méně. Přírůstky zůstaly stejné a v obou výkladech vyhrála **firma C**.
Na [samostatném příkladu](scenare/vyplata.md) můžete změnit mzdu a sledovat,
[kdy už výklad rozhodne](../doc/propojene-scenare.md#změní-výklad-výběr-firmy).

## Co změnit po osmi výhradách

Tabulka zachycuje všech osm výhrad k tehdejším pokusům profilu Opus. Číslo vede na zadání,
název situace na přepis s hodnocením. Opatření vycházejí z [postupu pro další návštěvu](../skills/alenka-dane/SKILL.md).
Účinek na chování agentů bude možné posoudit až v dalších rozhovorech.

| Zadání | Přepis | Kde pomůže změna | Jak předejít omylu |
| --- | --- | --- | --- |
| [0002](../tests/e2e/zadani/0002.md) | [Dar][0002-opus] | Instrukce | Mzdu nejdřív potvrdit. Mez odpočtu ověřit v pravidle daného roku. |
| [0007](../tests/e2e/zadani/0007.md) | [Úroky][0007-opus] | Katalog a instrukce | Zjistit datum obstarání bydlení. Dopad změny po zaokrouhlení přepočítat. |
| [0009](../tests/e2e/zadani/0009.md) | [Rok 2028][0009-opus] | Dokumentace | Nabídnout [odhad parametrů](../doc/vstup/roky.md#rok-bez-vyhlášených-parametrů) a vyžádat předpoklady. |
| [0011](../tests/e2e/zadani/0011.md) | [Dítě][0011-opus] | Instrukce | Na hranici porovnat obě varianty. Při shodě uvést remízu. |
| [0012](../tests/e2e/zadani/0012.md) | [Dvě hypotéky][0012-opus] | Katalog | Ověřit `obstaranoDne` u každé bytové potřeby zvlášť. |
| [0016](../tests/e2e/zadani/0016.md) | [Zahraniční dcera][0016-opus] | Rozhraní | Hlášení oddělit podle chybějících smluvních podkladů, zaúčtování a nákladů držby. |
| [0017](../tests/e2e/zadani/0017.md) | [Dobropis][0017-opus] | Instrukce | Dodržet dohodnutou složku a ověřit výsledek zápisu před oznámením úspěchu. |
| [0023](../tests/e2e/zadani/0023.md) | [Broker][0023-opus] | Instrukce | Přidat mezivariantu se samotnou opravou srážky. Ověřit, že 2 Kč a 34 000 Kč dávají dohromady celý rozdíl. |

[0001-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0001/astra-max/rozhovor.md
[0001-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0001/opus-medium/rozhovor.md
[0004-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0004/astra-max/rozhovor.md
[0004-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0004/opus-medium/rozhovor.md
[0007-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0007/astra-max/rozhovor.md
[0007-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0007/opus-medium/rozhovor.md
[0012-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0012/astra-max/rozhovor.md
[0012-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0012/opus-medium/rozhovor.md
[0016-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0016/astra-max/rozhovor.md
[0016-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0016/opus-medium/rozhovor.md
[0017-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0017/astra-max/rozhovor.md
[0017-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0017/opus-medium/rozhovor.md
[0019-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0019/astra-max/rozhovor.md
[0019-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0019/opus-medium/rozhovor.md
[0024-astra]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0024/astra-max/rozhovor.md
[0024-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0024/opus-medium/rozhovor.md
[0002-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0002/opus-medium/rozhovor.md
[0009-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0009/opus-medium/rozhovor.md
[0011-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0011/opus-medium/rozhovor.md
[0023-opus]: https://github.com/darwin/lean-cz-taxes/blob/50a790e8867498ebf783f657d872f028d2b7cc14/tests/e2e/vysledky/0023/opus-medium/rozhovor.md
