# Soukromé scénáře v průběhu let

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Scénář je záznam rozhodnutí. K číslům si poznamenejte, ke kterému období patří, z čeho pocházejí
a co ještě čeká na potvrzení. Veřejný projekt obsahuje jen syntetické příklady. Vlastní dokumenty
a výsledky mějte mimo jeho adresář. [Co může vidět váš agent](s-agentem.md#první-návštěva)

## Začněte šablonou

Zkopírujte si vybraný soubor a upravte úvodní předpoklady i rok. Každé `?` nahraďte známou
hodnotou. Když se vás celá část netýká, zkontrolujte [výchozí chování](vstup.md#výchozí-hodnoty)
a teprve poté ji vynechte.

| Výchozí situace | Co připravit | Hotový příklad |
| --- | --- | --- |
| [Hlavní živnost](../examples/sablony/osvc.md) | Příjmy, daňové výdaje, pohyb peněz, měsíce pojistného | [Tři režimy](../examples/scenare/osvc.md) |
| [Zaměstnání a vedlejší činnost](../examples/sablony/vedlejsi.md) | Roční mzda, tržby, měsíce činnosti a minima | [Vedlejší činnost v čase](../examples/scenare/roky.md) |
| [Děti a úroky](../examples/sablony/domacnost.md) | Potvrzení zaměstnavatele a banky, pořadí dětí a podíl na odpočtu | [Dvě ceny prodeje](../examples/scenare/domacnost.md) |
| [Navazující roky](../examples/sablony/roky.md) | Uzavřený rok a změny pro další období | [Přenos ztráty](pribehy.md#3-ztráta-z-vedlejší-činnosti-ve-třech-letech) |

```bash
mkdir -p ~/moje-dane/2026
cp -n examples/sablony/osvc.md ~/moje-dane/2026/zivnost.md
./cz-tax check ~/moje-dane/2026/zivnost.md
```

V nové kopii se nejprve ohlásí šest chybějících údajů. To je očekávaný výsledek.
Po doplnění znovu spusťte `check` a pak `diff`. [Když kontrola neprojde](faq.md#řešení-problémů)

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
`pouzij "2026/podklady/rodina.md"`. Podklad smí obsahovat jen přiřazení a další `pouzij`.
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
Původní Markdown ani Git k tomu nepotřebuje. Po změně zdrojového kódu nejprve spusťte `lake build`.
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
  Pokud se výsledek liší pouze mimo sledované položky, přesná místa změn najdete v `podrobnosti`.

### Co ve snímku zůstane

Formát `cz-tax.snapshot/1` obsahuje přeložené zadání, rozbalené vstupy, zvolený rozsah a roční doklady.
Ukládá relativní jména podkladů a jejich otisky. Při zadání [zdrojů, dat potvrzení nebo odhadů](scenare.md#odhady-a-chybějící-údaje)
obsahuje i `udaje` v pořadí variant nebo let. Příkaz `compare` ukáže změnu původu i při stejné částce.
Z ročního Markdownu lze uložit jedinou variantu pomocí `--varianta "Název"` nebo všechny varianty bez
otazníků pomocí `--ready`. Původní Markdown, poznámky a doklady od zaměstnavatele
uchovávejte dál samostatně. Snímek neobsahuje binárku starého modelu.

V `model` najdete revizi Gitu a příznak změn sledovaných zdrojů (bez Gitu `null`), verzi Leanu,
samostatné otisky SHA-256 sestaveného `dpfo`, zdrojů a manifestu. V `predpisy` jsou otisky přiložených
souborů JSONL pro znění citovaná v dokladech. Otisk celého snímku pomůže odhalit poškození souboru.
Kdokoli s přístupem k zápisu ho může přepočítat, původ autora tedy nezaručuje.

V [terminálu](scenare.md#výstup-v-terminálu) ukáže `compare` počty změn podle oblasti a rozdíly částek.
Volba `--detail` doplní jednotlivá pole a řádky. Volba `compare --json` vrací rozdíly strojově. Kód `0` znamená dokončené porovnání i při rozdílech.
Při poškozeném snímku nebo neplatném vstupu skončí příkaz s chybou.

## Jak navázat s agentem

V [ukázkové složce jednoho živnostníka](../examples/denik/README.md) stačí při návratu otevřít
`vyhled.md`. Příkaz `pending` zohlední, kterou variantu jste pro každý rok vybrali. Při návratu
k celému plánu se v něm mohou objevit i staré odhady a otázky z dřívějších variant.

> Přečti si `skills/cz-taxes/SKILL.md` a můj plán v `~/moje-dane/2026/plan.md`.
> Potvrzené úroky se změnily. Zachovej lednový odhad, přidej variantu s potvrzenou
> částkou a ukaž rozdíl v roční dani. Pokud chybí podklad, zeptej se mě.

Po změně porovnejte `show` a `diff`. U víceletého výpočtu projděte i poznámky `years`.
[Jak číst výsledky](vystup.md) · [Jazyk scénářů](scenare.md) · [Dokumentace](README.md)
