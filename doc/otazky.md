# Výkladové otázky a rozhodnutí

[Dokumentace](README.md) · [Jak číst výsledky](vystup.md) · [Hranice modelu](hranice-modelu.md) · [Ověření](overeni.md)

[Rychlý přehled](#rychlý-přehled) · [Výklady v dokladu](#výklady-v-dokladu) · [Správa otázek](#správa-otázek)

U otevřených otázek uvádíme volbu modelu a její dopad. Vyřešené otázky uchováváme s datem rozhodnutí a zdrojem.

## Rychlý přehled

Stav popisuje výkladovou otázku v projektu. Shodu s konkrétním formulářem uvádíme zvlášť
v [přehledu ověření](overeni.md#pokrytí-podle-roku). Název otázky odkazuje na její zdůvodnění.

| Otázka | Stav | Dopad a další ověření |
| --- | --- | --- |
| <a name="1-příjem-podle--6-nebo-7-pro-nárok-na-daňový-bonus--35c-odst-4"></a>[1. Příjmy pro bonus](otazky/otazka_dpfo_prijmy_pro_bonus.md) | Otevřeno | U směsi mzdy a podnikání model příjmy sčítá. Ověřit podmínku pro každou složku. |
| <a name="2-co-se-počítá-do-limitu-100-000-kč-u-cenných-papírů-a-kryptoaktiv--4-odst-1-písm-t-a-zj"></a>[2. Úhrn prodejů](otazky/otazka_dpfo_uhrn_prodeju.md) | Částečně vyřešeno | Pořadí testů je doloženo u cenných papírů. Zbývají kryptoaktiva a vyloučené převody. |
| <a name="3-slevy-podle--35ba-snižují-daň-nejvýš-na-nulu"></a>[3. Mez slev](otazky/otazka_dpfo_slevy_do_nuly.md) | Vyřešeno | Běžné slevy sníží daň nejvýše na nulu. |
| <a name="4-základ-pro-2--a-30--u-darů--15-odst-1"></a>[4. Limity darů](otazky/otazka_dpfo_limity_daru.md) | Vyřešeno | Podkladem je základ z řádku 42. Přesnost řeší otázka 9. |
| <a name="5-kryptoaktiva-jako-druh-příjmu-v--10"></a>[5. Ztráty z kryptoaktiv](otazky/otazka_dpfo_ztraty_krypto.md) | Otevřeno | Model počítá kryptoaktiva a převody derivátových práv. Ověřit, které další převody tvoří stejný druh příjmu. |
| <a name="6-které-znění-platí-pro-rok-2026"></a>[6. Znění roku 2026](otazky/otazka_zneni_2026.md) | Vyřešeno | U změny důchodového minima se roční výpočet a předepsané zálohy řídí přechodným ustanovením. |
| <a name="7-osiřelý-odkaz-v--35c-odst-7"></a>[7. Odkaz na zrušený strop](otazky/otazka_dpfo_strop_bonusu.md) | Otevřeno | Strop bonusu se neuplatní. Zbývá dohledat, proč odkaz v zákoně zůstal. |
| <a name="8-souběh-starých-a-nových-úvěrů-na-bydlení--15-odst-4"></a>[8. Úroky ze dvou úvěrů](otazky/otazka_dpfo_soubeh_uveru.md) | Částečně vyřešeno | Ověřit krácení společného stropu při souběhu dvou režimů po část roku. |
| <a name="9-přesnost-mezivýsledků-před-zaokrouhlením-základu--16-odst-2"></a><a name="další-ověření"></a><a name="strop-darů-v-přiznání-za-roky-2025-a-2026"></a><a name="výdaje-procentem-a-dopad-na-pojistné"></a>[9. Haléře v základu](otazky/otazka_dpfo_halere.md) | Částečně vyřešeno | `CzFixes` zaokrouhluje procentní výdaje podle EPO. Strop odpočtu darů model nezaokrouhluje, kontrola v EPO ano. |
| <a name="10-roční-pojistné-v-paušálním-režimu"></a>[10. Saldo v paušálním režimu](otazky/otazka_pausal_saldo.md) | Částečně vyřešeno | Při plné úhradě stejného pásma je saldo nulové. Zbývá přesné rozúčtování mezi pojistná. |
| <a name="11-rozdělení-základu-bez-započteného-měsíce"></a>[11. Měsíce pro rozdělení](otazky/otazka_socialni_nula_mesicu.md) | Otevřeno | Při nenulovém základu a nulovém jmenovateli výpočet skončí chybou. |
| <a name="12-poslední-známá-daňová-povinnost-pro-zálohy--38a"></a>[12. Zálohy na daň](otazky/otazka_dpfo_zalohy.md) | Otevřeno | Zvýhodnění na děti může změnit počet záloh. Zbývá mj. přirážka za rok 2027. |
| <a name="13-posun-splatnosti-zdravotního-pojistného-na-pracovní-den"></a>[13. Splatnost zdravotního pojistného](otazky/otazka_zdravotni_splatnost.md) | Otevřeno | Posun na pracovní den mění termín. Praxe pojišťoven posun podporuje. |
| <a name="14-příjmy-podle--6-odst-4-a-povinnost-podat-přiznání-od-roku-2027--38g"></a>[14. Dohody v roce 2027](otazky/otazka_dpfo_dohody_2027.md) | Otevřeno | Zahrnutí některých příjmů do limitu může změnit povinnost podat přiznání. |
| <a name="15-zaokrouhlení-a-přechod-na-plátcovství-dph"></a>[15. Přechod na DPH](otazky/otazka_dph_inkaso_pri_registraci.md) | Otevřeno | Rozdělení DPH mezi dílčí úhrady a přenos haléřů do ročního výsledku. |
| <a name="16-celé-koruny-u-zahraničního-zápočtu"></a>[16. Zahraniční zápočet](otazky/otazka_dpfo_zapocet_koruny.md) | Otevřeno | Jak z přepočtených částek s haléři určit celé Kč pro příjmy, výdaje a zaplacenou daň? |
| <a name="17-deriváty-v--10"></a>[17. Deriváty v § 10](otazky/otazka_dpfo_zdaneni_derivatu.md) | Otevřeno | Které obchody lze spojit, kdy uplatnit výdaj a kam patří prémie při vypořádání akciemi? |
| <a name="18-odkaz-na-písm-q-u-kurzových-rozdílů--10-odst-4-a-5"></a>[18. Kurzové rozdíly v § 10](otazky/otazka_dpfo_kurzove_rozdily.md) | Otevřeno | Odkazy v odst. 4 a 5 po přeznačení písmen míří na zaměstnanecké opce. Platí zbytkové písm. r)? |
| <a name="19-měsíc-ve-kterém-se-identifikovaná-osoba-stane-plátcem"></a>[19. Identifikovaná osoba a plátce](otazky/otazka_dph_io_platce.md) | Otevřeno | Jedno, nebo dvě přiznání za měsíc přechodu? Mění platbu, ne výši daně a odpočtu. |
| <a name="20-souběh-dvou-slev-zaměstnance-u-téhož-plátce--23o"></a>[20. Dvě slevy zaměstnance](otazky/otazka_socialni_soubeh_slev.md) | Otevřeno | Kdo má u téhož plátce vedle sezónní dohody i jinou práci, může mít slevu vyšší, než ukáže model. Při odměně nad limitem naopak i nižší. |
| <a name="21-bonus-a-samostatná-záloha-od-roku-2027--35d-odst-5"></a>[21. Bonus a samostatná záloha](otazky/otazka_mzdy_bonus_zaloha.md) | Otevřeno | Model bonusem snižuje úhrn všech záloh ze mzdy. Ověřit, zda FÚ přijme snížení i u zálohy podle § 6 odst. 4. |
| <a name="22-splatnost-úrazového-pojištění-o-víkendu"></a>[22. Úrazové pojištění o víkendu](otazky/otazka_urazove_splatnost.md) | Otevřeno | Model splatnost neposouvá. Posun by termín odložil o jeden nebo dva dny, výši pojistného nemění. |
| <a name="23-příspěvek-na-spoření-při-více-vztazích-u-zaměstnavatele"></a>[23. Příspěvek při více vztazích](otazky/otazka_sporeni_vice_vztahu.md) | Otevřeno | Model směny i základy u zaměstnavatele sčítá. Samostatné posouzení může příspěvek snížit nebo zrušit. |
| <a name="24-lhůta-pro-zaplacení-u-nákupů-před-rokem-2027--74b"></a>[24. Lhůta u starších nákupů](otazky/otazka_dph_lhuta_uhrady_2027.md) | Otevřeno | Nákupům z doby před rokem 2027 model nechává šest měsíců. Jiné čtení by odpočet vrátilo až o tři měsíce dřív. |
| <a name="25-vrácený-odpočet-z-nezaplacené-faktury-v-dani-z-příjmů"></a>[25. Vrácený odpočet a daň z příjmů](otazky/otazka_dph_odpocet_naklady.md) | Otevřeno | Model náklady nemění. Rozdíl nastane u dluhu, který trvá přes konec roku. |
| <a name="26-faktura-vystavená-před-dodáním-zboží-z-eu--22-a--25"></a>[26. Faktura před dodáním zboží z EU](otazky/otazka_dph_predcasna_faktura.md) | Otevřeno | Model přizná zboží už k předčasné faktuře. Jiné čtení posune daň i odpočet na dobu po dodání, výši nemění. |
| <a name="27-limit-malé-pohledávky-po-částečné-úhradě--46"></a>[27. Malá pohledávka po částečné úhradě](otazky/otazka_dph_mala_pohledavka.md) | Otevřeno | Model porovnává s limitem nezaplacený zbytek. Jiné čtení by opravu po dvou výzvách u větší faktury nedovolilo. |
| <a name="28-platba-po-snížení-odpočtu-z-obou-důvodů--74b"></a>[28. Platba po snížení z obou důvodů](otazky/otazka_dph_obnova_odpoctu.md) | Otevřeno | Model platbou obnoví nejdřív odpočet vrácený kvůli lhůtě. Jiné čtení by část zvýšení odložilo do doručení opravného dokladu. |
| <a name="29-záloha-na-zboží-prodané-do-jiného-státu-eu--24a"></a>[29. Záloha na zboží do EU](otazky/otazka_dph_oss_zaloha.md) | Otevřeno | Model zálohu nepřizná a celý prodej zařadí do čtvrtletí dodání. Jiné čtení by část daně přesunulo do dřívějšího přiznání OSS. |
| <a name="30-den-srážky-z-podílu-o-víkendu--38d"></a>[30. Den srážky o víkendu](otazky/otazka_dppo_srazka_vikend.md) | Otevřeno | Model den srážky neposouvá a odvod čeká o měsíc dřív. Výše daně se nemění. |
| <a name="31-jiné-podnikání-v-části-zemědělské-jednotky--11a"></a>[31. Podnikání v zemědělské jednotce](otazky/otazka_dnv_zemedelska_jednotka.md) | Otevřeno | Model podle pokynů daň nezvyšuje. Podle zákona by mohla být vyšší o 14,50 Kč za 1 m² upravené plochy. |
| <a name="32-osvobození-zemědělského-pozemku-u-stavebního-pozemku--4"></a>[32. Stavební pozemek na orné půdě](otazky/otazka_dnv_stavebni_pozemek.md) | Otevřeno | Model osvobození vyhláškou u stavebního pozemku nepřijme. Podle textu zákona by daň z něj mohla odpadnout. |
| <a name="33-konec-lhůty-pro-přihlášku-do-oss-o-víkendu--110p"></a>[33. Přihláška do OSS o víkendu](otazky/otazka_dph_oss_prihlaska.md) | Otevřeno | Model poslední den lhůty neposouvá. Po něm registrace začne až dalším čtvrtletím a prodeje do té doby se daní přímo ve státech zákazníků. |
| <a name="34-ztráta-z-minulých-let-a-solidární-zvýšení-v-roce-2020--16a"></a>[34. Ztráta a solidární zvýšení](otazky/otazka_dpfo_solidarni_zvyseni.md) | Částečně vyřešeno | Rok 2020: ztrátu z minulých let model odečte podle rozsudku NSS, pokyny k přiznání ji pomíjejí. Zbývá určit, jak ji rozdělit mezi § 7 a § 8 až 10. |
| <a name="35-pojistné-zaměstnavatele-a-konec-lhůty-o-víkendu--24-odst-2-písm-f"></a>[35. Pojistné zaplacené po víkendu](otazky/otazka_dppo_pojistne_vikend.md) | Otevřeno | Model den neposouvá. Pojistné zaplacené v pondělí po víkendovém konci lhůty uzná až v dalším období. |
| <a name="36-zápočet-zahraniční-daně-a-daňový-bonus--35c-odst-3"></a>[36. Zápočet a daňový bonus](otazky/otazka_dpfo_zapocet_bonus.md) | Otevřeno | Model odečte zápočet před slevami podle formuláře. Doslovné čtení by dalo nižší nebo žádný bonus. |
| <a name="37-období-souhrnného-hlášení-a-den-dodání-zboží--102"></a>[37. Souhrnné hlášení a den dodání](otazky/otazka_dph_souhrnne_hlaseni.md) | Otevřeno | Model přejde na měsíční hlášení podle dne, ke kterému se dodání přiznává. Jiné čtení by přešlo podle dne dodání, tedy i o čtvrtletí dřív. Daň se nemění. |
| <a name="38-příspěvek-na-spoření-oznámený-už-v-roce-2025--4"></a>[38. Příspěvek oznámený v roce 2025](otazky/otazka_sporeni_oznameni_2025.md) | Otevřeno | Model k oznámení z roku 2025 nepřihlíží. Jiné čtení by příspěvek přiznalo už za leden 2026. |
| <a name="39-pojistné-zaměstnavatele-při-přechodu-na-hospodářský-rok--24-odst-2-písm-f"></a>[39. Pojistné při přechodu na hospodářský rok](otazky/otazka_dppo_hospodarsky_rok.md) | Otevřeno | Model uzná jen pojistné zaplacené do konce měsíce po skončení období. Jiné čtení dává čas až do termínu přiznání. |
| <a name="40-konec-lhůty-pro-odpočet-dph-o-víkendu--73-a--74b"></a>[40. Odpočet DPH a víkend na konci lhůty](otazky/otazka_dph_odpocet_vikend.md) | Otevřeno | U nároků z roku 2026 model nabízí odpočet naposledy za listopad 2028. Jiné čtení by přidalo prosinec. |
| <a name="41-výdaje-u-první-splátky-za-podíl--10-odst-5"></a>[41. První splátka za podíl](otazky/otazka_dpfo_splatka_podilu.md) | Otevřeno | Model od splátky odečte jen poměrnou část výdajů. Jiné čtení by v roce první splátky odečetlo víc a daň by mohla odpadnout. |
| <a name="42-roční-maximum-sociálního-pojistného-u-více-zaměstnavatelů--15a"></a>[42. Roční maximum u více zaměstnavatelů](otazky/otazka_socialni_maximum_platci.md) | Otevřeno | V modelu přestane srážet i odvádět ten zaměstnavatel, u kterého mzda maximum přesáhne. Podle jiného čtení by oba odváděli z celé mzdy a svou část by firma zpět nedostala. |
| <a name="43-sleva-zaměstnavatele-nad-ročním-maximem--7b"></a>[43. Sleva nad ročním maximem](otazky/otazka_socialni_sleva_maximum.md) | Otevřeno | Model počítá slevu 5 % jen z části mzdy, ze které se ještě platí pojistné. Jiné čtení dává slevu vyšší. |
| <a name="44-záloha-osvč-na-zdravotní-pojištění-pod-letošním-minimem--8"></a>[44. Zdravotní záloha pod minimem](otazky/otazka_zdravotni_minimum_zalohy.md) | Částečně vyřešeno | Model žádá aspoň letošní minimální zálohu jako VZP. Podle textu zákona by stačila nižší záloha z loňska. Roční pojistné se nemění. |
| <a name="45-roční-maximum-a-úrazové-pojištění--12-vyhlášky-č-1251993-sb"></a>[45. Roční maximum a úrazové pojištění](otazky/otazka_urazove_maximum.md) | Částečně vyřešeno | Model podle obou pojišťoven roční maximum neuplatní. Doslovné čtení by pojistné u vysokých mezd snížilo. |
| <a name="46-novela-dph-z-roku-2021-a-starší-nákupy-čl-ii-bod-1-zákona-č-3552021-sb"></a>[46. Novela DPH z roku 2021](otazky/otazka_dph_nakupy_2021.md) | Otevřeno | Kdo zrušil registraci od října 2021, vrací v modelu odpočet i z nezaplacených nákupů z doby před červencem 2021. Podle jiného čtení by ho vracet nemusel. |
| <a name="47-staré-faktury-zaplacené-v-paušálním-režimu--2a"></a>[47. Staré faktury v paušálním režimu](otazky/otazka_pausal_stare_faktury.md) | Otevřeno | Faktury zdaněné už za rok před vstupem počítáme při zaplacení do pásma. Jiné čtení by někomu dovolilo nižší pásmo. |
| <a name="48-lhůta-pro-přihlášku-k-dph-po-plnění-s-nárokem--94-odst-2"></a>[48. Lhůta pro přihlášku k DPH](otazky/otazka_dph_lhuta_prihlasky.md) | Částečně vyřešeno | Model ji počítá od překročení obratu stejně jako Finanční správa. Podle textu zákona by mohla skončit dřív, než povinnost vznikla. |

## Výklady v dokladu

K otázkám 9, 10 a 12 uvádí strojový doklad u dotčených variant výklady `gift.precision`, `flat-expenses.precision`,
`flat-rent.precision`, `flat-tax.rounding`, `flat-paid.balance`, `foreign-credit.base` a `advances.liability`. Seznam
`korekce` odděleně popisuje změněné hodnoty, jejich důvod a doklad za dané období. [Formát dokladu](vystup.md#doklad-v-json)

## Správa otázek

Každá otázka má stálé číslo a ID `otazka_<slug>`. Pro novou otázku zvolte další číslo a krátký, dosud nepoužitý
slug podle tématu. Pište malými písmeny bez diakritiky a slova oddělujte podtržítky, například `dpfo_limity_daru`.

Do hlavního nadpisu souboru `doc/otazky/otazka_<slug>.md` patří jen název otázky. Na řádek pod něj dejte odkaz
na přehled, číslo, stav a ID zapsané jako kód. Do tabulky vložte odkaz na soubor, stav a stručný dopad.
Při změně stavu aktualizujte obě místa. Číslo a ID zachovejte i po vyřešení otázky.
