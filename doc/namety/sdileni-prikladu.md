# Jak ukázat daňový problém bez vlastních údajů

[Náměty a rešerše](README.md) · 26. 12. 2026

## Motivace

Investorovi po prodeji akcií za vyšší cenu zbývá méně peněz. Chce se na výsledek zeptat ve veřejné diskusi.
Jeho scénář obsahuje příjmy rodiny, názvy souborů od banky a poznámky pro účetní. Když je začne mazat,
překvapivý výsledek zmizí. A i ze souboru bez jména by ho někdo mohl poznat podle kombinace částek a dat.

**Chci předat krátký smyšlený příběh, na kterém druhý člověk uvidí stejný problém a dokáže ho sám přepočítat.**
Původní zadání i spojení mezi oběma případy si chci ponechat u sebe.

## Návrh

1. **Popsat, co má zůstat.** Uživatel vybere dvě varianty a řádky, které ho překvapily. Zde se má při vyšší
   prodejní ceně změnit osvobození, vzrůst dílčí základ a daň má stoupnout o víc než cena. Přesná částka
   ani přesná vzdálenost od hranice nejsou pro tuto otázku důležité.
2. **Najít potřebné okolnosti.** Místně vyzkoušet vynechání celých skupin údajů, například úroků nebo dětí.
   Po každém kroku ověřit [úplnost pro vybranou otázku](../scenare.md#stačí-údaje-pro-moji-otázku)
   a všechny požadované vztahy mezi výsledky. Chybný nebo neúplný vstup se za shodu nepočítá.
3. **Vytvořit nový scénář.** Pro potřebné okolnosti vybrat kulaté částky z veřejné sady příkladů nebo je
   odvodit od hranic modelu. Použít nové názvy, vlastní stručný popis předpokladů a jediný soubor.
   Každý návrh znovu spočítat a porovnat i důvod změny. Stejný pokles z jiného důvodu by otázku zkreslil.
4. **Ukázat celý soubor ke kontrole.** Příjemce musí umět zopakovat výsledek bez přístupu k původní složce.
   Nástroj by nic neodesílal. Pokud je podmínka příliš specifická a nelze ji bezpečně zobecnit,
   může uživatel zůstat u soukromé konzultace.

## Co jsme vyzkoušeli

Vycházeli jsme z veřejného [příkladu domácnosti](../../examples/scenare/domacnost.md).
I výchozí data jsou smyšlená. Mezi dvěma nabídkami se vždy mění jen cena prodeje.

Vypustili jsme děti, hypotéku i společné podklady. Nové prodejní ceny jsme zvolili tisíc korun na každou stranu
od [hranice osvobození](../otazky.md#2-co-se-počítá-do-limitu-100-000-kč-u-cenných-papírů-a-kryptoaktiv--4-odst-1-písm-t-a-zj)
a pro obě nabídky jsme použili novou pořizovací cenu. Zkusili jsme dvě výše mzdy.

| Roční mzda | Dílčí základ § 10 při nižší a vyšší ceně | Daň při nižší ceně | Daň při vyšší ceně |
| ---: | ---: | ---: | ---: |
| 0 Kč | 0 Kč → 31 000 Kč | 0 Kč | 0 Kč |
| 300 000 Kč | 0 Kč → 31 000 Kč | 14 160 Kč | 18 810 Kč |

Bez mzdy sleva na poplatníka pokryla celou daň. Na samotnou otázku osvobození by takový příklad stačil.
Pro otázku investora jsme ponechali smyšlenou mzdu. Prodejní cena vzrostla o 2 000 Kč a roční daň o **4 650 Kč**.
Přírůstek daně převýšil přírůstek ceny o **2 650 Kč**.

### Příklad k předání

Prodávám soukromé akcie. Je to můj jediný prodej za rok 2026 a nesplňuji časový test.
Proč mi při vyšší nabídce zůstane po dani méně?

<!-- overit -->
```alenka
verze 1
rok 2026
varianta "Nižší cena"
    zamestnani = 300 000 Kč
    ostatni.cpPrijmy = 99 000 Kč
    ostatni.cpNaklady = 70 000 Kč

varianta "Vyšší cena" z "Nižší cena"
    ostatni.cpPrijmy = 101 000 Kč
```

Tento soubor lze rovnou spustit příkazem
`./alenka porovnej doc/namety/sdileni-prikladu.md --ucel dan --striktni`.
[Kontrola příkladu](../../tests/test_docs.py) porovnává osvobození, dílčí základ i změnu daně.
Z roční mzdy samotné nelze určit celý čistý příjem zaměstnance.

## Co zůstává soukromé

Podle [pravidel pro soukromé podklady](../rozhodnuti/0002-2026-12-09-soukrome-podklady.md)
zůstávají skutečná data mimo repozitář. Příprava by měla proběhnout místně v soukromé složce.
Do nového souboru by se nepřenášela původní próza, jména, cesty, zdroje, přílohy ani historie změn.
[Zpráva v HTML](../nastroje.md#zpráva-o-variantách) obsahuje i zavřené oddíly a
[snímek](../podklady.md#snímek-výpočtu) uchovává rozbalené vstupy.

Výpočet ověří zachování vybraného jevu. **Anonymitu nezaručí.** I samotné téma, rok nebo vzácná kombinace
okolností mohou někoho prozradit. Zde jsme nový příklad sestavili ručně. Riziko rozpoznání člověka jsme neměřili.

## Otevřené otázky

- Kdy potřebuje příjemce vidět i přesný rozdíl, například při hledání chyby v zaokrouhlení?
- Jak odhalit případ, kdy jev nastává při jediné částce a z popisu ji lze dopočítat?
- Najde druhý člověk ve zkráceném příkladu stejnou příčinu jako ve výchozím? To lze zkusit naslepo
  na dvojicích syntetických scénářů včetně [případů s více možnými vysvětleními](pricina-rozdilu.md).
