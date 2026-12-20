# Pět otázek nad vlastními čísly

Každý příklad otevřete bez účtu a bez odesílání dat. Po [sestavení](rychly-start.md#instalace)
spusťte příkaz z kořene projektu a otevřete vzniklý soubor v prohlížeči. Soubor obsahuje i podklady.
Příkazy počítají s volným názvem v domovském adresáři.

## OSVČ · Kolik mi zbude se skutečnými výdaji?

V [plánu živnostníka](../examples/scenare/osvc.md) vyberte řádek **Skutečné výdaje** a ve vlastním porovnání
**Výdajový paušál**. Změnu čistého toku uvidíte po jednotlivých odvodech.
Tlačítko **Tisk pro konzultaci** připraví stručný přehled pro vybranou dvojici.

```bash
./cz-tax report examples/scenare/osvc.md --html --out ~/osvc.html
```

![Výchozí pohled na tři varianty OSVČ a rozklad rozdílu](obrazky/zprava.png)

## Rodina · Kdo má uplatnit dítě?

[Jan a Eva](../examples/scenare/dite.md) se rozhodují společně. Porovnejte daň domácnosti,
když Klárku uplatní každý z rodičů. Potom vyberte obě možnosti při vyšší mzdě Evy.

```bash
./cz-tax report examples/scenare/dite.md --subjekt rodina --ucel dan --html --out ~/rodina.html
```

![Daň domácnosti a volba základu pro porovnání](obrazky/rodina.png)

## Společník · Co z výplaty firmy doputuje ke mně?

V [plánu dvou firem](../examples/scenare/spolecnik.md) nastavte `atelier.vyplataZisku` na 500 000 Kč.
U Jana porovnejte hrubý podíl, srážku a příjem na účet. U firmy zkontrolujte zůstatek po výplatě.

```bash
./cz-tax report examples/scenare/spolecnik.md --pruzkum "Výplaty" --html --out ~/spolecnik.html
```

![Výplaty ve dvou firmách a příjem společníka](obrazky/spolecnik.png)

## Investor · Záleží na zaokrouhlení zahraniční daně?

[Dividenda ze státu A](../examples/scenare/zapocet.md) má srážku 1 000,40 Kč.
Projděte [výklady](vystup.md#jak-číst-porovnání-výkladů) se mzdou a bez ní.
Volba `--obe-korekce` ukáže zvlášť vliv formuláře.

```bash
./cz-tax report examples/scenare/zapocet.md --vyklady --obe-korekce --ucel dan --html --out ~/investor.html
```

![Srovnání výkladů zápočtu a formulářových korekcí](obrazky/investor.png)

## Přiznání · Odkud pochází částka na řádku?

Otevřete [uzavřený rok](../examples/denik/2026/plan.md). Z řádku 37 přejděte na přílohu č. 1 a rozklikněte
příjmy. Uvidíte zdroj v plánu i částku ke zkopírování. [Průvodce EPO](epo.md) slouží k přípravě a kontrole.
Podání zůstává na vás.

```bash
./cz-tax epo guide examples/denik/2026/plan.md --varianta "Skutečnost" --html --out ~/priznani.html
```

![Pracovní přiznání s vazbami na řádky příloh](obrazky/priznani.png)
