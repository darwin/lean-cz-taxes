# Vlastní scénář s agentem

[Dokumentace](README.md) · [Příběhy](pribehy.md) · [Soukromé podklady](podklady.md) · [Jak číst výsledky](vystup.md)

Začněte [zadáním pro instalaci](../README.md#s-vlastním-agentem). Agent potřebuje přístup k projektu a terminálu,
ke stažení chybějících nástrojů také připojení k síti. [Instrukce](../skills/alenka-dane/SKILL.md) ho provedou první kontrolou.
Přístup k soukromé složce se scénáři bude potřebovat až při práci s vašimi údaji.
Vyberte si začátek rozhovoru pro [živnost](#první-návštěva) nebo [více firem](#když-máte-podíly-ve-více-firmách).

Předání si můžete vyzkoušet na [smyšlených zadáních bez výsledků](../tests/e2e/README.md#zkoušky).
Začněte třeba [rozdělením měsíců mezi rodiče](../tests/e2e/zadani/0011.md)
nebo [změnou mzdy ve firmě se dvěma zaměstnanci](../tests/e2e/zadani/0018.md).
V [komentovaných přepisech](../examples/rozhovory.md) si můžete porovnat otázky i odpovědi dvou agentů.

## První návštěva

> Přečti si `skills/alenka-dane/SKILL.md`. Podnikám a chci vědět, kolik mi za rok 2026
> zbude při skutečných výdajích a při výdajích procentem. Projdi se mnou chybějící údaje.
> Co zatím nevím, nech s otazníkem. Plán ulož do `~/moje-dane/2026.md`.

Připravte si údaje o příjmech, skutečných platbách a měsících činnosti. K modelovému výpočtu
nepotřebujete jméno, rodné číslo ani čísla účtů. Scénář, snímky i HTML zprávy se skutečnými
částkami patří mimo projekt. Výpočet běží místně. Co z podkladů vidí poskytovatel vašeho agenta,
závisí na nastavení agenta.

## Co čekat od odpovědi

Nejdřív by mělo být jasné, komu a za který rok se částka změní, vůči čemu a o kolik.
Pak má následovat příčina a podmínky, které výsledek mohou změnit. Při návratu k plánu si nechte ukázat
[naposledy potvrzené údaje](podklady.md#jak-navázat-s-agentem), změny vůči minulé variantě a otevřené otázky.
[Osm výhrad k rozhovorům](../examples/rozhovory.md#co-změnit-po-osmi-výhradách) ukazuje, co má smysl ověřit.

Na [příkladu nájmu](spolehlivost.md) si můžete vyzkoušet, jak agent rozliší úplné a chybějící údaje.

> Přečti si `skills/alenka-dane/SKILL.md` a použij `examples/scenare/najem.md`. Při kterých výdajích zaplatím
> méně na roční dani a kolik mi zbude na účtu? Pro každou otázku ověř, jestli podklady stačí. Nic neukládej.

Pokud rok dosud nemá vyhlášené parametry, můžete požádat o [odhad](vstup/roky.md#rok-bez-vyhlášených-parametrů).
Agent má zjistit předpoklady pro požadovaný rok a uvést je u výsledku.

## Změna plánu

Pokud se mezitím změnila i verze Alenky, můžete před úpravou údajů požádat agenta
o [aktualizaci a přepočet původního zadání](rychly-start.md#aktualizace). Máte-li uložený
[snímek výpočtu](podklady.md#stručné-porovnání-pro-agenta), začněte jím.

> Přečti si `skills/alenka-dane/SKILL.md`. Snímek `~/moje-dane/snimek-2026.json` sám neotvírej.
> Předej jeho cestu přímo Alence a pracuj jen se souhrnem přepočtu. Změnila se po aktualizaci
> roční daň u stejné varianty? Vysvětli, co se změnilo. Nic nepřepisuj.

Změnu vstupů pak můžete posoudit zvlášť.

> Vrať se k `~/moje-dane/2026.md`. Vedle původního plánu přidej variantu s další zakázkou.
> Za stejnou činnost bych ještě letos dostal 200 tisíc Kč navíc, výdaje se nezmění.
> Ukaž, která pole se změnila, o kolik mi vzrostou odvody a kolik mi zbude navíc.

Zkontrolujte, s jakou variantou agent výsledek porovnává. U této změny se zvýší tržby
i skutečně přijaté peníze. [Stejnou otázku si můžete projít krok za krokem](rychly-start.md).

## Po konci roku

> Do plánu přidej variantu „Skutečnost“. Uveď, které částky ještě vycházejí z odhadů.
> Chci znát doplatek daně. Rozepiš roční daň a už zaplacené zálohy. Z potvrzené
> varianty pak připrav výhled na rok 2027.

V odpovědi hledejte rok, variantu, předpoklady a konkrétní chybějící údaje.
Roční daň, doplatek a budoucí zálohy jsou [tři různé částky](vystup.md).
[Příklad přes tři roky](../examples/denik/README.md) ukazuje, které údaje se převzaly a které je třeba zadat znovu.

## Když máte podíly ve více firmách

> Přečti si `skills/alenka-dane/SKILL.md`. Mám podíly v několika firmách a rozhoduji se, odkud a kolik
> si letos vyplatit. Mám i investice v zahraničí. Pomoz mi ujasnit si možnosti a ptej se postupně.
> Ukaž mi dopad na můj příjem, na každou firmu i na ostatní společníky.

Firmám můžete říkat A, B a C. Důležité je, jestli „300 tisíc“ znamená částku, kterou chcete dostat na účet,
váš hrubý podíl, nebo částku, kterou firma rozdělí všem. Pokud zatím nemáte podklady k zahraniční investici,
můžete začít samotnými výplatami z českých firem.

U brokera stačí nejprve uvést, co jste obchodovali. U [opcí a futures](kontrakty.md) může agent
zkontrolovat jednotlivé platby a z úplného výpisu porovnat dopad různých výkladů na daň.
Pokud už máte roční součty, můžete [porovnat dvě skupiny obchodů](vstup/ostatni.md#porovnání-dvou-skupin)
nebo zadat [posouzené příjmy a výdaje jednoho druhu](vstup/ostatni.md#deriváty). U CFD potřebujete
předem posouzené údaje. Nejasné právní zařazení ponechte otevřené.

Agent vám pomůže oddělit například dividendy a vysvětlí, co v dílčím výsledku chybí.
[Ve společném plánu](propojene-scenare.md#jak-připojit-soukromý-výpis) můžete opravit jedinou platbu
a porovnat, kolik vám zbude při stejné mzdě a stejných výplatách zisku.
Připravte jen potřebné řádky bez osobních údajů. Celý výpis neposílejte.

Pro první pokus bez vlastních údajů požádejte agenta o [interaktivní ukázku dvou firem](propojene-scenare.md#ze-které-firmy-vyplatit-zisk).
Zkuste najít dvě možnosti, při kterých dostanete stejně a každá firma rozdělí jinou částku.

Pokud si chcete porovnání ponechat, zvolte soukromou složku. Při další návštěvě pak stačí doplnit změnu.

> Přečti si `skills/alenka-dane/SKILL.md` a můj plán `~/moje-dane/firmy.md`. Přidej možnost, že firma B
> rozdělí mezi všechny společníky 400 tisíc Kč a firma A letos nic. Mzdy zůstanou stejné.
> Kolik dostanu navíc oproti původnímu plánu? Které údaje o zahraniční investici ještě chybí?
