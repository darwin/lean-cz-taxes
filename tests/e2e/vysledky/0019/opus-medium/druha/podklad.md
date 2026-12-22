# Společné údaje: Magda a Jeřáb

Česká s.r.o. Jeřáb patří po celou dobu ze 100 % Magdě, na kapitálu i na zisku.
Magda je česká daňová rezidentka se základní slevou na poplatníka. Mzdu ani jiné příjmy nemá.
Firma nevyplácí mzdy a nerozděluje zisk. Údaje jsou syntetické a pocházejí ze zadání.

Tento soubor sdílejí oba roky. Změna, která se týká jen jednoho roku, patří do souboru toho roku.

```berne
verze 1

osoba magda Magda
    zamestnani = 0 zdroj "Zadání Magdy"

firma jerab Jeřáb
    ucast.magda.podilNaKapitalu = 100 %
    ucast.magda.podilNaZisku = 100 %
    vyplataZisku = 0 zdroj "Zadání Magdy"
```
