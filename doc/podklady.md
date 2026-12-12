# Soukromé scénáře v průběhu let

Scénář je záznam rozhodnutí. K číslům si poznamenejte, ke kterému období patří, z čeho pocházejí
a co ještě čeká na potvrzení. Veřejný projekt obsahuje jen syntetické příklady. Vlastní dokumenty
a výsledky mějte mimo jeho adresář. [Co může vidět váš agent](scenare.md#práce-s-agentem)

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
  Chcete-li výsledek zopakovat i po aktualizaci projektu, uchovejte také výstup `compile`,
  roční doklad a označení verze modelu z `git rev-parse HEAD`. Ukládejte je vedle soukromých vstupů.

## Nový rok, nebo pokračování?

| Otázka | Zápis | Co se přenese |
| --- | --- | --- |
| Co by totéž podnikání stálo podle pravidel dvou let? | Dva samostatné soubory s různým `rok` | Jen výslovně sdílené vstupy |
| Jak se použije loňská ztráta při zcela novém zadání? | `roky` a nový `rok 2027` | Použitelné výsledky z předchozích let |
| A když zároveň pokračuje stejná činnost? | `roky` a `rok 2027 z 2026` | Navíc děděné vstupy podle [pravidel přenosu](vstup/roky.md#výpočet-přes-více-let) |

Pro výhled nad několika roky můžete v `vyhled.md` pod hlavičku roku vložit
`pouzij "2026/podklady/rodina.md"`. Podklad smí obsahovat jen přiřazení a další `pouzij`.
Do souboru s řadou let nevkládejte celý roční scénář s jeho hlavičkou.
Při sdílení mezi sousedními adresáři zvolte [nejmenší společný kořen](scenare.md#sdílené-podklady-a-odvozené-varianty).

## Jak navázat s agentem

> Přečti si `skills/cz-taxes/SKILL.md` a můj plán v `~/moje-dane/2026/plan.md`.
> Potvrzené úroky se změnily. Zachovej lednový odhad, přidej variantu s potvrzenou
> částkou a ukaž rozdíl v roční dani. Pokud chybí podklad, zeptej se mě.

Po změně porovnejte `show` a `diff`. U víceletého výpočtu projděte i poznámky `years`.
[Jak číst výsledky](vystup.md) · [Jazyk scénářů](scenare.md) · [Dokumentace](README.md)
