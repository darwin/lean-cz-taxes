# Dostal se dar do přiznání?

Programátorka podniká na hlavní činnost. Za rok 2026 přijala 1 750 000 Kč a uplatňuje výdaje 60 %. Zálohy na daň
neplatila, protože rok předtím vydělala málo. V únoru poslala potvrzení o daru. Příběh i částky jsou smyšlené.

```alenka
verze 1
rok 2026

varianta "Podklady klientky"
    osvc.zivnost = 1 750 000 Kč zdroj "Evidence příjmů"
    osvc.vydaje = pausal
    pojistne.zdravotniMinimumMesicu = 12
    pojistne.duchodoveHlavniMesicu = 12
    odpocty.dary = 20 000 Kč zdroj "Potvrzení o daru"
    platbyDane.srazeneZalohy = 0 Kč
```

V [přiznání](../epo-bez-daru.xml) dar chybí, i když v něm všechny součty sedí.
[Jak na to přijdete](../../doc/pro-danare.md#před-podáním-co-v-přiznání-chybí)
