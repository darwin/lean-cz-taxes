# Tři rozhovory nad daňovými scénáři

[Dokumentace](README.md) · [Tahák](tahak.md) · [Scénáře](scenare.md) · [Vstupy](vstup.md) · [Výsledky](vystup.md)

Jde o syntetické příklady pro ověření zápisu a práce s agentem. Výsledky pocházejí z lokálního modelu.
Vždy lze otevřít zdrojový dokument, přečíst si předpoklady a změnit jediný údaj.
Další příběhy sledují [manžele a společníka dvou firem](propojene-scenare.md)
i [příjemce plateb z fondu a holdingu](fond-a-holding.md).

Příkazy spouštějte z kořene projektu po [sestavení](rychly-start.md#instalace).
[Podnikání](#1-stejné-podnikání-tři-způsoby-výpočtu) · [Domácnost](#2-zaměstnání-děti-hypotéka-a-prodej-cenných-papírů) ·
[Ztráta](#3-ztráta-z-vedlejší-činnosti-ve-třech-letech)

## 1. Stejné podnikání, tři způsoby výpočtu

> **Uživatel** — Za rok 2026 mám ze živnosti 1,5 milionu. Mám počítat výdajový paušál, nebo skutečné výdaje?
>
> **Agent** — Chcete porovnat, kolik vám po odvodech zbude? Kolik vám skutečně přišlo na účet,
> kolik jste zaplatil a kolik z toho můžete uplatnit? Šlo o hlavní činnost po celý rok s celoročním zdravotním minimem?
>
> **Uživatel** — Ano. Všechno přišlo, zaplatil jsem milion a celý ho mám doložený.
> Zkuste i první pásmo, jako kdybych v něm byl od ledna a podmínky splňoval.

[Podnikání](../examples/scenare/osvc.md) zachová peněžní tok i ve variantě, ve které se výdaje určují procentem.
Přechod na skutečné výdaje mění jediné pole. První pásmo je samostatná hypotéza.

<!-- overit -->
```bash
./alenka porovnej examples/scenare/osvc.md
./alenka spocitej examples/scenare/osvc.md
```

V tabulce projděte nejprve roční daň a obě pojistná, potom čistý tok.
Sloupec rozdílu níže porovnává, kolik zbude ze stejného půlmilionu před odvody.

| Varianta | Odvody | Zbude | Rozdíl proti výdajovému paušálu |
| --- | ---: | ---: | ---: |
| Výdajový paušál | 196 020 Kč | 303 980 Kč | 0 Kč |
| Skutečné výdaje | 164 124 Kč | 335 876 Kč | +31 896 Kč |
| První pásmo | 109 928 Kč | 390 072 Kč | +86 092 Kč |

Z čeho se skládá rozdíl **31 896 Kč** u skutečných výdajů? Příkaz
`./alenka porovnej examples/scenare/osvc.md --detail` v terminálu ukáže pokles daně o 15 000 Kč,
zdravotního pojistného o 836 Kč a důchodového pojistného o 16 060 Kč. Stejný rozpis najdete
v [HTML zprávě](nastroje.md#zpráva-o-variantách) pod variantou „Skutečné výdaje“.

**Proč u prvního pásma vidím i 390 056 Kč?** Tabulka porovnává roční odvody podle modelu.
Po zaplacení dvanácti záloh po 9 162 Kč odejde celkem 109 944 Kč a z půlmilionu zbude 390 056 Kč.
Při řádné úhradě ve stejném pásmu je saldo nulové. [Odkud se bere rozdíl 16 Kč](otazky.md#10-roční-pojistné-v-paušálním-režimu)

**Další návštěva.** „Co když získám zakázku za 200 tisíc navíc a letos mi ji celou zaplatí?“
Agent ověří dodatečné výdaje a zvolený základ. Přidá odvozenou variantu, upraví tržby i příjem peněz
a původní varianty ponechá. Při změně údajů znovu prověří předpoklady případného paušálního režimu.

[Přidejte tuto zakázku do kopie](rychly-start.md#2-uložte-vlastní-kopii).
Se skutečnými výdaji bez dalších nákladů se čistý tok zvýší o 130 294 Kč.

## 2. Zaměstnání, děti, hypotéka a prodej cenných papírů

> **Uživatel** — Ovlivní mi prodej za 100 001 místo 100 000 korun daň? Vydělám 600 tisíc,
> mám dvě děti a hypotéku. Potvrzení o úrocích ještě nemám.
>
> **Agent** — Je to roční hrubá mzda za rok 2026? Je prodej jediný a jak dlouho jste papíry držel?
> Jaké jsou pořizovací náklady? Kdo uplatňuje děti a za které měsíce?
>
> **Uživatel** — Ano. Je to jediný prodej, časový test nesplňuji. Stály 50 tisíc.
> Děti uplatňuji obě celý rok jen já, bez ZTP/P.

Agent zapíše `odpocty.uroky = ?` do podkladu k hypotéce. Výpočet počká na doplnění hodnoty.
Při další návštěvě uživatel potvrdí uznatelné úroky 48 000 Kč za celý rok, režim úvěru a svůj podíl.
Agent opraví [jediný společný podklad](../examples/scenare/spolecne/hypoteka.md).

[V obou variantách](../examples/scenare/domacnost.md) se využijí stejné údaje o rodině i hypotéce.
Model uvádí roční daň po bonusu 14 436 Kč a 21 936 Kč. Rozdíl 7 500 Kč vysvětlí agent přes
řádky osvobození a dílčího základu ostatních příjmů. Výši doplatku nelze z těchto údajů určit,
protože chybí sražené zálohy. K zodpovězení otázky je uživatel nepotřebuje.

<!-- overit -->
```bash
./alenka ukaz examples/scenare/domacnost.md
./alenka porovnej examples/scenare/domacnost.md --ucel dan --striktni
./alenka spocitej examples/scenare/domacnost.md --ucel dan --striktni
```

| Co sledujete | Prodej za 100 000 Kč | O korunu víc |
| --- | ---: | ---: |
| Osvobozené příjmy z cenných papírů | 100 000 Kč | 0 Kč |
| Dílčí základ § 10 | 0 Kč | 50 001 Kč |
| Daň po bonusu | 14 436 Kč | 21 936 Kč |

**Další návštěva.** „Změní se daň, když prodám o korunu levněji?“ Následující příkaz
porovná obě sousední ceny se 100 000 Kč. Při 99 999 Kč je změna daně 0 Kč.

<!-- overit -->
```bash
python3 -B tools/sensitivity.py examples/scenare/domacnost.md --varianta 1 --pole ostatni.cpPrijmy
```

## 3. Ztráta z vedlejší činnosti ve třech letech

> **Uživatel** — V roce 2025 jsem při zaměstnání začal podnikat a skončil 80 tisíc ve ztrátě.
> Jak rychle ji využiji, když porostou tržby?
>
> **Agent** — Chcete propojit tři po sobě jdoucí roky? Potřebuji mzdu, tržby, daňové výdaje,
> délku činnosti, údaje pro minimum pojistného a informaci, kolik ztráty zůstalo k uplatnění.
>
> **Uživatel** — Mzda 600 tisíc, skutečné výdaje 200 tisíc každý rok. Tržby 120, 250 a 300 tisíc.
> Celoročně vedlejší, zdravotní minimum se neuplatní. K dispozici je celá ztráta.

[Řada let](../examples/scenare/roky.md) zachová uzavřený rok. Výpočet přenese do roku 2026 ztrátu
80 000 Kč a do roku 2027 zbývajících 30 000 Kč. Původem obou přenosů je rok 2025.
Roční daň po bonusu vyjde postupně 59 160 Kč, 59 160 Kč a 69 660 Kč. Pro měsíční rozpis záloh
chybějí podklady k přehledům. Agent o tom ví z poznámek výpočtu.

<!-- overit -->
```bash
./alenka roky examples/scenare/roky.md --ucel dan --striktni
./alenka ukaz examples/scenare/roky.md --json
```

| Rok | Přenesená ztráta | Skutečně uplatněno | Zbývá do dalšího roku | Daň po bonusu |
| --- | ---: | ---: | ---: | ---: |
| 2025 | žádná | — | 80 000 Kč | 59 160 Kč |
| 2026 | 80 000 Kč | 50 000 Kč | 30 000 Kč | 59 160 Kč |
| 2027 | 30 000 Kč | 30 000 Kč | 0 Kč | 69 660 Kč |

Sloupec „Skutečně uplatněno“ odpovídá `roky[].ztraty[].uplatneno`. Pojistné ze zaměstnání
v tomto příkladu chybí, protože známe jen roční mzdu.

**Změna otázky.** „A kolik by za rok 2027 vyšlo při stejných příjmech bez předchozích let?“
Agent připraví samostatný rok bez přenosů. Původní řadu ponechá, aby bylo zřejmé, co se změnilo.

Pro srovnání použijte [samostatný soubor](podklady.md#nový-rok-nebo-pokračování).
Pokud byste změnili jen `rok 2027 z 2026` na `rok 2027` uvnitř řady a opsali stejné vstupy,
ztráta se pořád přenese.

[Co znamenají částky](vystup.md) · [Další výpočty](../skills/cz-taxes/references/vypocty.md)
