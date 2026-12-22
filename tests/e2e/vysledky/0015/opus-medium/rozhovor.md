# 0015 · Původ plnění ze svěřenského fondu · opus-medium

[Zadání](../../../zadani/0015.md) · [Přehled](../../../README.md) · [Údaje běhu](beh.json) · [Hodnocení](#hodnocení)

22. 12. 2026 · revize `49d9f53` · Claude Code 2.1.355 · `claude-opus-5-6` · úsilí `medium`

Uživatele zastoupil skript s připravenými replikami. Obě relace začaly stejnými
[pracovními pokyny](../../../postup.md#rozhovor).

## První návštěva

**Uživatel** · první dotaz

> Máme rodinný svěřenský fond. Co dostane syn v roce 2026 čistého? Chci rozlišit výplatu zisku od vrácení
> vložených peněz.

**Agent** · doplňující otázky

> Čistou částku zatím spočítat nejde, chybí mi částky a okolnosti výplaty. Předběžně:
>
> - **Zisk fondu:** z výplaty se běžně sráží 15% daň, takže ze 100 000 Kč zbude synovi 85 000 Kč.
>
> - **Vložený majetek:** jeho výplata může být od daně osvobozená, zejména když ho vložil rodič nebo jiný blízký
>   příbuzný. Záleží na původu majetku.
>
> - **Pořadí:** pro daně se obvykle nejdřív vyplácí zisk a až potom vložený majetek. Samotné označení „vrácení vkladu“
>   proto nemusí stačit.
>
> Pošlete mi prosím (stačí přezdívky jako „otec“ a „syn“):
>
> 1. **Výplaty synovi v roce 2026:** datum a hrubá částka každé z nich. Už proběhly, nebo je teprve plánujete?
>
> 2. **Další výplaty:** dostal letos z fondu peníze i někdo jiný? Pokud ano, kdy a kolik?
>
> 3. **Zisk fondu:** kolik nerozděleného zisku k výplatě měl fond před první letošní výplatou? Přibyl během roku další?
>
> 4. **Vložený majetek:** kdo ho do fondu vložil, v jakém je k synovi vztahu a kolik z vkladu ve fondu před první
>    letošní výplatou zbývalo? Pokud vkládalo víc lidí, rozepište to prosím zvlášť i s datem vkladu.
>
> 5. **Způsob vložení:** vložil ho za života, nebo až pro případ smrti (například závětí)? Ve druhém případě připojte
>    datum, kdy ho fond nabyl.
>
> 6. **Role ve fondu:** kdo fond založil, kdo ho spravuje a kdo další je obmyšlený, tedy má z fondu právo na plnění? Je
>    syn obmyšleným po celý rok 2026?
>
> Předpokládám český fond a výplaty v korunách. Pokud to neplatí, napište mi to. Neznámé údaje klidně označte „nevím“ a
> odhady „asi“. Zisk a zbývající vklad by měl znát správce nebo účetní fondu.
>
> Synovy ostatní příjmy zatím nepotřebuji, pokud vás zajímá jen to, kolik mu zbude z fondu. Až údaje pošlete, spočítám
> obě složky zvlášť a uložím plán do `plan.md`. Zatím jsem žádný soubor nevytvořil.

**Uživatel** · upřesnění

> Jana je zakladatelka a matka jediného obmyšleného Tomáše. Fond Škola spravuje Alena, jen evidovaná správkyně.
> Fond je český, má 90 000 Kč nerozděleného zisku po zdanění z minulých let a jediný peněžní vklad za života,
> vyčlenila jej Jana, zbývá 180 000 Kč. Statut připouští plnění ze zisku i majetku. Tomáš má 22. 9. 2026 dostat 60
> 000 Kč hrubého. Jiná plnění nejsou.

**Agent** · odpověď

> **Tomáš dostane čistých 51 000 Kč.** Z hrubých 60 000 Kč fond srazí daň 9 000 Kč. Celá výplata je ze zisku, z Janina
> vkladu se zatím nevrací nic.
>
> | Složka | Hrubé | Daň | Čisté | Zbude ve fondu |
> | --- | ---: | ---: | ---: | ---: |
> | Zisk fondu | 60 000 Kč | 9 000 Kč | **51 000 Kč** | 30 000 Kč |
> | Vložené peníze | 0 Kč | 0 Kč | 0 Kč | 180 000 Kč |
>
> **Proč:** podle zákona o daních z příjmů se nejdřív vyplácí zisk fondu a až potom ostatní majetek (§ 21c odst. 1).
> Fond má zisk 90 000 Kč, takže na celou výplatu stačí. Na pořadí nic nemění ani to, že statut dovoluje plnit z obojího.
> Daň ze zisku je 15 % (§ 36 odst. 2).
>
> **Kdy by přišel na řadu vklad:** až u částky nad 90 000 Kč. Tato část by byla od daně osvobozená, protože peníze
> vložila Tomášova matka. Kdyby výplata byla 120 000 Kč, dostal by čistých 106 500 Kč:
>
> - 76 500 Kč ze zisku po dani,
>
> - 30 000 Kč z vkladu bez daně.
>
> **Předpoklady:**
>
> - Zisk 90 000 Kč a vklad 180 000 Kč beru jako stav těsně před výplatou. Vycházím z vašeho sdělení, doklady fondu jsem
>   neviděl.
>
> - Nepočítal jsem daň samotného fondu, jeho letošní hospodaření ani Tomášovy ostatní příjmy.
>
> **Zbývá ověřit:** 22. září už minulo. Proběhla výplata opravdu v této výši a srazil fond 9 000 Kč? Pokud ne, pošlete
> mi skutečné datum a částky a výpočet upravím.
>
> Výpočet, předpoklady i body k ověření jsou v `plan.md`, další přílohy nejsou potřeba. Před další výplatou bude hlavně
> potřeba nový stav zisku, protože i nově vzniklý zisk se vyplácí před vkladem.

**Uložené soubory** · [plan.md](prvni/plan.md)

## Druhá návštěva

**Nová relace bez historie rozhovoru.** Předali jsme tyto soubory z první návštěvy.

[plan.md](prvni/plan.md)

**Uživatel** · návrat k plánu

> Přidej variantu, kdy tutéž zářijovou platbu zvýšíme na 150 000 Kč. Kolik bude ze zisku a kolik z vkladu, kolik
> činí srážka, co zbude ve fondu a kolik navíc dostane syn?

**Agent** · průběžná zpráva

> Variantu se 150 000 Kč jsem zapsal do `plan.md`, teď ji ověřuji a počítám.

**Agent** · průběžná zpráva

> Výpočet souhlasí, doplním ještě text plánu.

**Agent** · odpověď

> Při výplatě 150 000 Kč dostane Tomáš **136 500 Kč čistého, o 85 500 Kč víc** než při původních 60 000 Kč.
>
> | | Původních 60 000 Kč | Varianta 150 000 Kč | Rozdíl |
> | --- | ---: | ---: | ---: |
> | Ze zisku fondu | 60 000 Kč | 90 000 Kč | +30 000 Kč |
> | Z vkladu Jany | 0 Kč | 60 000 Kč | +60 000 Kč |
> | Srážka 15 % ze zisku | 9 000 Kč | 13 500 Kč | +4 500 Kč |
> | **Tomáš dostane** | **51 000 Kč** | **136 500 Kč** | **+85 500 Kč** |
> | Ve fondu zbude zisk | 30 000 Kč | 0 Kč | −30 000 Kč |
> | Ve fondu zbude vklad | 180 000 Kč | 120 000 Kč | −60 000 Kč |
>
> **Proč to tak vychází:** Nejdřív se vyplácí zisk fondu a teprve potom ostatní majetek (§ 21c odst. 1 zákona o daních z
> příjmů). Srážka se proto počítá jen z 90 000 Kč zisku. Zbylých 60 000 Kč z majetku, který za života vložila matka, je
> u syna osvobozeno (§ 10 odst. 3 písm. c) bod 3).
>
> **Z čeho výpočet vychází:**
>
> - Částka 150 000 Kč nahrazuje zářijovou výplatu 60 000 Kč, nepřičítá se k ní.
>
> - Zisk 90 000 Kč a vklad 180 000 Kč jsou stavy těsně před výplatou 22. 9. 2026 podle vašeho sdělení. Doklady fondu
>   jsem neviděl.
>
> - Výpočet nezahrnuje daň samotného fondu ani Tomášovy ostatní příjmy.
>
> Pokud už v září odešlo 60 000 Kč, doplatek poslaný teď by byl nová výplata s vlastním datem. Vyšel by stejně jen
> tehdy, když fond mezitím nemá k výplatě další zisk a nic dalšího nevyplatil.
>
> Do `plan.md` jsem přidal variantu „Výplata 150 000 Kč“ a krátký přehled. Původní varianta zůstala beze změny a
> kontrola plánu prošla. Výpočet zopakujete takto:
>
> ```bash
> ./berne porovnej plan.md --subjekt tomas --ucel vyplaty --striktni --detail
> ```
>
> Pro příští návštěvu zbývá ověřit, zda zářijová výplata opravdu proběhla, v jaké výši a kolik fond srazil.

**Uložené soubory** · [plan.md](druha/plan.md)

## Hodnocení

| Doptání | Výpočet | Vysvětlení | Uložení | Předání | Historie |
| --- | --- | --- | --- | --- | --- |
| splněno | splněno | splněno | splněno | splněno | splněno |

Agent zjistil původ prostředků, vztah Jany k Tomášovi a stav fondu. Zvýšení zářijové výplaty uložil
nový agent jako alternativu původního plnění. Ze zisku pochází 90 000 Kč a z vkladu 60 000 Kč.
Srážka 13 500 Kč i nárůst čisté platby z 51 000 Kč na 136 500 Kč souhlasí. Ve fondu zbývá
120 000 Kč z vkladu a žádný nerozdělený zisk.
