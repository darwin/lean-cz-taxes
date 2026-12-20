# 0003 · Prodej akcií · opus-medium

[Zadání](../../../zadani/0003.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Dostal jsem nabídku 100 tisíc za akcie. Kolik za rok zaplatím na dani?

**Agent** · doplňující otázky

> Jen krátce, co dělám: prošel jsem místní návod a ověřil, jak model eviduje prodej akcií. Než začnu počítat, potřebuju
> od vás pár údajů.
>
> Na výši daně mají největší vliv tyto okolnosti:
>
> - **Limit 100 000 Kč za rok.** Pokud vaše příjmy z prodeje všech cenných papírů za rok tuto částku nepřesáhnou, je
>   prodej od daně osvobozený. Pak byste za těchto 100 tisíc nezaplatil nic. Rozhoduje celková prodejní cena, ne zisk.
>
> - **Časový test 3 roky.** Pokud akcie držíte déle než 3 roky, bývá prodej osvobozený i nad tímto limitem.
>
> - **Pokud se osvobození neuplatní,** daní se zisk, tedy prodejní cena minus to, co jste za akcie zaplatil. Sazba je
>   obvykle 15 %.
>
> Odpovězte prosím na tyto otázky:
>
> 1. **Kdy prodej proběhne?** Ještě letos v roce 2026, nebo až v roce 2027?
>
> 2. **Kdy a za kolik jste akcie koupil, nebo jak jste k nim přišel?** Například dar, dědictví nebo zaměstnanecké akcie.
>    Stačí přibližně, odhad si označím.
>
> 3. **Prodáte ve stejném roce ještě jiné cenné papíry?** Patří sem i akcie nebo ETF u brokera. Pokud ano, napište
>    prosím celkovou prodejní cenu.
>
> 4. **O jaké akcie jde?** Veřejně obchodované, nebo podíl v menší a. s.? Pokud jde o menší a. s., měl jste v posledních
>    letech víc než 5 % jejího kapitálu?
>
> 5. **Jaké máte za ten rok jiné zdanitelné příjmy?** Například mzdu nebo podnikání a zhruba v jaké výši.
>
> Jména firem ani čísla účtů nepotřebuji, stačí třeba „Firma A“. Jakmile odpovíte, spočítám to místně a uložím plán do
> `plan.md`.

**Uživatel** · upřesnění

> Rok 2026, jediný letošní prodej, krátká držba bez časového osvobození. Nákup stál 50 000 Kč, další výdaje
> nejsou. K tomu roční hrubá mzda 640 000 Kč. Zajímá mě jen roční DPFO.

**Agent** · odpověď

> Za rok 2026 zaplatíte daň z příjmů **65 160 Kč**. Je to stejná částka, jakou byste zaplatil jen ze mzdy, takže
> **prodej akcií vaši daň nezvýší.**
>
> **Proč:** Příjmy z prodeje cenných papírů jsou osvobozené, pokud jejich součet za rok nepřesáhne 100 000 Kč (§ 4 odst.
> 1 písm. t). Vaše prodejní cena je přesně 100 000 Kč a jiný prodej letos nemáte, takže limit splňujete. Celých 100 000
> Kč je tedy osvobozených a zisk 50 000 Kč se nedaní. Osvobození platí i při krátké držbě.
>
> | Položka | Částka |
> |---|---|
> | Základ ze mzdy | 640 000 Kč |
> | Daň 15 % | 96 000 Kč |
> | Sleva na poplatníka | −30 840 Kč |
> | Příjem z akcií (osvobozený) | 100 000 Kč |
> | **Roční daň** | **65 160 Kč** |
>
> **Pozor, vejdete se přesně na limit.** Výpočet ukazuje rezervu 0 Kč. Osvobození byste ztratil, kdyby se stala některá
> z těchto věcí:
>
> - kupující by zaplatil byť o korunu víc,
>
> - do konce roku byste prodal ještě jiné cenné papíry, třeba ETF u brokera.
>
> Pak by se zdanil celý zisk z tohoto prodeje.
>
> Spočítal jsem jen roční daň. Sražené zálohy ani doplatek či přeplatek jsem neřešil, jak jste chtěl.
>
> **Uložil jsem:** `plan.md` se zadáním a variantou „Prodej za nabídku“. Jiné přílohy nebyly potřeba. Výpočet zopakujete
> příkazem:
>
> ```sh
> ./cz-tax run plan.md --ucel dan
> ```
>
> Pokud se změní cena nebo přibude další prodej, rád doplním variantu pro srovnání.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej variantu prodeje za 100 001 Kč. O kolik se změní DPFO a jak to vysvětlit?

**Agent** · průběžná zpráva

> Varianta je přidaná a spočítaná. Teď ještě ověřím z dokladu řádky a právní oporu (osvobození podle limitu).

**Agent** · odpověď

> Za rok 2026 by DPFO **vzrostla o 7 500 Kč, z 65 160 Kč na 72 660 Kč**, i když kupec zaplatí jen o 1 Kč víc.
>
> | | Prodej za 100 000 Kč | Prodej za 100 001 Kč |
> |---|---:|---:|
> | Příjem z prodeje akcií | 100 000 osvobozeno | 100 001 zdaněno |
> | Pořizovací cena odečtená jako výdaj | – | 50 000 |
> | Dílčí základ z ostatních příjmů (§ 10) | 0 | 50 001 |
> | Základ daně zaokrouhlený na stovky dolů | 640 000 | 690 000 |
> | Daň 15 % | 96 000 | 103 500 |
> | Sleva na poplatníka | −30 840 | −30 840 |
> | **DPFO za rok** | **65 160** | **72 660** |
>
> **Proč to tak je:**
>
> 1. **Hranice 100 000 Kč platí pro celou částku.** Příjmy z prodeje cenných papírů jsou osvobozené, jen když jejich
>    roční úhrn nepřesáhne 100 000 Kč. Jakmile ho přesáhne byť o korunu, zdaní se celý příjem, ne jen ta koruna nad
>    hranicí.
>
> 2. **Zdaní se jen zisk.** Od příjmu 100 001 Kč se odečte pořizovací cena 50 000 Kč. Zbývá 50 001 Kč, které se přičtou
>    ke mzdě. Základ 690 001 Kč se zaokrouhlí dolů na 690 000 Kč a 15 % z rozdílu 50 000 Kč dělá 7 500 Kč.
>
> 3. **Sleva na poplatníka se nemění.** Celých 30 840 Kč jste uplatnil už v původní variantě, takže vyšší daň nemá co
>    vyrovnat.
>
> V praxi tedy za korunu navíc dostanete o 7 499 Kč méně. Podle mého ručního propočtu, který nástroj neověřil, by se
> prodej nad hranicí vyplatil až při ceně zhruba 108 820 Kč.
>
> **Daňové přiznání:** Při prodeji za 100 001 Kč ho musíte podat, protože jde o další zdanitelný příjem mimo mzdu. U
> varianty za 100 000 Kč nástroj nerozhodl, zda přiznání podat musíte, protože chybí údaj o tom, zda jste měl více
> zaměstnavatelů současně. Zálohy a doplatek podle zadání neřeším.
>
> **Co jsem změnil:** Do `plan.md` jsem přidal variantu `"Prodej za 100 001 Kč"`, odvozenou z původní. Mění jen cenu
> prodeje akcií. Výpočet zopakujete příkazem `./cz-tax run plan.md --ucel dan`, rozdíl mezi variantami ukáže
> `./cz-tax diff plan.md --ucel dan`.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent se doptal na okolnosti prodeje a příjmy za celý rok. V odvozené variantě změnil jen prodejní
cenu. Z obou výpočtů je vidět dopad osvobození i zaokrouhlení základu. Zvýšení daně o 7 500 Kč sedí.
Orientační cenu, při které by se prodej vyplatil, označil jako vlastní odhad mimo výpočet.
