# [backlog_scenare_epo] Přiznání vybrané osoby v EPO

[Příkazy EPO](../doc/epo.md) dnes nepřijímají propojený plán. Samotný filtr subjektu v přehledu
ponechává ve výstupních datech i ostatní osoby.

- Pro návod, pracovní XML i kontrolu přiznání vyžádat přesně jednu osobu s vlastním výpočtem a jednu variantu.
  Použít její roční doklad po rozdělení nároků a spojení všech zaměstnání.
- Přes [mapu řádků](../tools/epo_fields.py) předat jen údaje potřebné pro dané přiznání.
  Odmítnout výběr celé domácnosti, osoby pouze v evidenci a nejednoznačné či neúplné zadání.
- V [plánu rodičů](../examples/scenare/dite.md) vyměnit uplatňujícího rodiče. Obě přiznání porovnat
  s jednotlivými vstupy, zkontrolovat výskyt dítěte právě u jednoho rodiče a vyloučit únik příjmů
  druhého rodiče do XML. [Ověřit pracovní XML](../doc/overeni.md#kontrola-pracovního-xml) bez odeslání.
