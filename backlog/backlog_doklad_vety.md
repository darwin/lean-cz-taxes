# [backlog_doklad_vety] Věty k použitým pravidlům v dokladu

[Doklad v JSON](../doc/vystup.md#doklad-v-json) uvádí k výsledku `deklarace`, `pravidla`, `vyklady` a `korekce`.
Dokázané věty v něm chybějí. Čtenář, který výsledek obhajuje, tak nerozliší vlastnost dokázanou pro všechny
vstupy od částky spočítané pro jeden.

- Ke každé použité deklaraci vypsat věty, které se jí týkají, s názvem, umístěním a druhem: obecná věta
  s proměnnými, nebo konkrétní příklad ověřený výpočtem.
- U věty uvést, zda platí jen pro [čistý výpočet, nebo i po korekcích](../doc/vysledky.md#čistý-výpočet-a-výpočet-podle-formuláře).
  Vrstva [`CzTax`](../CzTax/README.md), která čte vstup, vlastní věty nemá a doklad to má říct.
- Vazbu věty na deklarace odvodit strojově z Leanu, ne z ručně vedeného seznamu. Stejný údaj ukázat
  v [textovém dokladu a zprávě](../doc/nastroje.md).
- Testem ověřit, že každá jmenovaná věta existuje a že varianta s korekcí nevydává větu čistého modelu za důkaz
  svého výsledku.
