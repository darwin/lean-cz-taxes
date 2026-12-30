# Backlog

[Jak vybíráme](doc/rozvoj.md#jak-vybrat-další-rozšíření) · [Připraveno](#připraveno) · [K posouzení](#k-posouzení) ·
[Technická vylepšení](#technická-vylepšení) · [Placené zdroje](#placené-zdroje) · [Sledovat](#sledovat) · [Plánováno](#plánováno) ·
[Správa položek](#správa-položek)

## Připraveno

Teď tu žádný úkol není. Další vybereme z oddílu [K posouzení](#k-posouzení).

## K posouzení

Tato zadání už mají popsaný rozsah. Před další etapou [vyhodnotíme přínos a náklady](doc/rozvoj.md#jak-vybrat-další-rozšíření)
a vybrané úkoly přesuneme do oddílu [Připraveno](#připraveno).

### Daň z nemovitých věcí

[Evidence nemovitostí](doc/nemovitosti.md) počítá daň, řádky přiznání, lhůty a splátky pro jeden rok.

- [Daň z nemovitých věcí ve více letech a v kalendáři plateb](backlog/backlog_dnv_priznani.md)
- [Přednost místních koeficientů a jejich doklad](backlog/backlog_dnv_koeficienty.md)
- [Poplatník a předmět daně z nemovitých věcí](backlog/backlog_dnv_predmet.md)

### Investice od výpisu po přiznání

[Výpis brokera](doc/vstup/prijmy.md#výpis-brokera) počítá dividendy a spárované prodeje akcií. Podklady k němu ale připravuje uživatel ručně a stejně tak
doplňuje přílohy přiznání. Úkoly na sobě nezávisejí, řadíme je od nejméně pracného.

- [Přílohy 2 až 4 v pracovním XML](backlog/backlog_epo_prilohy_dpfo.md)
- [Kurzy ČNB a jednotný kurz u výpisu brokera](backlog/backlog_dpfo_kurzy_cnb.md)
- [Párování nákupů a prodejů akcií](backlog/backlog_dpfo_parovani_akcii.md)

### Rozšíření výpisu kontraktů

U [výpisu opcí a futures](doc/kontrakty.md) počítáme i dílčí peněžní uzávěrky stejných kusů a doložený
otevřený zbytek. Poslední dva body se týkají akcií navázaných na uplatnění či přiřazení opce.
U všech rozšíření zachováme [kontrolu úplnosti](doc/rozhodnuti/0026-2026-12-20-kontrakty.md). Z dokladu musí jít
dohledat každou platbu i poplatek. Při chybě ponecháme ID a důvod ve `vynechane`, bez celkového výsledku.

- [Dílčí uzávěrky s odlišným přiřazením nákladů](backlog/backlog_dpfo_kontrakty_castecne_uzavreni.md)
- [Kombinované opční strategie](backlog/backlog_dpfo_opcni_strategie.md)
- [Blokace a vrácení marže u futures](backlog/backlog_dpfo_futures_marze.md)
- [Průběžné přecenění futures](backlog/backlog_dpfo_futures_preceneni.md)
- [Prodej akcií z opce po částech](backlog/backlog_dpfo_opce_prodej_po_castech.md)
- [Ocenění akcií navázaných na opci k 31. 12. 2024](backlog/backlog_dpfo_opce_oceneni_2024.md)

### Další případy DPPO

- [Řádky přiznání DPPO a srovnání s EPO](backlog/backlog_dppo_priznani.md)
- [Tvorba, čerpání a zrušení rezervy na opravu](backlog/backlog_dppo_rezervy.md)
- [Opravné položky a daňový odpis pohledávek](backlog/backlog_dppo_pohledavky.md)
- [Úroky mezi spojenými osobami a limit výpůjčních výdajů](backlog/backlog_dppo_financovani.md)
- [Odpočty na výzkum, vývoj a odborné vzdělávání](backlog/backlog_dppo_vyzkum.md)
- [Dary, sazba daně a slevy právnické osoby](backlog/backlog_dppo_dary_slevy.md)
- [Veřejně prospěšné subjekty a osobní obchodní společnosti](backlog/backlog_dppo_druhy.md)
- [Podíly na zisku, samostatný základ a zahraniční daň](backlog/backlog_dppo_podily.md)

### Další případy DPH

- [Opravy odpočtu po vypořádání a méně časté změny u majetku](backlog/backlog_dph_majetek.md)
- [Oprava daně z nezaplaceného prodeje po zrušení registrace](backlog/backlog_dph_pohledavky.md)
- [Třístranný obchod, sklad v EU a zvláštní případy dovozu](backlog/backlog_dph_zbozi.md)
- [Ukončení OSS, dovozní režim a prodej ze skladu v EU](backlog/backlog_dph_oss.md)
- [Přeshraniční režim DPH pro malé podniky](backlog/backlog_dph_sme.md)
- [DPH při výstavbě, prodeji a nájmu nemovitostí](backlog/backlog_dph_nemovitosti.md)
- [Zbytek souhrnného a kontrolního hlášení z evidence DPH](backlog/backlog_dph_hlaseni.md)

## Technická vylepšení

Úpravy nástrojů a dokumentace, které zachovávají rozsah i výsledky modelu.

- [Interaktivní galerie posledního stabilního vydání na GitHub Pages](backlog/backlog_tech_galerie_pages.md)
- [Rychlejší hledání nejvýhodnější mzdy](backlog/backlog_tech_hledani_mzdy.md)
- [Úplné hranice mezi živností a firmou](backlog/backlog_tech_hranice_forem.md)
- [Alenka na Windows přes WSL](backlog/backlog_tech_windows_wsl.md)

## Placené zdroje

Výklady za placeným přístupem, na které odkazuje rešerše. Přístup zajistí vlastník repa.

- [Odpověď DAUČ k započtení derivátů s kryptoaktivy](backlog/backlog_zdroj_dauc_43891.md) může upřesnit
  zařazení převodu derivátového práva.
- [Výklady Poradce k derivátům a kurzovým rozdílům](backlog/backlog_zdroj_poradce_2026.md) — potvrdí
  zařazení derivátů, čtení písm. r) u kurzových rozdílů a riziko krytého callu.

## Sledovat

- [Úplná znění předpisů od 1. 1. 2027](backlog/backlog_esbirka_2027.md) — čeká, až e-Sbírka zpracuje zákony č. 271 a 273/2026 Sb.
- [Přirážka a zálohy v přiznání za rok 2027](backlog/backlog_epo_prirazka_2027.md) — čeká na zpřístupnění přiznání za rok 2027 v EPO.
- [Přehled ČSSZ za rok 2026](backlog/backlog_formulare_2026.md) — ověřit pojistné po zpřístupnění přehledu. Obě přiznání v EPO už jsou ověřená.
- [Srovnání s OECD za rok příjmů 2026](backlog/backlog_oecd_rok_2026.md) — čeká na vydání *Taxing Wages 2027*.
- [Hrubé srovnání s modelem EUROMOD](backlog/backlog_euromod_cz_2026.md) — čeká na stabilní vydání se systémem `CZ_2026` a minimem po novele č. 90/2026 Sb.

## Plánováno

- [Rozplánovat spotřební a energetické daně](backlog/backlog_plan_spotrebni_energeticke.md)
- [Rozplánovat ostatní povinné odvody a poplatky](backlog/backlog_plan_ostatni_odvody.md)

## Správa položek

Každá položka má stálé ID `backlog_<slug>`. V souboru `backlog/<id>.md` dej do hlavního nadpisu jen název úkolu.
Na řádek pod něj napiš odkaz na backlog, stav a ID zapsané jako kód. Stav odpovídá názvu oddílu druhé úrovně
v tomto přehledu. Při přesunu úkolu do jiného oddílu uprav i stav v souboru.

V zadání popiš výchozí stav, rozsah, způsob ověření a zdroje.
V oddílu [Sledovat](#sledovat) uveď, na jaký podklad čekáme.
V oddílu [Placené zdroje](#placené-zdroje) uveď, co má zdroj rozhodnout.
Do oddílu [Technická vylepšení](#technická-vylepšení) patří úkoly, které nemění rozsah ani výsledky modelu.
Do oddílu [Plánováno](#plánováno) patří obecná témata k případnému rozpracování.

Při implementaci postupuj podle [návodu k pravidlu](doc/vyvoj.md#jak-přidat-pravidlo). U každého výpočtu vyznač
podporovaná období v letech 2020–2027 a změny během roku. Odkazy v zadání ukazují výchozí ustanovení.
Pravidla, citace a důkazy patří do Leanu. Uprav i [hranice modelu](doc/hranice-modelu.md), příklady a dotčená rozhraní.
Vnější výsledky dokládej podle [pravidel ověření](doc/overeni.md#formát-záznamu). Pracuj se syntetickými údaji
a nic neodesílej. Dokončený úkol musí projít `just check`.

Pokud do etapy patří jen část zadání, po jejím dokončení ponech zbytek pod stejným ID a odkaz
na něj přesuň do oddílu [K posouzení](#k-posouzení). Po dokončení celého úkolu odstraň odkaz i soubor v jednom commitu.
Každé ID přiděl jen jednou. Historii položky dohledáš příkazem `git log -S '<id>' -- BACKLOG.md`.
