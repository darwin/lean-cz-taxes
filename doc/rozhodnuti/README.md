# Rozhodnutí o modelu a nástrojích

[Dokumentace](../README.md) · [Vývoj](../vyvoj.md) · [Pravidla projektu](../../AGENTS.md)

Proč [oddělujeme úpravy podle formulářů od výpočtu podle zákona](0011-2026-12-12-korekce-formularu.md)?
Kdy [můžeme porovnat dvě varianty](0013-2026-12-12-uplnost-vstupu.md), i když některé údaje chybějí?
Každý záznam vysvětluje, proč jsme zvolili daný postup, jaké další možnosti jsme zvažovali
a co z rozhodnutí plyne pro práci s modelem.
Rozhodnutí 0001 až 0016 jsme sepsali zpětně 15. 12. 2026 podle historie Gitu a projektových rozhovorů.

## Přehled rozhodnutí

| Číslo | Datum | Rozhodnutí |
| --- | --- | --- |
| 0001 | 2026-12-09 | [Stejné funkce pro výpočet a důkazy v Leanu](0001-2026-12-09-model-v-leanu.md) |
| 0002 | 2026-12-09 | [Soukromé podklady mimo veřejný projekt](0002-2026-12-09-soukrome-podklady.md) |
| 0003 | 2026-12-09 | [Společné období pravidel a výslovné předpoklady](0003-2026-12-09-obdobi-pravidel.md) |
| 0004 | 2026-12-09 | [Přesné částky až do kroku zaokrouhlení](0004-2026-12-09-presnost-castek.md) |
| 0005 | 2026-12-09 | [Reprodukovatelný výběr znění z e-Sbírky](0005-2026-12-09-zneni-predpisu.md) |
| 0006 | 2026-12-09 | [Strojově ověřitelné citace podle role v modelu](0006-2026-12-09-citace-pravidel.md) |
| 0007 | 2026-12-09 | [Vnější případy se zachováním odchylek](0007-2026-12-09-vnejsi-pripady.md) |
| 0008 | 2026-12-11 | [Jeden roční výpočet pro tabulku, doklad a zprávu](0008-2026-12-11-rocni-doklad.md) |
| 0009 | 2026-12-11 | [Spustitelné ukázky v dokumentaci](0009-2026-12-11-spustitelne-ukazky.md) |
| 0010 | 2026-12-11 | [Řada let jako posloupnost ročních výpočtů](0010-2026-12-11-rada-let.md) |
| 0011 | 2026-12-12 | [Korekce podle formulářů v samostatné knihovně](0011-2026-12-12-korekce-formularu.md) |
| 0012 | 2026-12-12 | [Čitelný scénář v Markdownu nad vstupním JSON](0012-2026-12-12-scenare-v-markdownu.md) |
| 0013 | 2026-12-12 | [Úplnost a srovnatelnost podle účelu výpočtu](0013-2026-12-12-uplnost-vstupu.md) |
| 0014 | 2026-12-12 | [Snímek uchovává zadání i tehdejší výsledek](0014-2026-12-12-snimky-vypoctu.md) |
| 0015 | 2026-12-13 | [Jedna mapa řádků pro práci s EPO](0015-2026-12-13-pracovni-xml.md) |
| 0016 | 2026-12-15 | [Oddělené výpočty mezd, daně firmy a DPH](0016-2026-12-15-propojeni-vypoctu.md) |
| 0017 | 2026-12-15 | [Jedna verze zápisu pro propojené scénáře](0017-2026-12-15-verze-scenaru.md) |
| 0018 | 2026-12-19 | [Stálá ID subjektů a jeden rozpis plateb](0018-2026-12-19-propojene-scenare.md) |
| 0019 | 2026-12-19 | [Pojmenované doklady v Markdownu a CSV](0019-2026-12-19-pojmenovane-doklady.md) |
| 0020 | 2026-12-19 | [Ruční zápis hodnot a seznamů v blocích alenka](0020-2026-12-19-rucni-zapis.md) |
| 0021 | 2026-12-19 | [Gramatika a katalog polí scénářů](0021-2026-12-19-gramatika-a-katalog.md) |
| 0022 | 2026-12-19 | [Oddělení testů, ukázek a nezávislých podkladů](0022-2026-12-19-testy-a-overeni.md) |
| 0023 | 2026-12-19 | [Výpis brokera v ročním výpočtu](0023-2026-12-19-vypis-brokera.md) |
| 0024 | 2026-12-20 | [Výpis a peněžní tok osoby v propojeném plánu](0024-2026-12-20-tok-brokera.md) |
| 0025 | 2026-12-20 | [Spustitelné výklady práva v knihovně CzViews](0025-2026-12-20-czviews.md) |
| 0026 | 2026-12-20 | [Události kontraktu a volba výkladu](0026-2026-12-20-kontrakty.md) |
| 0027 | 2026-12-20 | [Vazba vět na pravidla v dokladu](0027-2026-12-20-vety-v-dokladu.md) |
| 0028 | 2026-12-20 | [Porovnání zaokrouhlení zahraničního zápočtu](0028-2026-12-20-zapocet.md) |
| 0029 | 2026-12-20 | [Kontrola hotovosti na účtu brokera](0029-2026-12-20-hotovost.md) |
| 0030 | 2026-12-20 | [Projekt Lake v adresáři model](0030-2026-12-20-projekt-lake.md) |
| 0031 | 2026-12-20 | [Přenos sestaveného modelu](0031-2026-12-20-sestaveny-model.md) |
| 0032 | 2026-12-21 | [Rovnocenné české a anglické názvy příkazů](0032-2026-12-21-nazvy-prikazu.md) |
| 0033 | 2026-12-21 | [Starší období a zpětná účinnost změn](0033-2026-12-21-starsi-obdobi.md) |
| 0034 | 2026-12-21 | [Dobové vstupy a přechod mezi roky](0034-2026-12-21-dobove-vstupy.md) |
| 0035 | 2026-12-21 | [Potvrzené pojistné a měsíce úlev v roce 2020](0035-2026-12-21-rok-2020.md) |
| 0036 | 2026-12-22 | [České názvy vstupů a stálý výstup překladu](0036-2026-12-22-nazvy-scenaru.md) |
| 0037 | 2026-12-22 | [Evidence nálezů v odkazech mezi ustanoveními](0037-2026-12-22-odkazy-ustanoveni.md) |
| 0038 | 2026-12-22 | [Daň ze služeb ze zahraničí](0038-2026-12-22-prijate-sluzby.md) |
| 0039 | 2026-12-22 | [Služby přes hranice](0039-2026-12-22-sluzby-pres-hranice.md) |
| 0040 | 2026-12-23 | [Roční zúčtování zaměstnance](0040-2026-12-23-rocni-zuctovani.md) |
| 0041 | 2026-12-23 | [Slevy na sociálním pojistném](0041-2026-12-23-slevy-na-pojistnem.md) |
| 0042 | 2026-12-23 | [Měsíční odvody zaměstnavatele](0042-2026-12-23-mesicni-odvody-zamestnavatele.md) |
| 0043 | 2026-12-24 | [Úrazové pojištění zaměstnanců](0043-2026-12-24-urazove-pojisteni.md) |
| 0044 | 2026-12-24 | [Riziková práce a příspěvek na spoření](0044-2026-12-24-rizikova-prace.md) |
| 0045 | 2026-12-24 | [Kontrolní hlášení z evidence DPH](0045-2026-12-24-kontrolni-hlaseni.md) |
| 0046 | 2026-12-24 | [Přenesení daňové povinnosti z podkladů obou stran](0046-2026-12-24-preneseni-danove-povinnosti.md) |
| 0047 | 2026-12-24 | [Částečný odpočet DPH ve dvou krocích a roční vypořádání](0047-2026-12-24-castecny-odpocet.md) |
| 0048 | 2026-12-24 | [Odpočet z nákupů před registrací k DPH](0048-2026-12-24-odpocet-pri-registraci.md) |
| 0049 | 2026-12-24 | [Limit a úprava odpočtu u majetku](0049-2026-12-24-uprava-odpoctu.md) |
| 0050 | 2026-12-24 | [Zrušení registrace v evidenci DPH](0050-2026-12-24-zruseni-registrace.md) |
| 0051 | 2026-12-24 | [Vrácení odpočtu z nezaplacených nákupů](0051-2026-12-24-nezaplacene-nakupy.md) |
| 0052 | 2026-12-24 | [Samostatná evidence nemovitostí](0052-2026-12-24-dan-z-nemovitych-veci.md) |
| 0053 | 2026-12-24 | [Podání a platby daně z nemovitých věcí](0053-2026-12-24-priznani-k-dani-z-nemovitych-veci.md) |
| 0054 | 2026-12-24 | [Zboží přes hranice](0054-2026-12-24-zbozi-pres-hranice.md) |
| 0055 | 2026-12-24 | [Oprava daně z nezaplacených prodejů](0055-2026-12-24-nezaplacene-prodeje.md) |
| 0056 | 2026-12-24 | [Oprava odpočtu podle opravy u dodavatele](0056-2026-12-24-oprava-odpoctu-podle-dodavatele.md) |
| 0057 | 2026-12-24 | [Prodej spotřebitelům do EU a režim OSS](0057-2026-12-24-prodej-spotrebitelum-do-eu.md) |
| 0058 | 2026-12-25 | [Sledování příbuzných projektů](0058-2026-12-25-sledovani-projektu.md) |
| 0059 | 2026-12-25 | [Souběžná kontrola a sestavení v CI](0059-2026-12-25-soubezna-kontrola.md) |
| 0060 | 2026-12-25 | [Evidence necitovaných ustanovení](0060-2026-12-25-necitovana-ustanoveni.md) |
| 0061 | 2026-12-25 | [Důkaz výpočtu varianty](0061-2026-12-25-dukaz-vypoctu.md) |
| 0062 | 2026-12-25 | [Měření síly vět](0062-2026-12-25-sila-vet.md) |
| 0063 | 2026-12-25 | [Druhé čtení zákona](0063-2026-12-25-druhe-cteni.md) |
| 0064 | 2026-12-25 | [Ověření vět druhým jádrem](0064-2026-12-25-nezavisle-jadro.md) |
| 0065 | 2026-12-25 | [Řádky formuláře jako samostatný výpočet](0065-2026-12-25-radky-formularu.md) |
| 0066 | 2026-12-25 | [Soudní rozhodnutí jako vnější případy](0066-2026-12-25-soudni-rozhodnuti.md) |
| 0067 | 2026-12-26 | [Změny proti základu](0067-2026-12-26-zmeny-proti-zakladu.md) |
| 0068 | 2026-12-26 | [Průzkum celých variant](0068-2026-12-26-pruzkum-variant.md) |
| 0069 | 2026-12-26 | [Výběr výsledků ke sdílení](0069-2026-12-26-sdileni.md) |
| 0070 | 2026-12-26 | [Veřejná galerie ze syntetických scénářů](0070-2026-12-26-galerie.md) |
| 0071 | 2026-12-26 | [Obecné věty platí i pro odhad roku](0071-2026-12-26-vety-pro-odhad.md) |
| 0072 | 2026-12-26 | [Instalace Alenky ze zdrojů](0072-2026-12-26-instalace.md) |
| 0073 | 2026-12-27 | [Nástroj se jmenuje Alenka](0073-2026-12-27-alenka.md) |
| 0074 | 2026-12-27 | [Číslo vydání podle roku a revize](0074-2026-12-27-cislo-vydani.md) |
| 0075 | 2026-12-28 | [Částka po odvodech se jmenuje „Zbude“](0075-2026-12-28-kolik-zbude.md) |
| 0076 | 2026-12-28 | [Kontrola přijme i podané přiznání](0076-2026-12-28-podane-priznani.md) |
| 0077 | 2026-12-29 | [Přepočet podaného přiznání bez scénáře](0077-2026-12-29-prepocet-priznani.md) |
| 0078 | 2026-12-29 | [Rozdíl odvodů při stejné roční mzdě](0078-2026-12-29-stejna-rocni-mzda.md) |
| 0079 | 2026-12-30 | [Kopie přiznání pro přepočet bez identifikátorů](0079-2026-12-30-kopie-priznani.md) |
| 0080 | 2026-12-30 | [Výstup oznámí, co o uživateli předpokládá](0080-2026-12-30-vynechane-udaje.md) |
| 0081 | 2027-01-01 | [U živých zdrojů hlídáme změny od posledního posouzení](0081-2027-01-01-zive-zdroje.md) |
| 0082 | 2027-01-01 | [Ověření vydání před vytvořením značky](0082-2027-01-01-overeni-vydani.md) |
| 0083 | 2027-01-01 | [Stabilní vydání na main a vývoj na dev](0083-2027-01-01-vetve.md) |

