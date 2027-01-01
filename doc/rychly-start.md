# První vlastní výpočet

<!-- verze -->
> [!WARNING]
> **Vývojová verze 2027.2-dev**
>
> Pro běžnou práci doporučujeme stabilní vydání **2027.1**.
> [Dokumentace 2027.1](https://github.com/darwin/lean-cz-taxes/blob/v2027.1/doc/rychly-start.md) ·
> [Stáhnout zdroje (ZIP)](https://github.com/darwin/lean-cz-taxes/archive/refs/tags/v2027.1.zip)
<!-- /verze -->

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Zjistíte, kolik živnostníkovi zbude ze zakázky za 200 000 Kč navíc. Použijete syntetický
[příklad OSVČ](../examples/scenare/osvc.md). Pokud už máte funkční instalaci, přejděte k
[porovnání variant](#1-porovnejte-tři-varianty). Pro novější verzi pokračujte [aktualizací](#aktualizace).

## Instalace

Připravte si asi 5 GB místa na disku. Při prvním sestavení se stáhne Lean, ve kterém Alenka počítá.
Archiv má asi 650 MB a po rozbalení přes 3 GB. Samotné sestavení pak trvá zhruba jednu až tři minuty.
Při pomalejším připojení proto počítejte hlavně se stahováním, první spuštění může trvat i čtvrt hodiny.

**S agentem** stačí zkopírovat [zadání pro první spuštění](../README.md#s-vlastním-agentem).
Agent může instalaci ověřit na přiložené ukázce ještě předtím, než mu svěříte vlastní údaje.

**V terminálu** použijte následující postup. Alenku sestavíte ze zdrojů přímo na svém počítači.
Potřebujete Python 3.9 nebo novější se standardní knihovnou a nástroj `elan`, který zajistí Lean 4 a Lake.

1. V terminálu spusťte `python3 --version` a `elan --version`. Doplňte jen chybějící nástroje.
   Chcete-li projekt klonovat, ověřte také `git --version` a podle potřeby přidejte k instalaci `git`.
   - **macOS s Homebrew** podporuje `brew install python elan-init`. [Elan v Homebrew](https://formulae.brew.sh/formula/elan-init)
   - **Ubuntu 24.04 a 26.04** podporuje `sudo apt install python3 curl ca-certificates unzip`.
     Pro `elan` spusťte příkaz z [návodu Leanu](https://lean-lang.org/install/manual/)
     `curl https://elan.lean-lang.org/elan-init.sh -sSf | sh` a potvrďte výchozí volbu klávesou Enter.
     V Bashi nebo zsh načtěte prostředí příkazem `source "$HOME/.elan/env"`.
     Pokud vám Ubuntu nabídne `sudo apt install elan`, nepoužívejte ho. Balíček bývá starší.
   - **Windows** potřebují [Ubuntu ve WSL](#windows). Připravte si ho a dál pokračujte podle bodu pro Ubuntu.
2. Otevřete existující složku projektu, nebo si vyberte zdroje.
   - **Stabilní vydání.** V [přehledu vydání](https://github.com/darwin/lean-cz-taxes/releases)
     zvolte poslední stabilní nebo konkrétní požadovanou verzi.
     Stáhněte `Source code (zip)` nebo `Source code (tar.gz)`.
     Rozbalte archiv do prázdné složky a přejděte do adresáře s `README.md`. V terminálu Ubuntu rozbalíte
     ZIP příkazem `unzip název-souboru.zip`. Git k tomu nepotřebujete.
   - **S Gitem.** Výchozí větev `main` sleduje poslední stabilní vydání. Pro průběžný vývoj včetně dosud
     nevydaných změn vyberte na [stránce projektu](https://github.com/darwin/lean-cz-taxes) větev `dev`
     nebo použijte `git clone --branch dev https://github.com/darwin/lean-cz-taxes.git` a `cd lean-cz-taxes`.
3. V kořeni projektu, kde leží soubor `alenka`, spusťte následující příkazy.

```bash
./alenka sestav
./alenka diagnostika
./alenka over examples/scenare/osvc.md
```

Příkaz `sestav` spustí Lake v adresáři [model/](../model/README.md). Při prvním spuštění si `elan`
stáhne verzi Leanu určenou v [model/lean-toolchain](../model/lean-toolchain), pokud ji ještě nemáte.
Lean při překladu ověří i důkazy. [Diagnostika](#kontrola-instalace) ověří sestavení a zkušební výpočet.
Příkaz `./alenka --version` funguje i před sestavením. Ukáže dostupnou revizi Gitu,
[verzi Alenky a začátky otisků zdrojů modelu a programu](nastroje.md#jak-poznat-verzi-modelu).
U rozbaleného archivu je údaj `bez revize Git` v pořádku, i když je složka součástí jiného repozitáře.

U ukázky OSVČ má `over` potvrdit rok 2026 a tři varianty.
První příkaz `verze 1` v souboru určuje [zápis scénáře](scenare.md#verze-zápisu).
Při změně roku nebo přidání varianty jej ponechte beze změny.
[Zobrazení v terminálu](scenare.md#výstup-v-terminálu) můžete upravit volbami `--no-color` nebo `--plain`.
Při dalších úpravách scénáře stačí spouštět `alenka`. Po změně zdrojů Leanu zopakujte `./alenka sestav`.
Příkazy `alenka` před výpočtem ověří sestavení stejně jako `diagnostika`. Při neshodě výpočet zastaví.
Po přímém `lake build` obnovte záznam příkazem `./alenka sestav`. Samotná binárka `alenka-model` tuto kontrolu nedělá.
V terminálu si můžete zapnout [doplňování příkazů](#doplňování-příkazů).

### Windows

Ve Windows běží Alenka v Ubuntu, které si nainstalujete přes WSL. Linux k tomu znát nemusíte. Pro Ubuntu, Lean
a Alenku si připravte asi 7 GB místa. Zatím jsme zkoušeli Windows 11.

1. Klikněte v nabídce Start na PowerShell pravým tlačítkem a zvolte **Spustit jako správce**.
   Zadejte `wsl --install` a po dokončení počítač restartujte.
   [Podrobný návod Microsoftu](https://learn.microsoft.com/en-us/windows/wsl/install)
2. Z nabídky Start otevřete **Ubuntu**. Při prvním spuštění si zvolte jméno a heslo. Heslo se při psaní nezobrazuje.
   Budete ho potřebovat pro příkazy, které začínají `sudo`.
3. V okně Ubuntu pokračujte [instalací](#instalace) podle bodu pro Ubuntu. Patří tam i všechny další příkazy
   z dokumentace, do PowerShellu je nezadávejte.

**Ubuntu se nespustí.** Otevřete Správce úloh a na kartě Výkon vyberte procesor. Pokud je virtualizace zakázaná,
[zapněte ji v nastavení BIOS/UEFI](https://support.microsoft.com/windows/enable-virtualization-on-windows-c5578302-6e43-4b4b-a449-8ced115f58e1).
U procesorů AMD se volba často jmenuje SVM Mode.

**Projekt i vlastní scénáře nechte v domovské složce Ubuntu.** Najdete ji pod zkratkou `~` a okno Ubuntu se v ní otevře.
Z disku Windows, který Ubuntu vidí jako `/mnt/c`, trvá každý výpočet znatelně déle. Neuloží se tam ani omezení, že
soukromé výstupy smí číst jen jejich vlastník. Dokumenty a Plochu navíc může OneDrive posílat do cloudu.

**Soubory z Ubuntu otevřete i ve Windows.** Přejděte do složky, třeba `cd ~/moje-dane`, a zadejte `explorer.exe .`
včetně tečky. Otevře se Průzkumník, ze kterého můžete scénář upravit v Poznámkovém bloku nebo zobrazit
[zprávu HTML](nastroje.md#zpráva-o-variantách) v prohlížeči. Cestu pro Windows vypíše `wslpath -w ~/moje-dane`.

**Soubor stažený ve Windows** předáte Alence cestou, která začíná `/mnt/c/Users/`. Složka Stažené soubory se v ní
jmenuje `Downloads`. Cestu s mezerou uzavřete do uvozovek.

## 1. Porovnejte tři varianty

<!-- overit -->
```bash
./alenka porovnej examples/scenare/osvc.md
```

První srovnání mění způsob uplatnění výdajů. Při stejných tržbách a nákladech vycházejí
skutečné výdaje o **31 896 Kč** lépe. Druhé srovnání předpokládá první pásmo paušálního
režimu už od ledna. [Co jsme o živnostníkovi předpokládali](pribehy.md)

Celé částky zobrazí `./alenka spocitej examples/scenare/osvc.md`.

![Terminál s roční daní, oběma pojistnými, odvody a částkou, která zbude](obrazky/terminal.png)

## 2. Uložte vlastní kopii

Pokračujeme s vyplněnou ukázkou. Pro vlastní údaje můžete kdykoli spustit
[`./alenka zaloz`](podklady.md#začněte-šablonou) a získat scénář s otazníky.

Vytvořte si soukromou složku mimo projekt. Pokud v ní soubor `plan.md` už máte,
vyberte jiné jméno. Příkaz `cp -i` se před přepsáním existujícího souboru zeptá.

```bash
mkdir -p ~/moje-dane/2026
cp -i examples/scenare/osvc.md ~/moje-dane/2026/plan.md
```

V textovém editoru otevřete **novou kopii**. Na konec přidejte celý následující úsek
včetně řádků se třemi zpětnými apostrofy.

<!-- pridat: examples/scenare/osvc.md -->
````markdown
## Co mi zbude z další zakázky?

Zákazník mi letos zaplatí dalších 200 tisíc. Výdaje se nezmění.

```alenka
varianta "Další zakázka" z "Skutečné výdaje"
    osvc.zivnost, tok.prijato += 200 000 Kč
```
````

`+=` zvýší obě pole **o 200 000 Kč** proti variantě „Skutečné výdaje“. Pole `osvc.zivnost` určuje příjmy
pro výpočet daně, `tok.prijato` peníze, které skutečně přišly. Ostatní údaje se převezmou beze změny.
Kdybyste znali rovnou nový roční součet, napíšete `osvc.zivnost = 1 700 000 Kč`.
[Další změny proti základu](scenare.md#změny-proti-základu)

## 3. Ověřte změnu

```bash
./alenka over ~/moje-dane/2026/plan.md --ucel tok --striktni
./alenka porovnej ~/moje-dane/2026/plan.md --ucel tok --striktni
```

Ptáme se, kolik peněz zbude, proto v obou příkazech vybíráme účel `tok`. Volba `--striktni` zastaví
porovnání, když pro něj podklady nestačí. [Jak posoudit spolehlivost výsledku](spolehlivost.md)

Kontrola teď ohlásí čtyři varianty. V posledním řádku tabulky jsou změny v Kč
proti variantě „Skutečné výdaje“. Na úzkém terminálu zůstane z rozdílů vidět jen `Δ zbude`.

<!-- vysledek: zakazka -->
```text
Varianta         Proti variantě   Δ odvody   Δ zbude
────────────────────────────────────────────────────
Skutečné výdaje  Výdajový paušál   −31 896   +31 896
První pásmo      Výdajový paušál   −86 092   +86 092
Další zakázka    Skutečné výdaje   +69 706  +130 294
```

Z dalších 200 000 Kč tedy po zvýšení odvodů o 69 706 Kč zbude **130 294 Kč navíc**.
Pokud se částka liší, ověřte přes `./alenka ukaz ~/moje-dane/2026/plan.md`, odkud se převzaly
příjmy a výdaje. Volba `--detail` zobrazí u `porovnej` změny jednotlivých polí a u `spocitej` mezivýsledky.

## 4. Otevřete výsledek v prohlížeči

Z upraveného plánu vytvořte [zprávu o variantách](nastroje.md#zpráva-o-variantách) ve stejné složce.
Pokud už v ní máte `srovnani.html`, zvolte pro zprávu jiné jméno.

```bash
./alenka zprava ~/moje-dane/2026/plan.md --ucel tok --striktni --html --vystup ~/moje-dane/2026/srovnani.html
```

Ve složce `~/moje-dane/2026` otevřete dvojklikem `srovnani.html`. Vyberte řádek **Další zakázka**.
Nad tabulkou uvidíte stejný rozdíl proti variantě **Skutečné výdaje** jako v terminálu.

## Před podáním přiznání

Zjistěte číslo své verze příkazem `./alenka --version`. V [přehledu vydání](https://github.com/darwin/lean-cz-taxes/releases)
otevřete popis téže verze a zkontrolujte, jestli na jeho konci není upozornění na chybu ve výpočtu. Pokud se vás týká,
postupujte podle něj. Po [aktualizaci](#aktualizace) přepočítejte původní scénář se stejnými vstupy.

## Kontrola instalace

Pro agenty a skripty vrací `./alenka --version --json` objekt `cz-tax.version/1` i před sestavením modelu.
V `verzeAlenky` je celé číslo vydání včetně případné přípony `-dev`. Tehdy je `vyvojova` pravdivé.
Když číslo nelze přečíst, obě pole obsahují `null`. Podle neznámé verze nelze potvrdit stabilní vydání.

Pole `revize` a `pracovniZmeny` popisují stav v Gitu, v rozbaleném archivu jsou `null`.
V `zdroje` a `program` jsou úplné otisky SHA-256 zdrojů modelu a sestaveného programu.
Nedostupný otisk má hodnotu `null`. Samotná přítomnost otisků neověřuje shodu sestavení.

Příkaz `./alenka diagnostika` zkontroluje Python, Lean a Lake, shodu programu se zdroji a zkušební doklad s citacemi.
Nic nestahuje a nečte vaše scénáře. Před prvním sestavením je hlášení o chybějícím modelu v pořádku.
Jestli při spouštění `./alenka` z rozbaleného archivu dostanete hlášení `Permission denied`,
obnovte právo spouštět soubor příkazem `chmod u+x alenka`.

Ve výstupu `./alenka diagnostika --json` je stejný objekt pod `identifikace`. Celkové `ok` znamená, že lze počítat.
Případné upozornění na nástroje pro příští sestavení tomu nebrání. V poli `kontroly` najdete u položky „Lean a Lake“
také `stav`.

| Stav | Jak pokračovat |
| --- | --- |
| `chybi` | Zkontrolujte `command -v lean` a `command -v lake` v terminálu, kde spouštíte Alenku. Doplňte [nástroje nebo jejich cestu](#instalace). |
| `keStazeni` | Spusťte `./alenka sestav` s připojením k internetu. Elan si potřebnou verzi stáhne sám. |
| `pripraveno` | Elan vybral nainstalovanou verzi. Pokud program chybí nebo je zastaralý, spusťte `./alenka sestav`. |
| `jinaVerze` | Sestavení se zastaví. Prověřte proměnnou `ELAN_TOOLCHAIN` a `elan override list`. Zachovejte verzi v [model/lean-toolchain](../model/lean-toolchain). |
| `neovereno` | Výběr verze se nepodařilo zjistit místně. V adresáři `model/` spusťte `lake --version` a porovnejte verzi Leanu se souborem `lean-toolchain`. Tento krok už může vyvolat stažení. |
| `neuplnyProjekt` | Obnovte chybějící nebo nečitelný `model/lean-toolchain` ze stejné revize projektu. |

Pokud Lake skončí chybou, hledejte první chybové hlášení v jeho výpisu. Při přerušeném stahování zkontrolujte
připojení a volné místo na disku. Po opravě zopakujte `./alenka sestav` a `./alenka diagnostika`.

## Aktualizace

> Aktualizuj mi Alenku podle `doc/rychly-start.md`. Zachovej místní změny a soukromé soubory.
> Ověř nové sestavení na ukázce OSVČ a řekni mi, kterou verzi teď používám.

1. Před aktualizací si poznamenejte `./alenka --version` a projděte [změny](../CHANGELOG.md).
   Vlastní scénáře a výstupy mějte [mimo projekt](podklady.md). Chcete-li později porovnat výsledek,
   uložte ještě ve staré verzi [snímek výpočtu](podklady.md#snímek-výpočtu).
2. Vyberte zdroje, se kterými chcete počítat.
   - **Větev v Gitu.** Zkontrolujte `git status --short --branch`. Pro stabilní vydání sledujte na `main`
     větev `origin/main`, pro vývoj na `dev` větev `origin/dev`. Na čisté větvi sledující odpovídající větev
     původního projektu spusťte `git pull --ff-only`. Při místních změnách nebo rozchodu historie se zastavte
     a projděte rozdíly. Pokud máte z doby před rozdělením větví na `main` verzi `2027.2-dev`, původní commit
     najdete na `dev`. Pro stabilní vydání můžete ponechat starou složku stranou a použít archiv.
   - **Konkrétní vydání.** [Stáhněte nový archiv](#instalace) a starou složku ponechte stranou.
     Soubory ze dvou vydání nemíchejte.
3. Zopakujte [sestavení a kontrolu](#instalace) včetně ukázky OSVČ. Přes `./alenka --version` ověřte novou verzi.
   Pokud příkaz selže, pokračujte [kontrolou instalace](#kontrola-instalace).
4. Vlastní scénář můžete ověřit beze změny souboru příkazem `./alenka over ~/moje-dane/2026/plan.md`.
   [Verze zápisu](scenare.md#verze-zápisu) je nezávislá na vydání Alenky. Při hlášení o neslučitelnosti
   nejprve projděte dotčené soubory a dopady převodu. Máte-li snímek, přepočítejte původní zadání
   [bez změny vstupů](podklady.md#stručné-porovnání-pro-agenta).

## Doplňování příkazů

Pro aktuální terminál stačí načíst skript z kořene projektu. Vyberte řádek podle shellu.

| Shell | Příkaz |
| --- | --- |
| fish | `./alenka doplnovani fish \| source` |
| zsh se zapnutým doplňováním (`compinit`) | `source <(./alenka doplnovani zsh)` |
| Bash | `eval "$(./alenka doplnovani bash)"` |

Skript nabízí [české a anglické názvy](prikazy.md).
Po `./alenka spocitej examples/scenare/osvc.md --ucel dop` stiskněte Tab. Shell doplní `doplatek`.
Podobně `./alenka zaloz --sablona zam` doplní název šablony `zamestnani`. Soubory doplňuje shell.

## Další kroky

Pro úplnou [kontrolu projektu](overeni.md) příkazem `just check` potřebují vývojáři navíc Bash,
[just](https://just.systems/man/en/packages.html) a [rumdl](vyvoj.md#kontrola-markdownu).

[Jak číst výsledky](vystup.md) · [Jak psát vlastní scénáře](scenare.md) ·
[Příběh jedné korekce](halere.md) · [Další návody](README.md)
