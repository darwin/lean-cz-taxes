# Faktura vystavená před dodáním zboží z EU (§ 22 a § 25)

[Výkladové otázky](../otazky.md) · Otázka 26 · Otevřeno · `otazka_dph_predcasna_faktura`

U zboží z jiného státu EU vzniká povinnost přiznat daň 15. den měsíce po pořízení. Byl-li doklad vystaven dřív,
rozhoduje den vystavení [podle § 25 odst. 1](../../sources/esbirka/sb-2004-235/2026-01-01.md#-25). Pro prodej platí totéž podle § 22. Zákon neříká, zda se to týká i faktury,
která přišla ještě před zbožím.

1. Rozhoduje každá dříve vystavená faktura? Svědčí pro to doslovné znění. Zboží dodané v červnu s fakturou z března by
   patřilo do března.
2. Nebo smí rozhodnout jen faktura z doby po dodání? Bez dodání zboží totiž není co danit.

Model používá první čtení. Stejně odpověděli účetní v [diskusi z roku 2017](https://businesscenter.podnikatel.cz/diskuse/1481758/vlakno/1/) (ověřeno 24. 12. 2026).
V [příkladu 5 na DAUC](https://www.dauc.cz/clanky/8899/nakupy-z-eu-z-pohledu-dph) přiznává český plátce daň už 8. ledna 2021. Stroj pořídil o dva dny později.
[Záznam](../../validation/priklady/dauc-dph-nakupy-z-eu.json) ověřuje den přiznání i část A.2 kontrolního hlášení. Oba dny spadají do stejného měsíce.
Úřední stanovisko jsme nenašli.

Plátci s plným odpočtem se výsledná daň nemění, jen období. U neplátce vzniká daň v obou čteních nejdřív dnem pořízení.

Při [druhém čtení zákona](../overeni.md#druhé-čtení-zákona) odpověděli Gemini 4 Neon i GPT-6.3 Astra u neplátce, který se pořízením stal identifikovanou
osobou, jinak. K dřívější faktuře nepřihlédli a daň přiznali až k 15. dni dalšího měsíce. Claude Opus 5.6 odpověděl jako
model. Všechny odpovědi označili za sporné.