## Kdy zapsat rozhodnutí

Zapište rozhodnutí, ke kterému se bude další autor potřebovat vrátit. Patří sem například změna
zdroje právních textů, hranice mezi knihovnami nebo pravidla kompatibility uživatelských souborů.
Uveďte i zvažované možnosti a důvod, proč jsme je zamítli.

Běžné úpravy popište v commitu. Návody a specifikace udržujte v [dokumentaci](../README.md),
výklad předpisů v [hranicích modelu](../hranice-modelu.md) a [otázkách](../otazky.md).
Plánovaná práce patří do [backlogu](../../BACKLOG.md).

## Formát

Dalšímu rozhodnutí přidělte číslo o jedna vyšší než nejvyšší dosud použité číslo.
Soubor pojmenujte `NNNN-YYYY-MM-DD-<slug>.md` podle čísla, data rozhodnutí a krátkého
názvu bez diakritiky. Přidejte řádek na konec přehledu. Ze záznamu odkažte na příslušnou
specifikaci nebo část kódu.

```markdown
# Rozhodnutí NNNN – Titulek rozhodnutí

Datum: YYYY-MM-DD · Stav: přijato

## Kontext

Co potřebujeme vyřešit a proč?

## Rozhodnutí

Co platí a za jakých podmínek?

## Zamítnuté alternativy

Jaké jiné možnosti jsme zvažovali a proč jsme je nepřijali?

## Dopady

Jaká omezení a povinnosti z rozhodnutí plynou?

## Historie

Které dřívější změny rozhodnutí dokládají? U nového rozhodnutí lze oddíl vynechat.
```

Každý záznam zachycuje platné rozhodnutí. Když se změní, upravte záznam a zachovejte zdůvodnění
zamítnutých alternativ. Překonané rozhodnutí odstraňte i z přehledu. Jeho číslo zůstává
obsazené a ostatní záznamy si ponechají svá čísla. Historii uchovává Git.
