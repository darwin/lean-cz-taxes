# [backlog_2024_overeni] EPO a nezávislé ověření výsledků za rok 2024

[Přehled podle roku](../doc/overeni.md#pokrytí-podle-roku) už zahrnuje tabulku ČSSZ, paušální zálohy
a vybrané lhůty. U DPPO máme výukový příklad pro pozdější rok se stejnými sazbami.
Stále chybí přímé porovnání s formuláři za rok 2024.

Podle [pravidel ověření](../doc/overeni.md) porovnat syntetické případy s dobovými přiznáními,
přehledy a publikovanými příklady. Uložit skutečně zobrazené hodnoty a oddělit odchylky a nepokryté části.
Nepoužívat osobní údaje a nic neodesílat.

- U plného a zkráceného [přiznání DPFO](../doc/epo.md) ověřit mapu řádků, přílohy a pracovní XML.
  Samostatně doložit zaokrouhlení výdajů podle § 7 a § 9 a koeficientu zahraničního zápočtu.
  Vyzkoušet mimo jiné vedlejší činnost s příjmem ze živnosti 263 799 Kč a 60% výdaji.
  [Test odchylky](../tests/test_cli.py) ukazuje, že na tomto vstupu rozhoduje zaokrouhlení
  o účasti na pojištění. Výsledek EPO pro rok 2024 teprve zaznamenat.
- Ověřená období korekcí v CzFixes rozšířit až podle záznamů formuláře. Chybějící dobové formuláře
  evidovat v oddílu Sledovat s konkrétním podkladem a datem kontroly.
- Obnovit přehled pokrytí včetně pojistného, dohod, firem, DPH a termínů. Ověřit oba tvary příkazů,
  pracovní XML, dokumentaci a celý běh `just check`.
