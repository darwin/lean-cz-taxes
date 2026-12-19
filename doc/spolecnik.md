# Společník ve více firmách

[Dokumentace](README.md) · [Vzorový plán](../examples/spolecnik.json) · [Co předpokládáme](hranice-modelu.md#společník-ve-více-firmách)

Kolik mi letos zbude, když si od července zvýším mzdu? Kolik ze staršího zisku
musí každá firma rozdělit, abych dostal stejnou částku? Ve smyšleném příkladu za rok 2026
pracujete pro dvě české s.r.o. V Ateliéru vám náleží 30 % rozdělovaného zisku, v Dílně 50 %.

Stejných 288 kombinací si můžete vyzkoušet také v [Markdownu](propojene-scenare.md#ze-které-firmy-vyplatit-zisk).
Obě cesty používají stejný výpočet v Leanu. V tomto JSON je prohlášení u prvního zaměstnavatele.
V [propojeném plánu](../examples/scenare/spolecnik.md) ho určíte pomocí `prohlaseniU` a můžete přidat živnost.

## Vyzkoušejte první srovnání

Po [sestavení modelu](rychly-start.md#instalace) vytvořte ukázku v novém souboru.

```bash
python3 -B tools/owner.py examples/spolecnik.json --html spolecnik.html
```

Otevřete soubor v prohlížeči. K procházení připravených variant stačí samotné HTML
se zapnutým JavaScriptem, bez připojení k síti. Tlačítko **Porovnat stejný příjem ze dvou firem**
postaví vedle sebe tyto možnosti při stejné mzdě a bez zahraniční dividendy.

| Co se stane | Rozdělí jen Ateliér | Rozdělí jen Dílna |
| --- | ---: | ---: |
| Hrubá výplata všem | 500 000 Kč | 300 000 Kč |
| Váš hrubý podíl | 150 000 Kč | 150 000 Kč |
| Vám po srážce | 127 500 Kč | 127 500 Kč |
| Ostatním před jejich zdaněním | 350 000 Kč | 150 000 Kč |
| Váš čistý příjem včetně mezd za rok | 951 060 Kč | 951 060 Kč |

Pro další pokus zvolte **Obnovit**. Zvyšte mzdu v Ateliéru z 60 000 na 90 000 Kč
od července. Vedle změny osobního příjmu uvidíte změnu nákladu firmy i její daně.
Volba **Porovnávat s touto volbou** nastaví právě zobrazený plán jako základ.
Zkuste přidat zahraniční dividendu a podívat se na změnu roční daně po zápočtu.

Při předávání zpětné vazby stačí čísla variant ze stejné ukázky, očekávaný výsledek
a popis chybějící volby. Není třeba posílat skutečné částky.

## Vlastní plán

Zkopírujte [vstupní JSON](../examples/spolecnik.json) mimo repozitář a upravte nabídku
možností. Po změně zadání vygenerujte nové HTML. **I výsledný soubor obsahuje všechny
vstupy a všechny varianty.** Nástroj původní soubor nepřepíše.

```bash
python3 -B tools/owner.py `/moje-dane/plan.json --html `/moje-dane/porovnani.html
```

`rok` je podporovaný kalendářní rok 2025–2027. V `firmy` uveďte pro každou českou s.r.o.
následující údaje v celých Kč, procenta v celých procentech.

| Pole | Význam |
| --- | --- |
| `nazev` | Jedinečné pojmenování firmy. Stačí přezdívka. |
| `podilNaZisku` | Váš podíl na částce určené k výplatě, od 1 do 100 %. Zadejte skutečný poměr pro výplatu. |
| `vysledekPredMzdou` | Letošní účetní výsledek před daní a před celým nákladem na vaši mzdu. Ostatní mzdy jsou už zahrnuté. |
| `mzdyPoPololeti` | Nabídka dvojic měsíčních hrubých mezd. Například `[60000,90000]` znamená šest měsíců po 60 000 Kč a šest po 90 000 Kč. Nula v dalších firmách znamená pololetí bez pracovního vztahu. |
| `starsiZisk` | Doložená část dřívějšího zisku dostupná pro výplatu letos. |
| `vyplaty` | Nabídka celkových výplat všem společníkům ze staršího zisku včetně případné nuly. Váš hrubý podíl musí vyjít v celých Kč. |

Volitelná `zahranicniDividenda` přidá varianty s jedním příjmem v samostatném základu.
Uveďte stát, hrubý příjem v Kč, skutečně sraženou daň v Kč a doložený smluvní limit
v procentech podle [pravidel vstupu pro zápočet](vstup/prijmy.md#zahraniční-příjmy-a-zápočet).
V příkladu je stát i limit smyšlený. Bez tohoto objektu se volba v HTML nenabízí.

## Jak číst výsledek

Bez `--html` vypíše [nástroj](../tools/owner.py) JSON se `zadani` a `varianty`.
Položky `mzdy` a `vyplaty` jsou indexy od nuly do nabídek v pořadí firem.
Číslo varianty v HTML je pořadí v poli `varianty` od jedné. Změnou vstupního souboru
se pořadí může změnit. Do jednoho přehledu se vejde nejvýše 1 024 kombinací.

1. [Roční model](vstup/prijmy.md#více-vztahů-a-dpč) zpracuje mzdy od všech plátců společně.
   Každé firmě se přiřadí jen náklad jejích výplat včetně pojistného zaměstnavatele.
2. [Daň firmy](dppo.md) se počítá z letošního výsledku po odečtení tohoto nákladu.
   `poDani` měří výsledek běžného roku. `nerozdeleno` měří zbytek zadaného staršího zisku.
   Z těchto částek nelze určit stav bankovního účtu.
3. [Samostatná výplata](plany.md#výplata-ze-sro) určí srážku z vašeho podílu v každé firmě.
   Osobní příjem zahrne čisté tuzemské podíly právě jednou. Příjem ostatních zůstává hrubý.
4. Od hrubých mezd, čistých podílů z ČR a zahraniční dividendy po tamní srážce odečteme
   českou osobní daň po zápočtu, případnou konečnou srážku ze mzdy a pojistné zaměstnance.
   Zálohy ze mzdy se od ročního výsledku podruhé neodečítají.
