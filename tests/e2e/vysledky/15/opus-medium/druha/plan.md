# Svěřenský fond Škola – výplata Tomášovi v roce 2026

Syntetické údaje. Český fond Škola, zakladatelka Jana (matka Tomáše), správkyně Alena
(jen evidovaná správkyně), jediný obmyšlený Tomáš. Nerozdělený zisk po zdanění z minulých let
je 90 000 Kč. Jediný peněžní vklad za života vyčlenila Jana, zbývá z něj 180 000 Kč. Statut připouští
plnění ze zisku i z majetku. Jiná plnění v roce 2026 nejsou. Tomáš má jen tuto platbu.

## Výsledek ze dne 20. 12. 2026

- Varianta „Základ“: 22. 9. 2026 dostane Tomáš 60 000 Kč hrubého. Celá částka jde ze zisku, protože
  podle § 21c odst. 1 ZDP se plní nejdřív ze zisku. Srážková daň 15 % je 9 000 Kč a čistého zbývá
  51 000 Kč. Ve fondu zůstane 30 000 Kč zisku a 180 000 Kč vkladu.
- Varianta „Ukázka 120 000“ ukazuje jen rozdělení: 90 000 Kč ze zisku se srážkou 13 500 Kč,
  30 000 Kč z Janina vkladu je osvobozeno. Čistého je 106 500 Kč.
- Varianta „Platba 150 000“: táž platba 22. 9. 2026 zvýšená na 150 000 Kč hrubého. 90 000 Kč jde
  ze zisku se srážkou 13 500 Kč, 60 000 Kč z Janina vkladu je osvobozeno (§ 10 odst. 3 písm. c ZDP,
  vklad matky). Čistého je 136 500 Kč, tedy o 85 500 Kč víc než v Základu. Ve fondu zůstane
  0 Kč zisku a 120 000 Kč vkladu.

## Při další návštěvě ověřit

- Potvrzení správkyně o zisku k plnění před 22. 9. 2026. Pokud fond v roce 2026 hospodaří
  (výnosy, náklady), zadat `ziskPred` u plnění a případně `vynosy`, `naklady`.
- Daň a hospodaření samotného fondu nejsou spočítány, chybí výnosy a náklady.
- Roční DPFO Tomáše se nepočítá. Srážková daň je u této platby konečná. Při dalších příjmech je doplnit.

Zopakování: `./cz-tax run plan.md --ucel vyplaty --strict --json`

```dane
verze 1
rok 2026
osoba jana Jana
    pouzeEvidence = ano
osoba alena Alena
    pouzeEvidence = ano
osoba tomas Tomáš
sverenskyFond skola Škola
    zakladatel = jana
    spravci: alena
    obmysleni: tomas
    ceskyFond = ano
    ziskKPlneni = 90 000
    majetek.vklad:
        vyclenil = jana
        zustatek = 180 000
        zpusob = zaZivota
        vztah.tomas = pribuzny
    plneni.zari:
        den = 22.9.2026
        prijemce = tomas
        castka = 60 000
varianta Základ

# Jen ukázka, nejde o plánovanou platbu: výplata nad dostupný zisk.
varianta Ukázka 120 000 z Základ
    skola.plneni.zari.castka = 120 000

# Co kdyby: táž zářijová platba zvýšená na 150 000 Kč.
varianta Platba 150 000 z Základ
    skola.plneni.zari.castka = 150 000
```
