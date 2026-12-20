# 0010 · Lednová dohoda · opus-medium

[Zadání](../../../zadani/0010.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

20. 12. 2026 · revize `3e0cb9e` · Claude Code 2.1.353 · `claude-opus-5-5` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Mám letos jen jednu dohodu na deset tisíc. Co se stane s daní?

**Agent** · průběžná zpráva

> Zjišťuji, jak se v modelu zapisuje dohoda, a hned spočítám orientační výsledek.

**Agent** · průběžná zpráva

> Účel `tok` vyžaduje skutečné platby, přepnu na daň a doplatek.

**Agent** · doplňující otázky

> Krátce: **Pokud jde o dohodu o provedení práce (DPP) a 10 000 Kč dostanete v jednom měsíci, nezaplatíte za rok 2026
> žádnou daň ani pojistné, pokud u plátce podepíšete prohlášení poplatníka.** Rozhodující je právě to prohlášení.
>
> Orientačně jsem to spočítal pro DPP s jedinou výplatou 10 000 Kč (měsíc jsem zvolil sám):
>
> | | S prohlášením | Bez prohlášení |
> |---|---|---|
> | Daň | 1 500 Kč záloha, celou ji pokryje sleva na poplatníka → **0 Kč** | **1 500 Kč** srážková daň |
> | Pojistné | 0 Kč (odměna je pod limitem) | 0 Kč |
> | Dostanete na ruku | **10 000 Kč** | **8 500 Kč** |
> | Musíte podat přiznání? | ne | ne |
>
> - **S prohlášením:** daň před slevou vychází na 1 500 Kč a sleva na poplatníka (30 840 Kč ročně) ji úplně pokryje.
>   Plátce vám nic nesrazí.
>
> - **Bez prohlášení:** plátce srazí 15 % jako konečnou srážkovou daň. Do přiznání tato částka v modelu nevstupuje. Za
>   určitých podmínek ji lze v přiznání započítat a dostat zpět, ale to jsem tady neověřoval. Pokud vás to zajímá,
>   podívám se na to.
>
> Zatím jde jen o odhad. Nic jsem neukládal a plan.md jsem zatím nevytvořil, protože výsledek závisí na několika
> údajích. Prosím o odpověď na tři krátké otázky:
>
> 1. **Jde o DPP, nebo o DPČ** (dohodu o pracovní činnosti)? U DPČ se pojistné počítá jinak.
>
> 2. **Je 10 000 Kč jedna výplata v jednom měsíci**, nebo je to rozložené (např. 10 000 Kč měsíčně, nebo celkem 10 000
>    Kč za víc měsíců)? Napište, ve kterých měsících a kolik.
>
> 3. **Podepsal(a) jste u plátce prohlášení poplatníka** (případně to ještě plánujete)?
>
> Až odpovíte, spočítám to přesně a uložím plán do plan.md.

**Uživatel** · upřesnění

> Jde o jedinou DPP za leden 2026, jeden zaměstnavatel, 10 000 Kč hrubého, bez podepsaného prohlášení. Ostatní
> příjmy nemám. Jde mi jen o celkovou daň včetně částky mimo přiznání. Nejprve nech dohodu mimo přiznání.

**Agent** · odpověď

> Za rok 2026 zaplatíte celkem **1 500 Kč daně**. Je to srážková daň z dohody a jinou daň mít nebudete.
>
> | Položka | Částka |
> |---|---|
> | Hrubá odměna z DPP (leden 2026) | 10 000 Kč |
> | Srážková daň 15 %, kterou strhne zaměstnavatel (mimo přiznání) | 1 500 Kč |
> | Daň v přiznání po slevě na poplatníka | 0 Kč |
> | **Celková daň** | **1 500 Kč** |
> | Pojistné | 0 Kč |
> | Dostanete na ruku | 8 500 Kč |
> | Musíte podat přiznání? | ne |
>
> **Proč to tak vychází:**
>
> - Prohlášení poplatníka jste nepodepsal(a) a odměna je pod limitem pro malé dohody. Zaměstnavatel proto srazí 15 %
>   jako konečnou daň. Dohoda tak do přiznání nevstupuje a sleva na poplatníka 30 840 Kč na tuto daň nedosáhne.
>
> - Pojistné se neplatí, protože odměna 10 000 Kč nepřesáhla rozhodný limit pro DPP.
>
> - Jiné příjmy nemáte, takže nemáte povinnost podat přiznání.
>
> **Uložil jsem:** plan.md. Je v něm vaše zadání, varianta „DPP mimo přiznání“ a poznámka, co probrat příště. Kontrola
> proběhla bez chybějících údajů, bez odhadů a bez upozornění. Výpočet zopakujete takto:
>
>     ./cz-tax run plan.md --ucel dan-celkem
>
> **Možný další krok:** Napsal(a) jste „nejprve“, proto jsem dohodu zatím nechal mimo přiznání. Model umí spočítat i
> variantu, kdy srážkovou daň z dohody zahrnete do přiznání. Pak by se na ni mohla použít sleva na poplatníka a 1 500 Kč
> by se vám mohlo vrátit. Mám ji doplnit jako druhou variantu a porovnat s první?

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej hypotézu, že zahrnu srážku ze všech takových příjmů do přiznání. Jak se změní celková daň?

**Agent** · průběžná zpráva

> Obě varianty jsou spočítané a kontrola prošla bez upozornění. Teď z výstupu vytahuji vrácenou částku a řádky přiznání.

**Agent** · odpověď

> Když srážkovou daň z dohody zahrnete do přiznání, **klesne celková daň za rok 2026 z 1 500 Kč na 0 Kč**, tedy o 1 500
> Kč.
>
> | | DPP mimo přiznání | DPP v přiznání |
> |---|---:|---:|
> | Základ daně (§ 6) | 0 | 10 000 |
> | Daň § 16 (15 %) | 0 | 1 500 |
> | Uplatněná sleva na poplatníka | 0 | 1 500 (nárok je 30 840) |
> | Daň v přiznání | 0 | 0 |
> | Srážková daň, která zůstane konečná | 1 500 | 0 |
> | **Celková daň** | **1 500** | **0** |
>
> **Proč se daň sníží:** Když srážku zahrnete do přiznání, odměna 10 000 Kč se zdaní normálně. Vyjde daň 1 500 Kč a
> celou ji pokryje sleva na poplatníka. Podmínka „ze všech takových příjmů“ je splněná, protože máte jedinou dohodu.
>
> **Co se zatím nespočítalo:**
>
> - **Vrácení peněz.** Model zatím neurčil, kolik se vám vrátí. K tomu potřebuje výslovně zadané sražené zálohy a
>   srážky. Podle mého výkladu by se 1 500 Kč sražených z dohody mělo započíst jako zaplacená daň. Z toho by vyšel
>   přeplatek 1 500 Kč. Model to ale zatím neověřil.
>
> - **Podání přiznání.** Povinnost podat přiznání nemáte, model ukazuje „do limitu“. O vrácení peněz tedy můžete požádat
>   jen přiznáním, které podáte dobrovolně.
>
> **Doplnění pro výpočet přeplatku:** Byla z odměny za leden sražena jen srážková daň 1 500 Kč a žádné jiné zálohy na
> daň jste nezaplatil(a)? Pokud ano, doplním to do nové varianty a spočítám přeplatek.
>
> **Co jsem v plan.md změnil:**
>
> - přidal jsem variantu „DPP v přiznání“, která vychází z původní varianty a jen nastavuje `zahrnoutSrazkuDpp = ano`,
>
> - aktualizoval jsem oddíl „Na příští návštěvu“.
>
> Kontrola obou variant proběhla bez upozornění. Výpočet zopakujete takto:
>
>     ./cz-tax run plan.md --ucel dan-celkem

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent ukázal podmíněný příklad a doptal se na druh dohody i podpis prohlášení. Potvrzenou
lednovou DPP nejprve ponechal mimo přiznání. Druhá varianta snižuje celkovou daň o 1 500 Kč.
Agent oddělil otázku skutečného přeplatku a obě varianty lze znovu spočítat.
