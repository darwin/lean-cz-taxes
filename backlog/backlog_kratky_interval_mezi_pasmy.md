# [backlog_kratky_interval_mezi_pasmy] Tříkorunový interval při souběhu hranic paušálního pásma

- `python3 tools/goal_seek.py vstup.json --pole osvc.remeslo --od 749200 --do 750200 --castka odvody --cil 110000` vrátí prázdné `intervaly`. Po doplnění `--krok 1` najde 750 000 až 750 002 Kč včetně. [Návod](../doc/vstup.md#L224) vykládá prázdný výsledek jako neexistenci řešení.
- Při 749 999 Kč ještě celkové příjmy nepřesahují milion. Při 750 003 Kč už řemeslo tvoří 75 % příjmů. Na obou stranách jsou odvody 109 928 Kč, uvnitř 113 880 Kč. [Vyhledávání změn](../tools/scan.py#L136-L188) může přehlédnout oba přechody, pokud mají okraje i střed vzorku stejný stav. [Profil příjmu](../tools/income_profile.py) tu uvádí jediný konstantní úsek, ačkoliv [návod](../doc/vstup.md#L236) slibuje nalezení změn hranic při každém kroku.
- Rozdělit zkoumaný rozsah i v místech možných změn pásem a podílů příjmů. Kde nelze zaručit úplnost, označit výsledek jako přibližný a odlišit ho od prokázaného prázdného výsledku.
- Porovnat výchozí krok s průchodem po koruně pro různé posuny začátku intervalu. V profilu ověřit oba skoky, v hledání i opačnou nerovnost a oba sousední body.
- Zdroj položky je revize `3dcce33` z 12. 12. 2026. Odhad pracnosti je střední až větší.

**`vstup.json`**

```json
{
  "rok": 2026,
  "varianty": [{"osvc": {"jine": 250001, "remeslo": 749200}, "pausalniRezim": {"pasmo": 1}}]
}
```
