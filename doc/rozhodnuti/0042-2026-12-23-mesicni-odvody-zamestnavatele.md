# Rozhodnutí 0042 – Měsíční odvody zaměstnavatele

Datum: 2026-12-23 · Stav: přijato

## Kontext

Propojená firma znala roční náklad na mzdy a jeho měsíční rozpad, ne však jednotlivé platby. Ty mají různá pravidla
zaokrouhlení, příjemce i splatnost: sociální pojistné firmy vychází z úhrnu základů, zdravotní se počítá za
zaměstnance a dělí podle pojišťoven, zálohy snižuje vyplacený bonus.

## Rozhodnutí

1. Rozpis se zapíná polem `rozpisOdvodu` u firmy. Bez něj je výstup stejný jako dřív a pojišťovnu není třeba znát.
2. Zdravotní pojišťovna patří osobě a může se změnit po měsících. Chybějící pojišťovna je chyba, platbu bez příjemce
   nevykazujeme.
3. Platba i úhrada se označují měsícem mzdy, za který se odvádějí. Den nese jen `splatnost`.
4. Porovnávají se jen zapsané úhrady. Chybějící záznam neznamená, že firma neplatila.
5. Složky sociálního pojistného jsou přesné zlomky a zaokrouhlení tvoří samostatnou položku. Věty `shares_total`
   a `rounding_nonneg` dokládají, že se jejich součet rovná pojistnému a že při zaokrouhlení nahoru není
   vyrovnání záporné.
6. Nepokrytý bonus se převádí do dalších měsíců roku. Věta `advance_payments_total` dokládá, že se přitom nic neztratí.
7. Děti v měsíční záloze zapíná `detiUPlatce`. Výchozí stav se nemění, protože by jinak dosavadní plány dostaly jiné
   zálohy.
8. Splatnosti sdílí příkaz `terminy` a propojená firma ve společném modulu.

## Zamítnuté alternativy

- Rozpis u každé firmy se mzdou by rozšířil dosavadní výstupy a vynutil pojišťovnu i tam, kde stačí roční náklad.
- Samostatný příkaz pro mzdovou účtárnu by zdvojil zadání mezd, slev a prohlášení, které už propojený plán má.
- Zaokrouhlené složky pojistného by se se skutečnou platbou nesešly.

## Dopady

[Návod](../propojene-scenare.md#měsíční-odvody-firmy) popisuje vstup a výstup, [hranice modelu](../hranice-modelu.md#propojené-roční-plány)
předpoklady. Lhůty záloh a srážek porovnáváme s daňovým kalendářem Finanční správy za roky 2024 až 2027.
