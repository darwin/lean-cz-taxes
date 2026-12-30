# Co se počítá do limitu 100 000 Kč u cenných papírů a kryptoaktiv (§ 4 odst. 1 písm. t a zj)

[Výkladové otázky](../otazky.md) · Otázka 2 · Částečně vyřešeno · `otazka_dpfo_uhrn_prodeju`

**Cenné papíry: vyřešeno 9. 12. 2026.** Finanční správa u příjmu z převodu cenného papíru „nejprve posuzuje výši příjmu
a následně dobu držby (časový test)“ a obě osvobození nedovoluje kombinovat. Do ročního úhrnu proto patří i prodeje,
které by jinak osvobodila doba držby. U dlouhodobého prodeje za 90 000 Kč a krátkodobého za 20 000 Kč se testuje 110 000
Kč. Při pořizovací ceně krátkodobé pozice 12 000 Kč vstoupí do § 10 její zisk 8 000 Kč. Věty o jediném prodeji mají v
obou testech stejné vstupy. [Finanční správa, Ostatní příjmy](https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/ostatni)

**Kryptoaktiva: analogie modelu, otevřeno.** Písm. zj) a zk) mají stejnou stavbu jako písm. t) a u), včetně slov „jejich
úhrn u poplatníka“. Pořadí testů ale Finanční správa u kryptoaktiv neuvádí. Článek Komory daňových poradců z 5. 2. 2026
dokládá tříletý test, limit 100 000 Kč počítaný z příjmů a strop 40 mil. Kč. Pořadí testů ani započtení dlouhodobých
prodejů do úhrnu neřeší. [Komora daňových poradců](https://www.kdpcr.cz/pro-media/temata-a-komentare/prodali-jste-kryptomeny-jak-se-pocita-casovy-test-pro-danove-osvobozeni)

- **Čtení A (model):** do úhrnu kryptoaktiv patří i převody osvobozené dobou držby, stejně jako u cenných papírů.
- **Čtení B:** dlouhodobé převody se do úhrnu nepočítají.
- **Dopad:** jen při souběhu dlouhodobých a krátkodobých převodů, kdy limit překročí až jejich součet. V příkladu výše
  zdaní čtení A zisk 8 000 Kč, podle čtení B je krátkodobý prodej za 20 000 Kč osvobozen.

**Převody vyloučené z osvobození: otevřeno pro oba druhy.** Osvobození se nevztahuje na majetek, který je nebo byl
v obchodním majetku, do tří let od ukončení činnosti. Zákon neříká, zda se takový příjem počítá do úhrnu ostatních
převodů. Elektronický peněžní token vyjímá písm. zj) přímo z kryptoaktiv, jejichž úhrn se testuje.

- **Čtení A (model):** vyloučené převody (`cpBezTestu`, `kryptoBezTestu`) se zdaní vždy a do výchozího úhrnu
  nevstupují. Kdo je do úhrnu počítat chce, zadá `cpUhrn` nebo `kryptoUhrn` včetně nich.
- **Čtení B:** vyloučené převody se do úhrnu počítají.
- **Dopad:** běžný prodej cenných papírů za 80 000 Kč (pořízeno za 50 000 Kč) a vyloučený prodej za 30 000 Kč
  (pořízeno za 20 000 Kč). Čtení A zdaní 10 000 Kč, čtení B při úhrnu 110 000 Kč celých 40 000 Kč.

Při [druhém čtení zákona](../overeni.md#druhé-čtení-zákona) odpověděli Gemini 4 Neon, GPT-6.3 Astra i Claude Opus 5.6 podle čtení B a označili ho za
sporné. U kryptoaktiv osvobozených dobou držby odpověděli všichni podle čtení A, spornou odpověď v tom viděl jen Claude
Opus.
