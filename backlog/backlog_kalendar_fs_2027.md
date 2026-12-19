# [backlog_kalendar_fs_2027] Termíny roku 2027 podle daňového kalendáře Finanční správy

- Daňový kalendář Finanční správy 11. 12. 2026 rok 2027 neobsahoval: měsíční přehled vracel pro měsíce roku 2027
  prázdnou odpověď. Hranice modelu proto uvádějí shodu jen s odvozeným kalendářem třetí strany. [Lhůty a splatnost](../doc/hranice-modelu.md#lhůty-a-splatnost)
- Při další kontrole 12. 12. 2026 zobrazila stránka kalendáře interní chybu serveru. [Roční CSV 2027](https://financnisprava.gov.cz/App/DanovyKalendar/KalendarCsvExport.aspx?year=2027&month=0&lang=cs) i všech dvanáct
  měsíčních exportů obsahovaly jen záhlaví. Totéž vrátil kontrolní export za rok 2026, takže dostupnost termínů pro rok
  2027 nelze z této odpovědi určit. Při dalším pokusu nejprve ověřit, že funguje kontrolní rok.
- Po naplnění kalendáře porovnat s příkazem `terminy` lhůty přiznání za rok 2026, splatnost záloh na daň, paušálních
  záloh a lhůtu oznámení k paušálnímu režimu. Dny doplnit do záznamu [`fs-danovy-kalendar.json`](../validation/priklady/fs-danovy-kalendar.json), který nese roky 2025 a
  2026.
- Větu o kalendáři třetí strany v hranicích modelu nahradit odkazem na úřední kalendář a dnem ověření.
- Zdroj položky je návrh Claude Fable 5.2 z 11. 12. 2026. Odhad pracnosti je malý po zveřejnění. [Daňový kalendář](https://financnisprava.gov.cz/cs/danovy-kalendar)
