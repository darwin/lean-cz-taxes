# Zátěžová zkouška návrhu zákona

[Náměty a rešerše](README.md) · 26. 12. 2026

## Motivace

Autor novely chce zvýšit slevu na poplatníka a zároveň horní sazbu daně. Podle jeho propočtů by si zaměstnanci
do určité mzdy neměli pohoršit. V důvodové zprávě ukáže několik typických mezd. Poslanec, redaktor i sám autor
by ale před projednáním potřebovali vědět, zda tvrzení platí v celém uvedeném rozsahu. Který zaměstnanec by
zaplatil víc jako první? O kolik nejvíc by se mu mohla daň zvýšit?

**U konkrétní verze návrhu chceme umět doložit dopad na celou vymezenou skupinu, nebo ukázat případ,
který tvrzení vyvrací.** Když se nepodaří ani jedno, musí být vidět, co jsme vlastně zkusili.

## Návrh

[Avíza](../aviza.md) už přepočítají zadané poplatníky a vyzkoušejí, které ze stávajících vět v Leanu
po změně hodnot platí. Tady by autor začal novým tvrzením o rozdílu mezi dvěma zněními.

1. **Vymezit tvrzení.** Zapsat období, obě verze pravidel, skupinu poplatníků, měněné údaje a měřítko.
   Stejná roční daň ještě neříká, jestli se změnily zálohy nebo povinnost podat přiznání.
2. **Hledat protipříklad.** Projít okolí hranic obou znění, včetně míst, kde se účinky několika změn vyrovnají.
   Při nálezu zkusit odstranit vedlejší okolnosti a přiložit srovnání po řádcích. První nalezený případ
   může ležet daleko od skutečné hranice.
3. **Ověřit rozsah.** Úplným průchodem nebo důkazem zjistit, koho přesně se změna týká. Největší dopad
   doložit horní mezí a příkladem, který jí dosáhne. U vzorku uvádět jen největší pozorovaný rozdíl.
4. **Zkusit pozměňovací návrh.** Ponechat stejnou otázku i skupinu. Vedle nového výsledku ukázat, jestli
   dřívější protipříklad zmizel, hranice se posunula nebo se problém nově objevil jinde.

## Co jsme vyzkoušeli

