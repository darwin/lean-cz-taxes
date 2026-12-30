# Jak může 40 haléřů rozhodnout o 17 948 Kč?

[Dokumentace](README.md) · [Jak číst výsledky](vystup.md) · [Hranice modelu](hranice-modelu.md) · [Ověření](overeni.md) · [Výkladové otázky](otazky.md)

Živnostník v roce 2025 utržil 279 339 Kč. Činnost byla vedlejší po všech dvanáct měsíců,
k důchodovému pojištění se dobrovolně nepřihlásil. Uplatňuje výdaje ve výši 60 %.
Podle toho, kdy zaokrouhlíme výdaje na celé koruny, vyjde v modelu důchodové pojistné buď **0 Kč**,
nebo **17 948 Kč**.

## Zkuste to přímo s tímto článkem

Tento soubor je zároveň spustitelný [scénář](scenare.md). Sledujeme pouze dopad na důchodové
pojistné OSVČ. Nezadáváme měsíce pro zdravotní pojistné ani údaje pro peněžní tok.

```alenka
verze 1
rok 2025
varianta "Celoroční vedlejší živnost"
    osvc.zivnost = 279 339 Kč
    osvc.vydaje = "pausal"
    pojistne.duchodoveVedlejsiMesicu = 12
```

Po [sestavení](rychly-start.md#instalace) spusťte z kořene projektu následující příkaz.

<!-- overit -->
```bash
./alenka spocitej doc/halere.md --ucel duchodove --striktni --plain
```

Volba `--plain` vypíše nad tabulkou původní a upravené částky. Korekce `formular.vydaje-7` se týká výdajů
na řádku 102 přílohy č. 1. Sledujte změny až k poslednímu řádku pojistného.

| Krok | Čistý model | Po korekci podle EPO |
| --- | ---: | ---: |
| Výdaje z živnosti | 167 603,40 Kč | 167 603 Kč |
| Příjem po odečtení výdajů | 111 735,60 Kč | 111 736 Kč |
| Dosažena rozhodná částka 111 736 Kč? | Ne | Ano |
| Vyměřovací základ pro důchodové pojistné | 0 Kč | 61 464 Kč |
| Důchodové pojistné OSVČ | 0 Kč | 17 948 Kč |

## Kde přesně nastane skok

1. **Výdaje.** [Čistý výpočet](../model/CzLaw/Zdp/Dpfo/TaxBase.lean) odečte od příjmů přesných 60 %.
   Funkce `partial7` tak vrátí základ o 40 haléřů nižší, než je rozhodná částka.
2. **Formulář.** V [záznamu EPO](../validation/formulare/dpfdp7-prilohy.json) vyhledejte `279339`
   pro rok 2025. Na řádku 102 vidíme 167 603 Kč, na řádku 104 už 111 736 Kč.
   [CzFixes](../model/CzFixes/Formulare/Zdp/Dpfo.lean) upraví výdaje ještě před výpočtem základu.
3. **Účast.** V [modelu pojištění](../model/CzLaw/SocialniPojistne/Osvc/Model.lean) porovná funkce
   `participates` základ s `decisiveAmount`. Rovnost stačí. Vstup do pojištění zapojí i minimální
   vyměřovací základ. Ustanovení § 10 zákona č. 155/1995 Sb. najdete
   [u citací této funkce](../model/CzLaw/SocialniPojistne/Osvc/Quotes.lean).

EPO v tomto záznamu dokládá výdaje a daňový základ. Částku pojistného dopočítal model.
[Věta `secondary_threshold_2025`](../model/CzFixes/Formulare/Zdp/Dpfo/Theorems.lean) dokazuje obě dvojice
základů a pojistného pro tento vstup. Zbývající [otázkou výkladu](otazky/otazka_dpfo_halere.md#výdaje-procentem-a-dopad-na-pojistné) je, jaké zaokrouhlení
má oporu v předpisu. Samotné chování formuláře ji nerozhoduje.

## Jak si údaje dohledat

<!-- overit -->
```bash
./alenka spocitej doc/halere.md --json
```

V první variantě najdete `korekce` s oběma hodnotami a odkazem na doklad.
K jednotlivým řádkům vedou [pravidla a citace](vystup.md#doklad-v-json). Pro vlastní pokus
si uložte kopii článku mimo repo a vložte za `rok 2025` řádek `korekce = "zadne"`.
Po spuštění `spocitej` s cestou ke kopii uvidíte výsledek čistého modelu. Řádky výpočtu vypíše `spocitej --detail`.

[Stejná hranice v letech 2020 až 2026](vysledky.md#čistý-výpočet-a-výpočet-podle-formuláře) ·
[Jak ověřujeme formuláře](overeni.md#ověření-formulářových-korekcí) · [Dokumentace](README.md)
