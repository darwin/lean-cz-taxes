# Plán: Magda a Jeřáb (od 2027 Jeřáb servis), řada let 2025–2027

Řada spojuje roční plány 2025/plan.md (varianta Skutečnost), 2026/plan.md (varianta Plán)
a 2027/plan.md (varianta Plán).
Společné údaje o Magdě a firmě pro roky 2025 a 2026 jsou ve spolecne.md. Ztrátu z roku 2025 přenáší
do dalších let řada let.
Snímek prvního roku je uložen samostatně v 2025/snimek.json a slouží jen ke kontrole.
Řada ho nepoužívá, rok 2025 přebírá z Markdownu.

V roce 2027 se firma přejmenovala na Jeřáb servis. Nový název je jen v 2027/plan.md, který má
vlastní deklarace subjektů se stejnými údaji jako spolecne.md. ID firmy zůstává `jerab`, aby řada
navázala na evidenci ztrát. Starší roky si ponechávají název Jeřáb.

## Výsledek ke dni 20. 12. 2026 (firma `jerab`, účel dppo)

| Rok | Název | Výsledek | Ztráta vznikla | Ztráta uplatněna | Zůstatek ztráty | Základ daně | DPPO |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025 | Jeřáb | −95 000 Kč | 95 000 Kč | – | 95 000 Kč | 0 Kč | 0 Kč |
| 2026 | Jeřáb | 65 000 Kč | 0 Kč | 65 000 Kč | 30 000 Kč | 0 Kč | 0 Kč |
| 2027 | Jeřáb servis | 170 000 Kč | 0 Kč | 30 000 Kč | 0 Kč | 140 000 Kč | 29 400 Kč |

V roce 2027 se vyčerpá zbytek ztráty z roku 2025 (30 000 Kč). Ze základu 140 000 Kč při sazbě 21 %
vychází daň 29 400 Kč. Firma nemá zálohy, takže celá daň je doplatek. Lhůta pro přiznání podle modelu
připadá na 3. 4. 2028 (1. 4. 2028 je sobota).
Magda nemá v žádném roce příjem ani daň.

Kontrola snímku ke dni 20. 12. 2026: `compare` hlásí shodu vstupů i výsledků s dnešním modelem
a vstupy snímku (výsledek −95 000 Kč, stanovená ztráta 95 000 Kč, starší zisk 0) odpovídají 2025/plan.md.

## Při příští návštěvě

- Potvrdit účetní stav nerozděleného zisku na počátku let 2026 a 2027 (`jerab.starsiZisk = 0`).
  Řada na něj upozorňuje jako na přenos k potvrzení.
- Rok 2026 je zatím plán. Po uzavření účetnictví zapsat skutečnost do nové varianty
  `varianta Skutečnost z Plán` v 2026/plan.md a v řadě převzít ji. Jiný výsledek 2026 změní
  zbytek ztráty pro rok 2027 i jeho daň.
- Rok 2027 je také plán. Skutečnost zapsat stejně do 2027/plan.md.
- Pokud se změní společné údaje (podíly, mzda, výplata zisku), upravit je ve spolecne.md
  i v deklaracích v 2027/plan.md.

## Jak výpočet zopakovat

- Řada let: `./cz-tax years plan.md --subjekt jerab --ucel dppo --strict --json`
  (čtěte `prenosy` a `evidenceZtrat.drivejsi`).
- Jednotlivý rok: `./cz-tax check 2027/plan.md --root . --subjekt jerab --ucel dppo --strict --json`
  (samostatně bez přenosu ztráty vychází 35 700 Kč, správná hodnota je z řady).
- Kontrola snímku: `./cz-tax compare 2025/snimek.json --json`.

```dane
verze 1
roky
rok 2025
    prevezmi 2025/plan.md variantu Skutečnost
rok 2026
    prevezmi 2026/plan.md variantu Plán
rok 2027
    prevezmi 2027/plan.md variantu Plán
```
