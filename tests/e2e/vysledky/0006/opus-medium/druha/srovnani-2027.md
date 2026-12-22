# Rok 2027 bez zbylé ztráty a s ní

Příloha k [plánu](plan.md). Zůstatek ztráty 30 000 Kč je převzatý z výsledku roku 2026 v plánu.
Při změně částek v plánu je potřeba upravit i tento soubor.

```berne
verze 1
rok 2027
varianta "Bez ztráty"
    zamestnani = 600 000 Kč
    osvc.zivnost = 300 000 Kč
    osvc.vydaje = "skutecne"
    osvc.skutecneVydaje = 200 000 Kč
    pojistne.zdravotniMinimumMesicu = 0
    pojistne.duchodoveVedlejsiMesicu = 12

varianta "Se ztrátou" z "Bez ztráty"
    drivejsiZtraty = [{"rok": 2025, "zustatek": 30000, "uplatnit": 30000}]
```
