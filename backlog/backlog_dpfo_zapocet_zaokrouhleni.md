# [backlog_dpfo_zapocet_zaokrouhleni] Zaokrouhlení přepočtených částek u zápočtu zahraniční daně

Položka `zapocetZahranicniDane` přijímá `prijem` i `dan` jen v celých Kč, stejně jako řádky 321 a 323 přílohy č. 3
ve schématu EPO. Částky přepočtené z cizí měny na celé koruny nevyjdou a směr zaokrouhlení změní zápočet
až o korunu na stát. [Popis vstupu](../doc/vstup/prijmy.md#zahraniční-příjmy-a-zápočet) postup neuvádí.

- Dohledat oporu pro zaokrouhlení příjmu a zaplacené daně v pokynech k příloze č. 3 a v
  [§ 38 ZDP](../sources/esbirka/sb-1992-586/2026-08-01.md#-38) a postup doplnit do popisu vstupu.
- Bez jednoznačné opory zapsat [výkladovou otázku](../doc/otazky.md) a u pole uvést, kterou možnost model očekává.
- Chybovou hlášku u částky s haléři doplnit o odkaz na tento postup.
