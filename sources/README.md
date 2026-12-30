# Zdrojová znění předpisů

[Dokumentace](../doc/README.md) · [Pravidla v Leanu](../model/CzLaw/README.md) · [Kontrola citací](../doc/vyvoj.md#platnost-citací) · [Nástroje](../tools/README.md)

[Adresář `esbirka/`](esbirka/) obsahuje výběr z otevřených dat e-Sbírky. Pro výpočet
a běžnou kontrolu vystačíte s přiloženými soubory. Příkazy níže spouštějte z kořene projektu.

## Jak dohledat ustanovení

Například pro § 16 zákona o daních z příjmů otevřete [text znění](esbirka/sb-1992-586/2026-08-01.md)
nebo vyberte celý paragraf včetně odstavců ze [stejnojmenného JSONL](esbirka/sb-1992-586/2026-08-01.jsonl).

```bash
python3 -BEs tools/law_show.py sources/esbirka/sb-1992-586/2026-08-01.jsonl norma/cast_1/par_16
```

Každý řádek JSONL nese cestu uzlu, jeho typ a text. Cestu najdete i u textu v Markdownu.
Úryvky pro jednotlivá pravidla jsou u příslušného tématu v Leanu, například v
[Quotes.lean pro DPFO](../model/CzLaw/Zdp/Dpfo/Quotes.lean). [Historie vybraných odstavců](esbirka/bonus-history.json)
slouží k [samostatné kontrole odkazu na zrušený strop](../tools/findings.py).

Pro lhůtu dosud neuplatněného odpočtu z roku 2024 slouží [tehdejší § 73](esbirka/sb-2004-235/2024-01-01.md#-73)
a [čl. II bod 1 novely č. 461/2024 Sb.](esbirka/sb-2024-461/2025-01-01.md). Stejná znění dokládají také
[registraci, přiznání a opravy v roce 2024](../doc/dph.md#obrat-v-letech-2020-až-2024).

## Jak ověřit původ a úplnost

[Manifest](manifest.json) spojuje původní vydání s tím, co model používá.

| Položka | Co dohledám |
| --- | --- |
| `release`, `exports` | Vydání a pro každý ze tří komprimovaných exportů adresu, velikost v bajtech a SHA-256 |
| `versions` | Identifikátor ELI znění, počátek účinnosti a očekávaný počet fragmentů |
| `periods` | Období modelu a předpisy, u kterých musí být pokryty i změny v průběhu období |
| `bonusHistory` | Rozsah a cesty sledovaných odstavců pro historickou kontrolu |
| `files` | Otisky SHA-256 souborů pod `esbirka/` |

Rychlou kontrolu úplnosti a otisků bez sítě spustíte příkazem `python3 -BEs tools/source_manifest.py verify`. Každé
znění musí mít právě soubory JSONL a Markdown. Ruční úprava textu, chybějící ani přebytečný soubor proto kontrolou
neprojde. Příkaz `just check` navíc porovná období s modelem a zkontroluje citace a číselné hodnoty proti textům.

### Novely, které ve zněních ještě nejsou

E-Sbírka připravuje úplná znění až po vyhlášení novely. [Přiložené vydání](manifest.json) proto neobsahuje změny ze dvou
zákonů účinných od 1. 1. 2027. Model žádné z dotčených ustanovení nepoužívá.

- [Zákon č. 273/2026 Sb.](https://www.psp.cz/sqw/sbirka.sqw?cz=273&r=2026) mění § 3c zákona č. 592/1992 Sb.,
  tedy vyměřovací základ pojistného hrazeného státem.
- [Zákon č. 271/2026 Sb.](https://www.psp.cz/sqw/sbirka.sqw?cz=271&r=2026) mění v občanském zákoníku pravidla
  o informacích pro spotřebitele a o vadném plnění.

## Jak znění znovu sestavit

1. Pro dávku uvedenou v manifestu spusťte `just fetch`. Stáhne a ověří archivy (asi 1,8 GB)
   v `.tmp/esel/.bulk/`. Adresy vydavatele se průběžně aktualizují. Pokud otisk nesouhlasí,
   použijte archiv stejného vydání s odpovídajícím SHA-256.
2. `just sources` zkontroluje vstupy, spojí uzly znění z exportu 003 s texty z 004 a pro
   nedatované ELI ověří účinnost v metadatech 006. Po sestavení **nahradí celý adresář**
   `sources/esbirka/` a zapíše otisky do manifestu. Pro vlastní umístění archivů použijte
   `just bulk=/cesta/k/davce sources`.
3. Projděte změny v `sources/` a spusťte `just check`. Při rozšíření modelu se řiďte postupem pro
   [další období](../doc/vyvoj.md#jak-přidat-zdaňovací-období) nebo [nový předpis](../doc/vyvoj.md#jak-přidat-další-předpis).

Chcete-li pouze porovnat nezávisle sestavenou sadu se stávajícími otisky, použijte
`python3 -BEs tools/source_manifest.py verify --out <adresář>`.
[Podrobnosti výběru znění](../doc/vyvoj.md#zdroj-dat) vysvětlují také souběh více kopií jednoho dokumentu.

## Jak přejít na novější vydání

Vydavatel nabízí ke stažení jen poslední vydání. Dosavadní archivy si proto uschovejte.

1. Stáhněte tři archivy z adres v manifestu do nové složky. Do manifestu zapište datum vydání a u každého archivu
   velikost a SHA-256.
2. Spusťte `just bulk=<složka> sources`. Na chybějící znění nebo jiný počet uzlů upozorní chyba. Manifest podle ní
   opravte a příkaz zopakujte.
3. Porovnejte seznam předpisů v exportu 006 s předchozím vydáním. Čerstvou novelu může e-Sbírka vést jen jako hlavičku
   bez textu. Když mění některý z přiložených předpisů, posuďte její vliv na model a doplňte ji do
   [přehledu výše](#novely-které-ve-zněních-ještě-nejsou).
4. Projděte změny v `sources/` a spusťte `just check`.
