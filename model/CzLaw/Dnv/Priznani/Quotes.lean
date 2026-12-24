import CzLaw.Quote
import CzLaw.Dnv.Priznani.Theorems

/-! Citace k priznani a placeni dane z nemovitych veci. -/

namespace CzLaw.Dnv.Priznani

private def act := "sb-1992-338_2027-01-01"

def quotes : List Quote := [
  ⟨.rule, [``filing, ``filingDay], act, "norma/cast_6/par_13a/odst_1",
    "(1) Daňové přiznání je poplatník povinen podat příslušnému správci daně do 31. ledna zdaňovacího období. Daňové přiznání se nepodává, pokud je poplatník podal na některé z předchozích zdaňovacích období nebo daň byla stanovena na některé z předchozích zdaňovacích období z moci úřední a ve srovnání s tímto předchozím zdaňovacím obdobím nedošlo ke změně okolností rozhodných pro stanovení daně. V tomto případě se daň vyměří ve výši poslední známé daně a za den vyměření daně a současně za den doručení tohoto rozhodnutí poplatníkovi se považuje 31. leden zdaňovacího období; správce daně nemusí daňovému subjektu výsledek vyměření oznamovat platebním výměrem, platební výměr nemusí obsahovat odůvodnění, založí se do spisu a nelze se proti němu odvolat. Na žádost daňového subjektu mu správce daně zašle stejnopis platebního výměru, a to do 30 dnů ode dne, kdy žádost obdržel. Dojde-li ve srovnání s předchozím zdaňovacím obdobím ke změně okolností rozhodných pro stanovení daně nebo ke změně v osobě poplatníka, je poplatník povinen daň do 31. ledna zdaňovacího období přiznat; v těchto případech lze daň přiznat buď podáním daňového přiznání nebo podáním dílčího daňového přiznání. V dílčím daňovém přiznání poplatník uvede jen nastalé změny a výpočet celkové daně."⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13a/odst_2",
    "(2) Dojde-li ve srovnání s předchozím zdaňovacím obdobím pouze"⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13a/odst_2/pism_a",
    "a) ke změně výše sazby daně pro nemovitou věc; to platí pouze, pokud se na ni použije sazba podle stejného ustanovení tohoto zákona, jako v předchozím zdaňovacím období,"⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13a/odst_2/pism_b",
    "b) ke změně průměrné ceny pozemku přiřazené ke stávajícím jednotlivým katastrálním územím podle § 5 odst. 1,"⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13a/odst_2/pism_c",
    "c) ke stanovení nebo ke změně koeficientu podle § 6 odst. 3 nebo 4 nebo podle § 11 odst. 4 až 6, inflačního koeficientu nebo místního koeficientu,"⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13a/odst_2/pism_f",
    "f) ke změně místní příslušnosti,"⟩,
  ⟨.rule, [``claimsRelief], act, "norma/cast_6/par_13a/odst_2/pism_d",
    "d) ke vzniku osvobození od daně podle § 4 odst. 1 písm. v), x) nebo z) nebo podle § 9 odst. 1 písm. w),"⟩,
  ⟨.rule, [``claimsRelief], act, "norma/cast_6/par_13a/odst_2/pism_e",
    "e) k zániku osvobození od daně uplynutím zákonem stanovené lhůty nebo uplynutím lhůty stanovené obecně závaznou vyhláškou nebo opatřením obecné povahy podle § 17a a předmět daně není ani částečně osvobozen od daně z jiného důvodu nebo"⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13a/odst_2/frag_2385905",
    "poplatník není povinen podat daňové přiznání nebo dílčí daňové přiznání ani sdělit tyto změny. Daň se stanoví ve výši poslední známé daně upravené o změny podle písmen a) až f)."⟩,
  ⟨.excluded, [``filingDay], act, "norma/cast_6/par_13a/odst_3",
    "(3) Zemřel-li poplatník v průběhu lhůty pro podání daňového přiznání, aniž by splnil povinnost ho podat, prodlužuje se tato lhůta o 2 měsíce. Bylo-li skončeno řízení o pozůstalosti v průběhu lhůty pro podání daňového přiznání, aniž by osoba spravující pozůstalost splnila povinnost ho podat, prodlužuje se tato lhůta o 2 měsíce."⟩,
  ⟨.excluded, [``filing], act, "norma/cast_6/par_13a/odst_4",
    "(4) Podá-li daňové přiznání jeden z poplatníků majících vlastnická nebo jiná práva k téže nemovité věci, považuje se tento poplatník za jejich společného zástupce, pokud si poplatníci nezvolí společného zmocněnce nebo nejde-li o případ podle odstavce 5."⟩,
  ⟨.rule, [``filing, ``filingDay], act, "norma/cast_6/par_13a/odst_9",
    "(9) Ztratil-li ten, kdo byl poplatníkem daně z nemovitých věcí, postavení poplatníka proto, že v průběhu zdaňovacího období se změnila vlastnická nebo jiná práva ke všem nemovitým věcem v územním obvodu téhož správce daně, které u něho podléhaly dani z nemovitých věcí, nebo tyto nemovité věci zanikly, je povinen oznámit tuto skutečnost správci daně nejpozději do 31. ledna následujícího zdaňovacího období."⟩,
  ⟨.excluded, [``filing], act, "norma/cast_6/par_13a/odst_10",
    "(10) Dojde-li ke změně ostatních údajů uvedených v daňovém přiznání, je poplatník povinen tyto změny oznámit správci daně do 30 dnů ode dne, kdy nastaly."⟩,
  ⟨.rule, [``lateFilingDay], act, "norma/cast_6/par_13a/odst_11",
    "(11) Nebylo-li do 31. prosince roku, ve kterém byl podán návrh na vklad práva vlastnického do katastru nemovitostí, kterým toto právo vzniká, rozhodnuto o jeho povolení, je poplatník povinen za nemovitou věc, která byla předmětem vkladu práva vlastnického podat daňové přiznání nejpozději do konce třetího kalendářního měsíce následujícího po kalendářním měsíci, v němž byl zapsán vklad práva vlastnického do katastru nemovitostí. Daňové přiznání poplatník podává na zdaňovací období následující po roce, v němž vznikly právní účinky vkladu. Povinnost podat daňové přiznání nevzniká, pokud daňové přiznání za nemovitou věc podal současný společný zástupce nebo společný zmocněnec."⟩,
  ⟨.rule, [``lateFilingDay], act, "norma/cast_6/par_13a/odst_12",
    "(12) Nepřešlo-li do 31. prosince zdaňovacího období vlastnické právo k nemovité věci prodané v dražbě, je poplatník za nemovitou věc povinen podat daňové přiznání nejpozději do konce třetího kalendářního měsíce bezprostředně následujícího po uplynutí kalendářního měsíce, v němž byly splněny podmínky pro nabytí vlastnického práva k nemovité věci vydražené v dražbě vydražitelem nebo předražitelem."⟩,
  ⟨.input, [``Changes], act, "norma/cast_6/par_13b/odst_1",
    "(1) Daň z nemovitých věcí se stanoví na zdaňovací období podle stavu k 1. lednu roku, na který je daň stanovována."⟩,
  ⟨.rule, [``claimsRelief], act, "norma/cast_2/par_4/odst_4",
    "(4) Poplatník daně uplatní nárok na osvobození od daně z pozemků podle odstavce 1 písm. d) až h), j), k), m), p), r), u), w) a y) v daňovém přiznání."⟩,
  ⟨.rule, [``claimsRelief], act, "norma/cast_3/par_9/odst_5",
    "(5) Poplatník uplatní nárok na osvobození od daně ze staveb a jednotek podle odstavce 1 písm. d) až f), k), m) až r), u) a v) v daňovém přiznání."⟩,
  ⟨.rule, [``payments], act, "norma/cast_6/par_15/odst_1",
    "(1) Daň z nemovitých věcí je splatná"⟩,
  ⟨.rule, [``payments], act, "norma/cast_6/par_15/odst_1/pism_a",
    "a) u poplatníků daně provozujících zemědělskou výrobu ve dvou stejných splátkách, a to nejpozději do 31. srpna a do 30. listopadu zdaňovacího období,"⟩,
  ⟨.rule, [``payments], act, "norma/cast_6/par_15/odst_1/pism_b",
    "b) u ostatních poplatníků daně ve dvou stejných splátkách, a to nejpozději do 31. května a do 30. listopadu zdaňovacího období."⟩,
  ⟨.rule, [``singleLimit, ``payments], act, "norma/cast_6/par_15/odst_2",
    "(2) Nepřesáhne-li roční daň z nemovitých věcí částku 5 000 Kč, je splatná najednou, a to nejpozději do 31. května zdaňovacího období. Ke stejnému datu lze daň z nemovitých věcí zaplatit najednou i při vyšší částce."⟩,
  ⟨.rule, [``collectedFrom, ``payments], act, "norma/cast_6/par_15/odst_3",
    "(3) Činí-li u jednoho poplatníka celková daň z nemovitých věcí nacházejících se v obvodu územní působnosti jednoho správce daně méně než 50 Kč a není-li dále stanoveno jinak, daňové přiznání nebo dílčí daňové přiznání se za podmínek uvedených v § 13a tohoto zákona podává, daň se stanoví, ale nepředepíše. Výsledek stanovení se poplatníkovi neoznamuje, pokud o to poplatník nepožádá."⟩,
  ⟨.rule, [``dueAfter, ``payments], act, "norma/cast_6/par_15/odst_5",
    "(5) Jsou-li důvody pro podání daňového přiznání podle ustanovení § 13a odst. 11 nebo odst. 12 nebo je-li prodloužena lhůta pro podání daňového přiznání, je daň z nemovitých věcí nebo její splátka, jejichž splatnost nastala před uplynutím lhůty pro podání daňového přiznání, splatná v poslední den lhůty pro podání daňového přiznání."⟩,
  ⟨.excluded, [``filing], act, "norma/cast_6/par_15a/frag_2385351",
    "Má-li poplatník povinnost podat daňové přiznání nebo dodatečné daňové přiznání a podá-li je po lhůtě pro jejich podání, aniž by byl správcem daně k tomu vyzván, nevzniká poplatníkovi povinnost uhradit pokutu za opožděné tvrzení daně."⟩,
  ⟨.excluded, [``payments], act, "norma/cast_6/par_16/frag_2385247",
    "Přesáhne-li při doměření daně roční daň z nemovitých věcí částku 5 000 Kč a poslední známá daň nepřesáhla tuto částku, část daně odpovídající poslední známé dani je splatná ve lhůtě splatnosti první splátky daně a doměřený rozdíl je splatný do 30. listopadu zdaňovacího období."⟩]

end CzLaw.Dnv.Priznani
