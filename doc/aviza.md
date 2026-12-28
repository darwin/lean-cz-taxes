# Dopad sněmovního tisku na konkrétní variantu

[Dokumentace](README.md) · [Vývoj](vyvoj.md) · [Ověření](overeni.md) · [Příbuzné projekty](pribuzne-projekty.md)

Nástroj `tools/proposals.py` přepočte stejné poplatníky ve stejném roce podle dvou znění. Každý řádek standardního
výstupu je jeden JSON pro variantu, u které se změnila alespoň jedna peněžní částka. Obsahuje číslo tisku a verzi, odkaz
na zdroj, ustanovení, původní a novou částku a rozdíl v Kč. Když se nezmění odvody, platby ani to, kolik zbude,
žádný řádek pro variantu nevznikne.

## Zpětné ověření

Příklad se spouští z kořene repozitáře.

```sh
./alenka sestav
python3 tools/proposals.py examples/varianty.json --zpetne --tisk 10/11
```

Tisk 11 v 10. volebním období byl vyhlášen jako zákon č. 90/2026 Sb. Pro roční minimum hlavní OSVČ za rok 2026 se
použije 35 % průměrné mzdy. Původní úprava počítala se 40 %. Přechodná ustanovení řeší roční pojistné a také zálohy
zaplacené před účinností. [Tisk 11 ve Sbírce](https://public.psp.cz/sqw/text/sbirka.sqw?O=10&T=11) · [ČSSZ ke změně pojistného](https://www.cssz.gov.cz/web/cz/-/informace-pro-osvc-o-zmene-pojistneho-na-duchodove-pojisteni-od-1-7-2026)

V přiložených jedenácti variantách přijdou dvě avíza. V prvním pásmu klesne roční důchodové pojistné ze 78 932 na 69 064
Kč. Ve variantě s neúspěšným paušálním režimem a hlavní činností klesne z 68 633 na 60 056 Kč. V obou případech se úhrn
předepsaných paušálních záloh sníží o 9 864 Kč. U ostatních devíti variant zůstávají sledované částky stejné.
[Vstupní varianty](../examples/varianty.json) · [Porovnávaná znění](../examples/navrhy/tisk-11.json)

## Projednávané návrhy

```sh
python3 tools/proposals.py /cesta/profily.json --navrhy /cesta/predlohy --zive --od 2026-12-01
```

Veřejnému API předá nástroj pouze číslo sledovaného zákona a případné datum poslední změny. Vyhledává tisky k zákonům č.
586/1992, 589/1992, 592/1992 a 155/1995 Sb. Obsah profilu zpracuje místně. Pro opakování nad stejnými událostmi použijte
`--udalosti odpoved.json` s polem `tisky`. Bez obou přepínačů se přepočtou místní předlohy pro rok ze vstupu. Výběr lze
zúžit pomocí `--tisk` a `--verze`. [Popis API a jeho filtrů](https://cosepece.cz/data-a-api)

Soubor jedné předlohy nese volební `obdobi`, číslo `tisk`, identifikátor `verze`, dotčený `rok`, `stav` (`navrh`,
případně `zpetne`) a `zdroj` pro kontrolu znění. Pro živé sledování se do `overenoK` zapisuje čas posledního prověřeného
kroku ve formátu API, například `2026-12-01 15:25:27`. Upozornění na neznámý tisk nebo novější neprověřený krok jde na
standardní chybový výstup. Nový tisk vyžaduje překlad ustanovení do výpočtu. [Vzor místní předlohy](../examples/navrhy/tisk-11.json)

Každá položka `zmeny` určuje `zakon`, čitelné `ustanoveni` a navržený `text`. U číselné změny přidejte cestu `uzel`,
úplné jméno citované číselné `deklarace` a přesné hodnoty `pred` a `po` jako řetězce. Nástroj ověří zákon, ustanovení a
hodnotu na vyhlášené straně. V dočasném prostředí Leanu sestaví výpočet s upravenými parametry. Částka u každého
ustanovení vyjadřuje jeho dodatečný dopad při změnách v pořadí uvedeném v souboru. Normativní citace vyhlášeného modelu
dál ověřuje `just check`.

Mění-li se podmínky výpočtu nebo jeho struktura, předejte cestu k místně sestavenému upravenému `alenka-model` volbou
`--model-navrhu <cesta>` společně s `--tisk`. Při zpětném ověření přijímá `--zpetne --model-pred <cesta>` sestavení se
staršími pravidly. Obě sestavení musí přijímat stejné profily a vracet srovnatelné částky přes `--data`. V tomto režimu
uvádí výstup dopad společně za uvedená ustanovení.

## Které věty by přestaly platit

Dopad na několik profilů neřekne, co návrh změní obecně. Volba `--vety` proto místo profilů projde
[věty modelu](overeni.md#věty), které na změněných hodnotách stojí.

```sh
python3 tools/proposals.py --vety --zpetne --tisk 10/11
```

- **Neplatí.** Existuje vstup, pro který tvrzení s novou hodnotou neplatí. U příkladů s konkrétními částkami o tom
  rozhodne výpočet v Leanu, u obecných vět nalezený protipříklad.
- **Nevíme.** Původní důkaz už neprojde a protipříklad se nenašel. Víc vzorků nastaví volba `--vzorku`.
- **Platí dál.** Jádro Leanu větu s novou hodnotou znovu dokázalo.

U tisku 11 se zkouší hodnoty před změnou. Neplatí s nimi například částky pásem paušálního režimu za rok 2026,
růst pojistného s příjmem platí dál. Hodnota, která v modelu nemá uvedený rok, se změní ve všech letech.
Změnu podmínek nebo postupu výpočtu takto zkoušet nejde.
