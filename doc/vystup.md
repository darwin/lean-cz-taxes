# Jak číst výsledky

Nejdřív si ujasněte, na kterou otázku hledáte odpověď. Každý sloupec roční tabulky patří
jedné variantě nebo jedné osobě při spolupráci. Částky jsou v Kč.

| Otázka | V dokladu hledejte | Jak výsledek číst |
| --- | --- | --- |
| Kolik vyšla daň za celý rok? | `castky.danPoBonusu` | Roční daň po započtení nároku na bonus, před vypořádáním plateb |
| Kolik zbývá doplatit? | `platby.doplatekDane` | Kladná částka je doplatek, záporná přeplatek. Pojistná mají vlastní vypořádání. |
| Kolik zaplatím příště? | `platby.zalohyDalsiObdobi` | Budoucí zálohy jsou oddělené od zaplacených záloh. Zkontrolujte i [lhůtu](nastroje.md#platební-kalendář). |
| Kolik mě stojí daň a pojistné dohromady? | `castky.odvody` | Součet jen těch složek, které v dané variantě model spočítal |
| Kolik mi zbude? | `castky.tokPoOdvodech` | Přijaté peníze minus zaplacené peníze minus vypočtené roční odvody |

## Proč přeplatek nesnižuje roční daň

Tento návod lze přímo spustit. Zaměstnanec má roční hrubou mzdu 600 000 Kč.
Sledujeme jen daň a její vypořádání. Do druhé varianty doplníme údaj z potvrzení zaměstnavatele.

```dane
rok 2026
varianta "Jen mzda"
    zamestnani = 600 000 Kč

varianta "Znám sražené zálohy" z "Jen mzda"
    platbyDane.srazeneZalohy = 60 000 Kč
```

<!-- overit -->
```bash
./cz-tax run doc/vystup.md
./cz-tax diff doc/vystup.md
```

| Ve výstupu | Jen mzda | Znám sražené zálohy |
| --- | ---: | ---: |
| Daň po bonusu | 59 160 Kč | 59 160 Kč |
| Doplatek nebo přeplatek DPFO na řádku 91 | – | −840 Kč |

Na zálohách už zaměstnanec odvedl o 840 Kč více. Proto se ve druhé variantě objeví přeplatek.
Rozdíl ročních odvodů je **0 Kč**. Čistý tok nelze porovnat, protože v obou variantách chybí `tok`.
Roční `zamestnani` navíc neobsahuje podklady k výpočtu pojistného zaměstnance.
Pro ně použijte [měsíční mzdy](vstup/prijmy.md#zaměstnání-a-dohody).

## Kdy zbude víc peněz

[Živnostník](../examples/scenare/osvc.md) v obou variantách získal 1 500 000 Kč a zaplatil 1 000 000 Kč.
Ve variantě se skutečnými výdaji činí odvody 164 124 Kč. Zbývá tedy **335 876 Kč**.
Při výdajovém paušálu se v daňovém výpočtu změní výdaje, ale zaplacený milion pořád patří do `tok.zaplaceno`.

Zkontrolujte, které složky pojistného mají částku. Když porovnáváte různé varianty,
potřebujete stejný rozsah výpočtu. Výsledek přiřazuje odvody k roku, jehož se týkají.
[Platební kalendář](nastroje.md#platební-kalendář) odpoví, kdy budou skutečně splatné.

## Nula, chybějící údaj a pomlčka

| Kde | Zápis | Význam |
| --- | --- | --- |
| Vstup | `0` | Znáte hodnotu a je nulová. Například nula měsíců zdravotního minima stále vyvolá výpočet pojistného OSVČ. |
| Markdown | `?` | Čekáte na údaj. Kontrola vypíše všechna taková místa a výpočet celého dokumentu počká. |
| Vstup | vynechané pole | Může se zdědit, použít [výchozí hodnotu](vstup.md#výchozí-hodnoty) nebo vynechat část výpočtu. |
| Odvozená varianta | `odeber tok` | Odstraní zděděný objekt. V JSON změn tomu odpovídá `"tok": null`. |
| Výstup | pomlčka nebo `null` | Údaj se neuplatní nebo ho nelze určit. V seznamu změn může na jedné straně pole chybět. |
| Výstup | `0` | Vypočtená nula, například nulový rozdíl odvodů výše |

## Od otázky k podkladu

1. `check` ověří zápis a přípustnost vstupů. Správnost částek ověřujete vy.
2. `show` dohledá soubor a řádek každého zadaného pole před případnou korekcí.
3. `diff` porovná změněná pole i výsledky s přímým základem. U samostatných variant použijte `run`.
4. `run --json` přidá doklad. U řady let začněte `years --json` a projděte i `prenosy` a `poznamky`.

<!-- overit -->
```bash
./cz-tax check examples/scenare/domacnost.md
./cz-tax show examples/scenare/domacnost.md
./cz-tax diff examples/scenare/domacnost.md
./cz-tax run examples/scenare/domacnost.md --json
```

U [prodeje cenných papírů](pribehy.md#2-zaměstnání-děti-hypotéka-a-prodej-cenných-papírů)
uvidíte pod `puvod` stejné úroky i děti, ale dvě ceny. V `radky` si všimněte osvobozených příjmů
a dílčího základu § 10. U druhé varianty bude `rozdilProtiZakladu.odvody` roven 7 500.

## Co předat dalšímu programu

| Potřebujete | Příkaz | Co dostanete |
| --- | --- | --- |
| Zadání | `./cz-tax compile scénář.md` | Vstupní JSON, včetně odkazů na základy |
| Původ vstupu | `./cz-tax show scénář.md --json` | Rozbalená pole a jejich zdrojová místa |
| Částky bez citací | `lake exe dpfo --data vstup.json` | Výsledky i rozbalený `vstup` |
| Vysvětlení | `./cz-tax run scénář.md --json` nebo `lake exe dpfo --json vstup.json` | Roční doklad včetně pravidel |
| Čitelný souhrn | `./cz-tax report scénář.md` | Zpráva v Markdownu, s `--html` v HTML |

## Doklad v JSON

Příkaz `lake exe dpfo --json examples/varianty.json` vrátí použitý rok a pro každou variantu částky, řádky, jména použitých deklarací a stálé identifikátory výkladů. Společný slovník `pravidla` obsahuje pro každou uvedenou deklaraci druh, ustanovení, znění, ELI uzlu a doslovný text. Slovník `vyklady` uvádí text komentáře a jeho umístění v kódu. U stejného uzlu použitého ve více letech odkazuje doklad na znění účinné pro daný rok. Přechodná ustanovení si ponechávají vlastní znění.

Kořenové `korekce` uvádí zvolený režim. U každé varianty je `korekce` seznam skutečných změn, při shodě prázdný.
Každá položka má `id`, `radek`, hodnoty `presne` a `podleFormulare`, `duvod`, cestu k záznamu `doklad`,
seznam roků `overenoProObdobi` a příznak `overeno` pro aktuální výpočet. Necelé hodnoty mají tvar
`{"citatel":838017,"jmenovatel":5}`. Částky jsou v Kč, koeficient řádku 324 v procentech. U něj `stat`
a `polozka` odkazují na prvek `zapocetZahranicniDane` s indexem od nuly. Hodnoty popisují vždy jeden krok
po předchozích úpravách. Celý výpočet bez všech úprav získáte volbou `"zadne"`. Pole `omezeniKorekci` zůstává pro kompatibilitu prázdné. Příkaz `lake exe dpfo korekce` vypíše seznam pravidel, záznamů a ověřených období.

Při změně pásma během vypořádání najdete v dokladu částky obou použitých pásem. Například u živnostníka s tržbami 1,6 milionu Kč, který platil zálohy prvního pásma a oznámil druhé pásmo, doklad propojí měsíční zálohy s částkami prvního pásma a roční povinnost s částkami druhého pásma.

V `castky` je daň po bonusu, obě pojistná OSVČ, OBZP, pojistné zaměstnance z měsíčních mezd, součet odvodů a čistý tok při zadaném objektu `tok`. Neuplatněné pole má hodnotu `null`. Paušální režim používá roční částky vypočtené z jeho základů. Objekt `platby` obsahuje měsíční platby a zúčtování podle vyplněných vstupů. V `radky` jsou celé částky čísla, zlomky mají celočíselný `citatel` a `jmenovatel`. Doklad se vypíše na standardní výstup a vzniká lokálně nad zdrojovými soubory repozitáře.

[Zpět do reference](vstup.md) · [Katalog výpočtů](../skills/cz-taxes/references/vypocty.md)
