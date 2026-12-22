# Rozhodnutí 0038 – Daň ze služeb ze zahraničí

Datum: 2026-12-22 · Stav: přijato

## Kontext

Faktura za zahraniční software prošla evidencí neplátce jako nákup s nulovou daní. Model vrátil náklad 10 000 Kč a žádné
přiznání, přestože má neplátce odvést 2 100 Kč jako identifikovaná osoba. Zákazník z faktury pozná, kdo ji vystavil,
ale o řádku přiznání, odpočtu a lhůtách rozhoduje i jeho vlastní postavení v konkrétní den.

## Rozhodnutí

1. Nákup nese postavení dodavatele a druh plnění. Zboží odmítneme s důvodem, aby v evidenci nezůstala nesprávná nula.
   Místo plnění, osvobození, zálohy a opravy řeší [rozhodnutí 0039](0039-2026-12-22-sluzby-pres-hranice.md).
2. Roli příjemce určuje den vzniku daně. Nejdřív z prodejů vyjde plátcovství, z něj a ze všech přijatých služeb
   den vzniku identifikované osoby a teprve potom den daně u jednotlivé služby. Úplata předem
   z roku 2024 roli neregistrované osoby nezaloží.
3. Identifikovaná osoba má vlastní měsíční přiznání jen za období s daní. V měsíci, kdy se stane plátcem, vzniknou dvě.
4. Daň dopočítá model. Kladnou daň na faktuře zahraničního dodavatele odmítneme.
5. Odpočet vyžaduje výslovné `uplatneni` jako u jiných nákupů, bez vazby na doručení dokladu a bez konečné lhůty.
6. Nové řádky přiznání a pole `identifikovanaOsoba`, `podava` a `udalosti` nákupu vypisujeme, jen když mají obsah.
   Výsledek dosavadních evidencí se nemění a uložené [snímky](0014-2026-12-12-snimky-vypoctu.md) zůstávají shodné.
7. Nákup s nulovou daní bez dodavatele zůstává platný podle [verze 1](0017-2026-12-15-verze-scenaru.md). Model ho počítá
   jako tuzemský od neplátce a uvede to jako předpoklad.

## Zamítnuté alternativy

- Stát dodavatele místo jeho postavení by k výběru řádku nestačil. Firma z EU bez DIČ patří na jiný řádek než firma s
  ním.
- Automatický odpočet v období daně by skryl, zda ho plátce skutečně uplatnil, a lišil by se od tuzemských nákupů.
- Povinné pole `dodavatel` u každého nákupu by zneplatnilo starší scénáře.

## Dopady

Souběh rolí v jednom měsíci sleduje [otázka 19](../otazky.md#19-měsíc-ve-kterém-se-identifikovaná-osoba-stane-plátcem).
