# Tuzemská služba s DPH v roce 2026

Jako plátce chci spočítat DPH z jedné tuzemské služby v běžném režimu bez záloh.
Z dokladu opíšu cenu v Kč a uvedu, zda už zahrnuje daň. Data zapíšu ve tvaru DD.MM.RRRR.
Pro výpočet použiji příkaz `dph`. Platby, nákupy ani odpočty zatím v evidenci nemám.

```alenka
verze 1
rok 2026

varianta "Poskytnutá služba"
    dph.platceOd = ?                  # den vzniku plátcovství
    dph.prodeje.sluzba:
        druh = sluzba
        datum = ?                     # den uskutečnění plnění
        cena = ?
        sDani = ?                     # ano, nebo ne
        sazba = ?                     # procenta podle dokladu
        zarazeni = ?                  # popis služby a důvod volby sazby
        puvod = ?                     # odkaz na vlastní podklad, například číslo faktury
```
