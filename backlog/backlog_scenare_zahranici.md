# [backlog_scenare_zahranici] Zahraniční holdingy a fondy v plánu českého rezidenta

[Společník](../examples/scenare/spolecnik.md) může zadat vlastní zahraniční dividendu.
[Propojené výplaty](../doc/hranice-modelu.md#propojené-roční-plány) zatím předpokládají české subjekty.

- U každého článku řetězce zachytit právní formu, daňovou rezidenci, roli a skutečného příjemce.
  U zahraničního fondu vyžádat doloženou klasifikaci. Při nejasnosti zachovat známé platby
  a označit, které výsledky nelze porovnat.
- Pro každý převod evidovat stát zdroje, měnu, kurz, srážku a doložené smluvní podmínky.
  Firemní příjmy propojit s [úkolem pro zahraniční podíly v DPPO](backlog_dppo_podily.md)
  a osobní s [výpočtem zápočtu v DPFO](../doc/vstup/prijmy.md#zahraniční-příjmy-a-zápočet).
- Ověřit zahraniční dceru české matky, českou dceru zahraniční matky a plnění ze zahraničního fondu.
  Zkontrolovat přiřazení srážky správnému příjemci. Při chybějícím podkladu v jedné větvi zachovat
  nezávislou českou výplatu a vyloučit neúplné výsledky z pořadí.
