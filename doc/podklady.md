# Soukromé scénáře v průběhu let

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Scénář je záznam rozhodnutí. K číslům si poznamenejte, ke kterému období patří, z čeho pocházejí
a co ještě čeká na potvrzení. Veřejný projekt obsahuje jen syntetické příklady. Vlastní dokumenty
a výsledky mějte mimo jeho adresář. [Co může vidět váš agent](s-agentem.md#první-návštěva)

## Začněte šablonou

Spusťte v terminálu **`./cz-tax init`**. Vyberete situaci a rok, pak potvrdíte nebo změníte
nabídnutou cestu mimo repozitář. Příkaz vytvoří chybějící adresáře a nový soubor s oprávněním
jen pro vás. Existující soubor ani symbolický odkaz nepřepíše. K založení scénáře stačí Python.
Šablony už obsahují [`verze 1`](scenare.md#verze-zápisu). Při přidání dalšího roku měňte `rok`,
číslo verze zápisu zůstává stejné.

| Šablona | Co připravit | Hotový příklad |
| --- | --- | --- |
| [`osvc` · hlavní živnost](../examples/sablony/osvc.md) | Příjmy, daňové výdaje, pohyb peněz, měsíce pojistného | [Tři režimy](../examples/scenare/osvc.md) |
| [`zamestnani` · mzda a zálohy](../examples/sablony/zamestnani.md) | Roční hrubá mzda a sražené zálohy z potvrzení | [Doplatek a přeplatek](vystup.md#jak-vznikl-doplatek) |
| [`vedlejsi` · živnost při zaměstnání](../examples/sablony/vedlejsi.md) | Roční mzda, tržby, měsíce činnosti a minima | [Vedlejší činnost v čase](../examples/scenare/roky.md) |
| [`domacnost` · děti a úroky](../examples/sablony/domacnost.md) | Potvrzení zaměstnavatele a banky, pořadí dětí a podíl na odpočtu | [Dvě ceny prodeje](../examples/scenare/domacnost.md) |
| [`manzele` · dva poplatníci](../examples/sablony/manzele.md) | Příjmy obou rodičů, pořadí dítěte a oprávnění rodiče | [Kdo uplatní dítě](../examples/scenare/dite.md) |
| [`spolecnik` · dvě firmy](../examples/sablony/spolecnik.md) | Mzdy, prohlášení, podíly, výsledky firem a výplaty | [Dvě s.r.o.](../examples/scenare/spolecnik.md) |
| [`roky` · dva navazující roky](../examples/sablony/roky.md) | Uzavřený rok a změny pro další období | [Přenos ztráty](pribehy.md#3-ztráta-z-vedlejší-činnosti-ve-třech-letech) |

### Nejdřív si prohlédněte šablonu

`--list` vypíše dostupné roky pro každou situaci. U šablony `roky` vybíráte první rok dvojice.
Když zadáte šablonu i rok bez cesty, dostanete pouze náhled Markdownu.

<!-- overit -->
```bash
./cz-tax init --list
./cz-tax init --sablona osvc --rok 2026
```

### Uložte vlastní plán

```bash
./cz-tax init --sablona osvc --rok 2026 --out ~/moje-dane/2026/zivnost.md
./cz-tax pending ~/moje-dane/2026/zivnost.md
```

V tomto plánu čeká na doplnění šest údajů. `pending` je ukáže u obou variant, protože
skutečné výdaje dědí údaje z první varianty. Každé místo označené `?` stačí doplnit jednou.
Upravte i výchozí předpoklady v próze. Neznámé údaje nechte označené, známou nulu zapište
jako `0`. Než celou část vynecháte, zkontrolujte [výchozí chování](vstup.md#výchozí-hodnoty).

Po doplnění a [sestavení modelu](rychly-start.md#instalace) ověřte, zda lze porovnat čistý tok.

```bash
./cz-tax check ~/moje-dane/2026/zivnost.md --ucel tok --strict
./cz-tax diff ~/moje-dane/2026/zivnost.md --ucel tok
```

[Když kontrola neprojde](faq.md#řešení-problémů) · [Založení scénáře pro agenta](scenare.md#příkazy)

## Uspořádání podkladů

Jedna možnost pro člověka, který se s agentem vrací každý rok, vypadá takto.

```text
~/moje-dane/
  2025/
    skutecnost.md
  2026/
    podklady/
      rodina.md
      uver.md
    plan.md
    skutecnost.md
  2027/
    plan.md
  vyhled.md
```

- **Začátek roku.** V `2026/plan.md` pojmenujte základ podle data, třeba „Odhad v lednu“.
  Vložte `pouzij "podklady/rodina.md"` před první variantu, pokud vstup platí pro všechny varianty.
- **Další nabídka.** Přidejte variantu odvozenou z dosavadního plánu. Uveďte nové roční součty.
  [Příklad se zakázkou](rychly-start.md#2-uložte-vlastní-kopii) mění dvě pole.
- **Přišlo potvrzení.** Opravte společný podklad pouze tehdy, má-li se změnit všude.
  Chcete-li zachovat původní odhad, přidejte potvrzenou hodnotu do nové varianty
  nebo pořiďte samostatnou kopii podkladu pro skutečnost.
- **Uzavření roku.** Do `skutecnost.md` dejte potvrzené údaje včetně plateb.
  Příkazem `show` ověřte, že žádný odkaz nesměřuje na průběžně měněný plán.
  Pro pozdější přepočet uložte [snímek výpočtu](#snímek-výpočtu) vedle soukromých vstupů.

## Nový rok, nebo pokračování?

| Otázka | Zápis | Co se přenese |
| --- | --- | --- |
| Co by totéž podnikání stálo podle pravidel dvou let? | Dva samostatné soubory s různým `rok` | Jen výslovně sdílené vstupy |
| Jak se použije loňská ztráta při zcela novém zadání? | `roky` a nový `rok 2027` | Použitelné výsledky z předchozích let |
| A když zároveň pokračuje stejná činnost? | `roky` a `rok 2027 z 2026` | Navíc děděné vstupy podle [pravidel přenosu](vstup/roky.md#výpočet-přes-více-let) |

Pro výhled nad několika roky můžete v `vyhled.md` pod hlavičku roku vložit
`pouzij "2026/podklady/rodina.md"`. Podklad pro samostatnou DPFO obsahuje pole a případná další
`pouzij`. Pod [hlavičku roku v propojené řadě](scenare.md#propojená-řada-let) patří `prevezmi`.
Pro celý roční scénář vyberte [variantu příkazem `prevezmi`](scenare.md#převzetí-roční-varianty).
U živého plánu použijte třeba `prevezmi "2026/plan.md" variantu "Se zakázkou"`.
Po uzavření roku můžete v řadě odkazovat na snímek uložený vedle podkladů.
Při sdílení mezi sousedními adresáři zvolte [nejmenší společný kořen](scenare.md#sdílené-podklady-a-odvozené-varianty).

## Snímek výpočtu

Snímek uchová vstup a výsledek i po změně sdíleného podkladu nebo aktualizaci modelu.
**Obsahuje částky v otevřeném textu.** Ukládejte ho mimo repozitář a zacházejte s ním stejně
jako s původním scénářem.

```bash
mkdir -p ~/moje-dane/2026
./cz-tax snapshot examples/scenare/osvc.md --ucel tok --strict --out ~/moje-dane/2026/leden.json
./cz-tax compare ~/moje-dane/2026/leden.json
```

První příkaz `cz-tax` vytvoří nový soubor s přístupem jen pro vlastníka. Existující soubor
nepřepíše. Bez `--out` vypíše celý snímek na standardní výstup. Přijímá i roční nebo víceletý
vstupní JSON. U Markdownu použijte případně [volbu `--root`](scenare.md#sdílené-podklady-a-odvozené-varianty).
Při neúplných údajích pro zvolený účel `snapshot --strict --json` vrátí na chybovém výstupu stejná
pole `chyby` a `kontrola` jako [přísná kontrola](scenare.md#stačí-údaje-pro-moji-otázku). Snímek nevznikne.

Příkaz `compare` s jedním souborem přepočítá původní zadání dnešním sestaveným programem.
Původní Markdown ani Git k tomu nepotřebuje. Po změně zdrojového kódu nejprve spusťte `./cz-tax build`.
Při shodě uvidíte zprávu „Výsledek včetně dokladů se shoduje.“ Rozdílná revize může dát shodný výsledek.

### Co se od ledna změnilo

Pro porovnání dvou uložených stavů připravte nový snímek, například z [plánu s další zakázkou](rychly-start.md).
Dva soubory porovnáte i bez sestaveného modelu.

```bash
./cz-tax snapshot ~/moje-dane/2026/plan.md --ucel tok --out ~/moje-dane/2026/unor.json
./cz-tax compare ~/moje-dane/2026/leden.json ~/moje-dane/2026/unor.json
```

- **Změnila se jen próza?** `podklady` sledují SHA-256 skutečně načtených souborů včetně vnořených
  podkladů. `otiskVstupu` sleduje přeložený JSON, u kterého pořadí klíčů nehraje roli. Při shodném
  překladu změna poznámky výpočet neovlivní. U přepočtu bez původních souborů se jejich otisky neporovnávají.
- **Změnila se částka?** Ve `vstupy` hledejte změněná pole, ve `vysledky` rozdíly částek, plateb,
  řádků, korekcí a použitých deklarací. Výsledky párujeme podle roku a jména. Přejmenování se projeví
  jako odebrání a přidání. Jména včetně spolupracujících osob proto musí být v daném roce jedinečná.
  U řady let sledujte i `prenosy` a doklad každého roku. Pole `prehled` odděluje změny součtů, lhůt,
  předpokladů, čerpání ztrát a poznámek od změn v ročních dokladech.
- **Změnil se i model?** Přepočítejte původní snímek samotný. Tím oddělíte změnu výpočtu od změny
  zadání. Porovnejte `model`, `predpisy`, `pravidla` a `vyklady`. Rozdíl otisků sám o sobě nedokazuje,
  že konkrétní novela změnila částku. U stejného vstupu lze zachytit i pouhou změnu citace.
  V `vety` najdete samostatně změny [vět v dokladu](vystup.md#věty-k-použitým-pravidlům)
  včetně posunu ve zdroji. Starší snímky bez vět lze dál číst.
  Pokud se výsledek liší pouze mimo sledované položky, přesná místa změn najdete v `podrobnosti`.

### Snímek porovnání výkladů

Pro [porovnání výkladů](scenare.md#porovnání-výkladů) můžete uchovat všechny větve i bez uložené
volby v plánu. U zápočtu se uloží také přesné úhrny a seznam výkladů se stejnými částkami.
Následující příkazy předpokládají existující soukromý adresář.

```bash
./cz-tax snapshot examples/scenare/vyklady.md --vyklady --obe-korekce --ucel dan --strict --out ~/moje-dane/vyklady.json
./cz-tax compare ~/moje-dane/vyklady.json --detail
```

Formát `cz-tax.snapshot/views/1` uchová zadání, podklady, [větve a doklady](vystup.md#jak-číst-porovnání-výkladů).
Přepočet funguje bez původních souborů. Při porovnání dvou takových snímků se párují rok, varianta, osoba,
otázka, výklad a režim korekcí. V oddílu „Použité výklady“ uvidíte i změnu revize, vymezení skupiny
nebo původu volby při stejné dani. Přepočet nedostupného výkladu původní doklad nezmění.

V [plánu s firmami](propojene-scenare.md#změní-výklad-výběr-firmy) přidejte k `snapshot --vyklady`
stejný `--pruzkum` a případně `--obe-korekce`. Snímek zahrnuje i firemní výsledky, převody
a [výběr podle cíle](vystup.md#jak-číst-porovnání-výkladů). Změny vítězů najdete v `prehled`.
Při návratu můžete doplnit jen volbu u osoby a původní snímek ověřit bez zdrojových souborů.
Postup ukazuje [rozhovor o výběru firmy](../examples/rozhovory.md#0024--změní-výklad-výběr-firmy).
Do řady let nelze převzít snímek porovnání ani roční variantu se skupinami.

### Co ve snímku zůstane

Formát `cz-tax.snapshot/1` obsahuje přeložené zadání, rozbalené vstupy, zvolený rozsah a roční doklady.
Ukládá relativní jména podkladů a jejich otisky. Při zadání [zdrojů, dat potvrzení nebo odhadů](scenare.md#odhady-a-chybějící-údaje)
obsahuje i `udaje` v pořadí variant nebo let. Příkaz `compare` ukáže změnu původu i při stejné částce.
Z ročního Markdownu lze uložit jedinou variantu pomocí `--varianta "Název"` nebo
[vybrat varianty pomocí `--ready`](scenare.md#výběr-ročních-variant). Původní Markdown, poznámky
a doklady od zaměstnavatele uchovávejte dál samostatně. Snímek neobsahuje binárku starého modelu.

Pro [propojený plán](scenare.md#propojený-plán) se použije `cz-tax.snapshot/linked/1`.
Zachová i vazby mezi ID, výběr subjektů, případný průzkum a převody. I při výběru jediného člověka
jsou ve snímku také podklady ostatních. Příkaz `compare` umí výpočet zopakovat bez původních souborů.
[Propojená řada let](scenare.md#propojená-řada-let) má vlastní schéma `cz-tax.snapshot/linked-years/1`.
Zahrnuje vybraná roční zadání, přenosy i doklady. Při přepočtu nepotřebujete ani vložené snímky.

[Samostatná evidence DPH](dph.md#doklady-z-csv) má schéma `cz-tax.snapshot/vat/1`. Uložte ji příkazem
`./cz-tax snapshot evidence.md --out evidence.json`. Snímek obsahuje i hodnoty načtené z CSV a otisk
každé tabulky. Příkaz `./cz-tax compare evidence.json` je přepočítá bez přístupu k původním souborům.
Snímek vyžaduje samotnou evidenci. Obsahuje-li varianta doplňující údaje pro `--formy`, příkaz
`snapshot` ji odmítne. Pro snímek vyberte samostatnou variantu obsahující jen `dph`. Do řady let lze přes `prevezmi`
převzít DPH jako součást propojeného plánu.

V `model` najdete revizi Gitu a příznak změn sledovaných zdrojů (bez Gitu `null`), verzi Leanu,
samostatné otisky SHA-256 sestaveného `berne-model`, zdrojů a manifestu. V `predpisy` jsou otisky přiložených
souborů JSONL pro znění citovaná v dokladech. Otisk celého snímku pomůže odhalit poškození souboru.
Kdokoli s přístupem k zápisu ho může přepočítat, původ autora tedy nezaručuje.

V [terminálu](scenare.md#výstup-v-terminálu) ukáže `compare` počty změn podle oblasti a rozdíly částek. Volba `--detail` doplní jednotlivá pole a
řádky. Volba `compare --json` vrací rozdíly strojově. Kód `0` znamená dokončené porovnání i při rozdílech. Při
poškozeném snímku nebo neplatném vstupu skončí příkaz s chybou.

## Jak navázat s agentem

V [ukázkové složce jednoho živnostníka](../examples/denik/README.md) stačí při návratu otevřít
`vyhled.md`. Příkaz `pending` zohlední, kterou variantu jste pro každý rok vybrali. Při návratu
k celému plánu se v něm mohou objevit i staré odhady a otázky z dřívějších variant.

```bash
./cz-tax pending examples/denik/vyhled.md --predani
```

Volba `--predani` přidá pro každý vybraný oddíl pole s nejnovějším datem `potvrzeno`.
V JSON je najdete v `oddily[].posledniPotvrzeni` včetně zdroje, souboru a řádku.
Bez výslovného data zůstane seznam prázdný. Datum potvrzení nemusí odpovídat poslední úpravě souboru.
Pro změny vůči dřívějšímu stavu [porovnejte snímky](#co-se-od-ledna-změnilo).
Skutečnost proti plánu ve stejném souboru ukáže `diff`. I bez otazníků prověřte účel pomocí `check --strict`.

> Přečti si `skills/cz-taxes/SKILL.md` a můj plán v `~/moje-dane/2026/plan.md`.
> Potvrzené úroky se změnily. Zachovej lednový odhad, přidej variantu s potvrzenou
> částkou a ukaž rozdíl v roční dani. Pokud chybí podklad, zeptej se mě.

Po změně porovnejte `show` a `diff`. U víceletého výpočtu projděte i poznámky `years`.
[Jak číst výsledky](vystup.md) · [Jazyk scénářů](scenare.md) · [Dokumentace](README.md)
