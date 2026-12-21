# Backlog

[Proč v tomto pořadí](doc/rozvoj.md) · [Připraveno](#připraveno) · [K posouzení](#k-posouzení) · [Placené zdroje](#placené-zdroje) · [Sledovat](#sledovat) · [Plánováno](#plánováno) · [Správa položek](#správa-položek)

## Připraveno

### Rok 2023

Cílem je [rozsah roku 2024](doc/overeni.md#pokrytí-podle-roku) a souvislá řada 2023–2027.
Na rozdíly před účinností zákona č. 349/2023 Sb. nestačí dosadit starší mzdy. Období určuje i násobky,
sazby a podmínky osvobození. U hospodářského roku, opravy DPH a záloh OSVČ se mohou v jednom výpočtu
uplatnit pravidla dvou let. Nejdřív ověříme znění, potom jednotlivé výpočty a přenosy, nakonec doklady
a pracovní XML. Výchozí rok i význam dosavadních scénářů zůstanou stejné.

1. [Znění předpisů a parametry roku 2023](backlog/backlog_2023_zdroje.md)
2. [Roční DPFO, pojistné a paušální režim za rok 2023](backlog/backlog_2023_osvc.md)
3. [Mzdy, benefity a dohody v roce 2023](backlog/backlog_2023_mzdy.md)
4. [Ostatní příjmy, investice a výpis brokera za rok 2023](backlog/backlog_2023_investice.md)
5. [Kalendář, přenos do roku 2024 a pětiletý scénář](backlog/backlog_2023_roky.md)
6. [Daň firem, odpisy a výplaty od roku 2023](backlog/backlog_2023_dppo.md)
7. [Registrace, tři sazby DPH a přechod do roku 2024](backlog/backlog_2023_dph.md)
8. [Dobové formuláře, pracovní XML a nezávislé ověření roku 2023](backlog/backlog_2023_overeni.md)

## K posouzení

Tato zadání už mají popsaný rozsah. Před další etapou [vyhodnotíme přínos a náklady](doc/rozvoj.md#jak-vybrat-další-rozšíření)
a vybrané úkoly přesuneme do oddílu [Připraveno](#připraveno).

### Daň z nemovitých věcí

Jako první zvážíme běžný byt, dům nebo pozemek s doloženými místními koeficienty.

- [Rozhodný stav nemovitostí a určení poplatníka](backlog/backlog_dnv_predmet.md)
- [Základ a sazba daně z pozemků](backlog/backlog_dnv_pozemky.md)
- [Stavby, jednotky a zvýšení daně při podnikání](backlog/backlog_dnv_stavby.md)
- [Úplné a částečné osvobození nemovitostí](backlog/backlog_dnv_osvobozeni.md)
- [Obecní a inflační koeficienty pro konkrétní místo a rok](backlog/backlog_dnv_koeficienty.md)
- [Výpočtové listy, spoluvlastnictví a celková daň](backlog/backlog_dnv_listy.md)
- [Změny mezi roky, přiznání a splátky daně z nemovitých věcí](backlog/backlog_dnv_priznani.md)

### Výklad opcí a futures

- [Vlastní dotaz finanční správě k opcím](backlog/backlog_dotaz_fs_opce.md) se syntetickými příklady
  zjistí nezávazný postoj správce daně k propadlé opci, roku prémie a druhu příjmu.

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

### Další mzdové odvody

- [Slevy na sociálním pojistném zaměstnance a zaměstnavatele](backlog/backlog_mzdy_slevy.md)
- [Měsíční odvody zaměstnavatele za více zaměstnanců](backlog/backlog_mzdy_zamestnavatel.md)
- [Riziková práce a povinný příspěvek na spoření na stáří](backlog/backlog_mzdy_rizikove.md)
- [Zákonné pojištění odpovědnosti za pracovní úrazy](backlog/backlog_mzdy_urazove.md)
- [Roční zúčtování zaměstnance a kontrola výplat](backlog/backlog_mzdy_zuctovani.md)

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

- [Identifikovaná osoba a paušální režim](backlog/backlog_dph_scenare.md)
- [Smíšené použití, osvobození a roční vypořádání odpočtu](backlog/backlog_dph_kraceni.md)
- [Změny odpočtu u majetku a při registraci či jejím zrušení](backlog/backlog_dph_majetek.md)
- [DPH u neuhrazených a nedobytných pohledávek](backlog/backlog_dph_pohledavky.md)
- [Tuzemské přenesení daňové povinnosti](backlog/backlog_dph_preneseni.md)
- [Přeshraniční služby a identifikovaná osoba](backlog/backlog_dph_sluzby.md)
- [Pořízení a dodání zboží v EU, dovoz a vývoz](backlog/backlog_dph_zbozi.md)
- [Prodej na dálku a režim jednoho správního místa](backlog/backlog_dph_oss.md)
- [Přeshraniční režim DPH pro malé podniky](backlog/backlog_dph_sme.md)
- [DPH při výstavbě, prodeji a nájmu nemovitostí](backlog/backlog_dph_nemovitosti.md)
- [Kontrolní a souhrnné hlášení z evidence DPH](backlog/backlog_dph_hlaseni.md)

## Placené zdroje

Výklady za placeným přístupem, na které odkazuje rešerše. Přístup zajistí vlastník repa.

- [Odpověď DAUČ k započtení derivátů s kryptoaktivy](backlog/backlog_zdroj_dauc_43891.md) může upřesnit
  zařazení převodu derivátového práva.
- [Výklady Poradce k derivátům a kurzovým rozdílům](backlog/backlog_zdroj_poradce_2026.md) — potvrdí
  zařazení derivátů, čtení písm. r) u kurzových rozdílů a riziko krytého callu.

## Sledovat

- [Přirážka a zálohy v přiznání za rok 2027](backlog/backlog_epo_prirazka_2027.md) — čeká na zpřístupnění přiznání za rok 2027 v EPO.
- [Přehled ČSSZ za rok 2026](backlog/backlog_formulare_2026.md) — ověřit pojistné po zpřístupnění přehledu. Obě přiznání v EPO už jsou ověřená.
- [Srovnání s OECD za rok příjmů 2026](backlog/backlog_oecd_rok_2026.md) — čeká na vydání *Taxing Wages 2027*.
- [Termíny roku 2027 podle daňového kalendáře Finanční správy](backlog/backlog_kalendar_fs_2027.md) — čeká, až Finanční správa kalendář na rok 2027 naplní.
- [Hrubé srovnání s modelem EUROMOD](backlog/backlog_euromod_cz_2026.md) — čeká na stabilní vydání se systémem `CZ_2026` a minimem po novele č. 90/2026 Sb.

## Plánováno

- [Rozplánovat spotřební a energetické daně](backlog/backlog_plan_spotrebni_energeticke.md)
- [Rozplánovat ostatní povinné odvody a poplatky](backlog/backlog_plan_ostatni_odvody.md)

## Správa položek

Každá položka má stálé ID `backlog_<slug>`. Soubor `backlog/<id>.md` popisuje výchozí stav,
rozsah, způsob ověření a zdroje. V oddílu [Sledovat](#sledovat) uveď, na jaký podklad čekáme.
V oddílu [Placené zdroje](#placené-zdroje) uveď, co má zdroj rozhodnout.
Do oddílu [Plánováno](#plánováno) patří obecná témata k případnému rozpracování.

Při implementaci postupuj podle [návodu k pravidlu](doc/vyvoj.md#jak-přidat-pravidlo). U každého výpočtu vyznač
podporovaná období v letech 2023–2027 a změny během roku. Odkazy v zadání ukazují výchozí ustanovení.
Pravidla, citace a důkazy patří do Leanu. Uprav i [hranice modelu](doc/hranice-modelu.md), příklady a dotčená rozhraní.
Vnější výsledky dokládej podle [pravidel ověření](doc/overeni.md#formát-záznamu). Pracuj se syntetickými údaji
a nic neodesílej. Dokončený úkol musí projít `just check`.

Pokud do etapy patří jen část zadání, po jejím dokončení ponech zbytek pod stejným ID a odkaz
na něj přesuň do oddílu [K posouzení](#k-posouzení). Po dokončení celého úkolu odstraň odkaz i soubor v jednom commitu.
Každé ID přiděl jen jednou. Historii položky dohledáš příkazem `git log -S '<id>' -- BACKLOG.md`.