Vzali jsme dvě změny ze [syntetického testu](../../tests/test_proposals.py). Pro rok 2026 jsme zvýšili
[základní slevu](../../sources/esbirka/sb-1992-586/2026-08-01.md#-35ba) z 30 840 na 30 940 Kč a
[horní sazbu](../../sources/esbirka/sb-1992-586/2026-08-01.md#-16) z 23 % na 24 %.
**Návrh i následující tvrzení jsou smyšlené.**

> Zaměstnanci s roční hrubou mzdou do 1 800 000 Kč včetně se roční daň nezvýší.

Počítáme jen samotnou mzdu v celých korunách, se sraženou zálohou, základní slevou, bez dětí,
dalších slev a odpočtů. Porovnáváme roční daň po slevě v čistém modelu. Prostřední sloupec výpočtu
ukazuje, co by udělalo samotné zvýšení slevy. Rozdíl vpravo zahrnuje obě změny.

| Roční mzda | Původní daň | Jen vyšší sleva | Obě změny | Rozdíl proti původní dani |
| ---: | ---: | ---: | ---: | ---: |
| 1 750 000 Kč | 231 660 Kč | 231 560 Kč | 231 560 Kč | −100 Kč |
| 1 772 899 Kč | 235 880 Kč | 235 780 Kč | 235 879 Kč | −1 Kč |
| 1 772 900 Kč | 235 903 Kč | 235 803 Kč | 235 903 Kč | 0 Kč |
| 1 772 999 Kč | 235 903 Kč | 235 803 Kč | 235 903 Kč | 0 Kč |
| 1 773 000 Kč | 235 926 Kč | 235 826 Kč | 235 927 Kč | +1 Kč |
| 1 800 000 Kč | 242 136 Kč | 242 036 Kč | 242 407 Kč | +271 Kč |

**Tvrzení vyvrací už mzda 1 773 000 Kč.** Na předchozí stovce se vyšší sleva a vyšší sazba přesně vyrovnají.
Na další stovce už převažuje zvýšení sazby. V uvedeném rozsahu vzroste daň nejvíce o **271 Kč**.

**O kolik by bylo potřeba zvýšit slevu, aby slib platil?** Při navržené sazbě 24 % musí sleva vzrůst proti
původnímu znění alespoň o **371 Kč**. Takové zvýšení stačí pro celý rozsah. Každé menší zvýšení v celých
korunách selže přinejmenším u mzdy 1 800 000 Kč.

### Jak jsme ověřili hranici

Tabulku jsme spočítali pomocí [nástroje pro návrhy](../../tools/proposals.py), který mění hodnoty pravidel
v dočasném prostředí Leanu. Pro důkaz jsme stejnou změnu vyjádřili přímo pro tento typ zaměstnance.
Jeden procentní bod navíc přičte za každou korunu nad hranicí vyšší sazby jeden haléř. Přičítáme ho
před zaokrouhlením daně. Zvýšení slevy odečítáme až po něm. V první části důkazu je to 100 Kč, ve druhé
zkoušíme, jak velké zvýšení už stačí.

<details>
<summary>Důkaz prvního zvýšení daně, horní meze a nejmenší potřebné změny slevy</summary>

<!-- overit -->
```lean
import CzLaw.Zdp.Dpfo.Theorems

open CzLaw CzLaw.Zdp.Dpfo

def proposedTax (wage increase : Int) : Int :=
  let base := roundDown100 (pos wage)
  let extra := pos (base - rateThreshold p2026)
  pos (DanovyRad.Rounding.roundUpFromHalere (tax16Halere p2026 base + extra)
    - (creditTaxpayer + increase))

example (wage increase : Int) (lo : 0 ≤ wage) (hi : wage ≤ 1800000) :
    let original := (compute p2026 (employee wage)).annualNet
    let change := proposedTax wage 100 - original
    (1750000 ≤ wage → (change = 0 ↔ 1772900 ≤ wage ∧ wage < 1773000)) ∧
    (0 < change ↔ 1773000 ≤ wage) ∧ change ≤ 271 ∧
    proposedTax wage 371 ≤ original ∧
    (wage = 1800000 → increase < 371 → original < proposedTax wage increase) := by
  rw [employee_net wage {} rfl, show personalCredits {} = creditTaxpayer by rfl]
  simp only [proposedTax, tax16, tax16Halere, show p2026.superGross = false by rfl,
    Bool.false_eq_true, ite_false, DanovyRad.Rounding.roundUpFromHalere, rateBasic,
    rateHigh, rateThreshold2026, creditTaxpayer, pos, roundDown100]
  omega
```

</details>

Původní daň důkaz odvozuje z [ročního výpočtu zaměstnance](../../model/CzLaw/Zdp/Dpfo/Theorems.lean).
Daň po změně počítá funkce `proposedTax`. Pro všech šest mezd z tabulky a zvýšení slevy o 100, 370 a 371 Kč
jsme [ověřili shodu](../../tests/test_proposals.py) této funkce s přepočtem celého modelu se změněnými
konstantami. Obecnou větu o shodě obou zápisů nemáme.

## Co by měl ověřit první prototyp

U několika výší slevy automaticky najít nejmenší protipříklad i sousední mzdu nebo potvrdit, že tvrzení platí.
Výsledky porovnat s důkazem výše. Zkusit také [skutečnou změnu minima OSVČ](../aviza.md#zpětné-ověření).
Získanou hranici lze porovnat s existující větou
[`amendment_impact_2026`](../../model/CzLaw/SocialniPojistne/Osvc/Theorems.lean) pro celoroční hlavní činnost.

## Otevřené otázky

- Kdo potvrdí, že vymezení skupiny a měřítko odpovídají tomu, co autor návrhu slíbil?
- Jak u změny účinné během roku ověřit zvlášť roční dopad, průběh záloh a přechodná ustanovení?
- Jaké důkazy lze přenést na další verzi návrhu, když se kromě částky změní i podmínky nároku?
- Kde by se dala získat data o četnosti dotčených případů? Samotná hranice neříká, kolika lidí se změna týká
  ani kolik bude stát veřejné rozpočty.
