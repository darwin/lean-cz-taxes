# Rozhodnutí 0055 – Oprava daně z nezaplacených prodejů

Datum: 2026-12-24 · Stav: přijato

## Kontext

Dodavatel, který zákazníkovi vyúčtoval a odvedl daň, ji smí u nedobytné pohledávky snížit (§ 46 až 46g). Zákon má devět
důvodů, tři znění pro roky 2020 až 2027 a po opravě hlídá další úhrady, pojistné plnění i zrušený konkurs.

## Rozhodnutí

1. Opravy se zapisují přímo k prodeji v poli `nedobytnost`, seřazené podle dne. Výši opravy model odvodí z ceny, plateb,
   náhrad a oprav ceny. Ručně se zadává jen částka, která plyne z odhadu nebo z výsledku řízení.
2. Úhrada po opravě daň zvýší sama, bez dalšího řádku v `nedobytnost`.
3. Znění zákona určuje den plnění a den opravy. Prodeje do konce roku 2024 se řídí dosavadními pravidly.
4. Čekací dobu, tříletou i pětiletou lhůtu, limity malých pohledávek a jejich roční souhrn za odběratele model
   kontroluje. Opravu mimo ně odmítne a uvede nejbližší možný den.
5. Soudní a exekuční podmínky přebírá ze vstupu. Překážky podle § 46 odst. 3 a 4 neposuzuje a výpis to připomene.
6. U nezaplaceného prodeje se splatností výpis ukáže, odkdy lze daň opravit po dvou výzvách. Sám opravu nezapočítá.

## Zamítnuté alternativy

- Zapisovat opravy do tabulky `opravy` by smíchalo změnu ceny s nezaplacenou cenou. Každá má jiný den, lhůtu i řádek
  kontrolního hlášení.
- Zadávat změnu daně ručně by přeneslo na uživatele přepočet po každé úhradě.
- Započítat malou pohledávku automaticky nelze, protože výzvy a doručený doklad z evidence neplynou.
- Tvrdit, že základní opravný doklad byl vystaven pozdě, nelze. Jeho lhůta běží od zjištění, kvůli kterému se dodavatel
  pro opravu rozhodl.

## Dopady

Prodej má pole `splatnost`, `nedobytnost`, `nahrady`, `rizeni`, `dluznik` a `puvodneCtvrtletne`. Přiznání doplňuje řádek
33 a kontrolní hlášení řádky A.4 s příznakem P. [Návod](../dph.md#nezaplacený-prodej) popisuje zápis,
[hranice modelu](../hranice-modelu.md#nezaplacené-prodeje) nepokryté případy.
