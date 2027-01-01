# Galerie Alenky

<!-- verze -->
> [!WARNING]
> **Vývojová verze 2027.2-dev**
>
> Pro běžnou práci doporučujeme stabilní vydání **2027.1**.
> [Dokumentace 2027.1](https://github.com/darwin/lean-cz-taxes/blob/v2027.1/doc/galerie.md) ·
> [Stáhnout zdroje (ZIP)](https://github.com/darwin/lean-cz-taxes/archive/refs/tags/v2027.1.zip)
<!-- /verze -->

U každé ze šesti otázek najdete snímek zprávy a příkaz, kterým si ji můžete vytvořit. Všechna data jsou smyšlená.

![Dva řádky přidají skutečné výdaje. Příkaz alenka porovnej ukáže změnu odvodů i kolik zbude navíc.](obrazky/porovnani.svg)

Po [sestavení modelu](rychly-start.md#instalace) spusťte vybraný příkaz z kořene projektu.
V domovském adresáři potřebujete volný název souboru. Vytvořený soubor HTML otevřete v prohlížeči.
Můžete přepínat varianty a procházet podklady i bez připojení k síti.
U vlastních scénářů pamatujte, že [zpráva obsahuje i skryté údaje](nastroje.md#výběr-ke-sdílení).

## OSVČ · Kolik mi zbude se skutečnými výdaji?

V [plánu živnostníka](../examples/scenare/osvc.md) porovnejte **Skutečné výdaje** s **Výdajovým paušálem**.
Přepněte na druhý řádek a sledujte, jak se v grafu obrátí znaménka u daně a obou pojistných.
Tlačítko **Tisk pro konzultaci** připraví stručný přehled pro vybranou dvojici.

```bash
./alenka zprava examples/scenare/osvc.md --varianta "Výdajový paušál" --varianta "Skutečné výdaje" --html --vystup ~/osvc.html
```

![Skutečné výdaje proti výdajovému paušálu a složení částky, která zbude navíc](obrazky/zprava.png)

## Truhlář · Co zvolit, když nevím, jestli přijde zakázka?

V [průzkumu režimů](../examples/scenare/pruzkum.md) zaškrtněte **Nová zakázka** a sledujte, která volba teď vychází
nejlépe. V tabulce porovnejte, kolik nejvýš ztratíte, když se rozhodnete předem.

```bash
./alenka zprava examples/scenare/pruzkum.md --pruzkum "Co mě letos čeká" --html --vystup ~/pruzkum.html
```

![Přepínače okolností a voleb nad tabulkou všech kombinací](obrazky/pruzkum.png)

## Rodina · Kdo má uplatnit dítě?

[Jan a Eva](../examples/scenare/dite.md) se rozhodují společně. Porovnejte daň domácnosti,
když Klárku uplatní každý z rodičů. Potom vyberte obě možnosti při vyšší mzdě Evy.

```bash
./alenka zprava examples/scenare/dite.md --subjekt rodina --ucel dan --html --vystup ~/rodina.html
```

![Daň domácnosti a volba základu pro porovnání](obrazky/rodina.png)

## Společník · Co z výplaty firmy doputuje ke mně?

V [plánu dvou firem](../examples/scenare/spolecnik.md) nastavte `atelier.vyplataZisku` na 500 000 Kč.
U Jana porovnejte hrubý podíl, srážku a příjem na účet. U firmy zkontrolujte zůstatek po výplatě.
Pod přepínači uvidíte, která volba vychází lépe a o kolik.

```bash
./alenka zprava examples/scenare/spolecnik.md --pruzkum "Výplaty" --html --vystup ~/spolecnik.html
```

![Přepínače mezd a výplat ze dvou firem vedle tabulky nejlepších voleb](obrazky/spolecnik.png)

## Investor · Záleží na zaokrouhlení zahraniční daně?

[Dividenda ze státu A](../examples/scenare/zapocet.md) má srážku 1 000,40 Kč.
Projděte [výklady](vystup.md#jak-číst-porovnání-výkladů) se mzdou a bez ní.
Volba `--obe-korekce` ukáže zvlášť vliv formuláře.

```bash
./alenka zprava examples/scenare/zapocet.md --vyklady --obe-korekce --ucel dan --html --vystup ~/investor.html
```

![Srovnání výkladů zápočtu a formulářových korekcí](obrazky/investor.png)

## Přiznání · Odkud pochází částka na řádku?

Otevřete [uzavřený rok](../examples/denik/2026/plan.md). Z řádku 37 přejděte na přílohu č. 1 a rozklikněte
příjmy. Uvidíte zdroj v plánu i částku ke zkopírování. [Průvodce EPO](epo.md) slouží k přípravě a kontrole.
Podání zůstává na vás.

```bash
./alenka epo navod examples/denik/2026/plan.md --varianta "Skutečnost" --html --vystup ~/priznani.html
```

![Pracovní přiznání s vazbami na řádky příloh](obrazky/priznani.png)
