# [backlog_mzdy_dpp] Zdravotní a sociální pojistné z DPP

[AgreementMonth.insured](../CzLaw/Zdp/Dpfo/Agreements.lean) již pomáhá určit druh zdanění. Částka pojistného z DPP v [ročním výsledku](../CzTax/Assessment.lean) zatím chybí.

- Pro každý měsíc a zaměstnavatele sečíst příslušné dohody podle [§ 7a zákona o nemocenském pojištění](../sources/esbirka/sb-2006-187/2026-11-01.md#-7a) a zvlášť určit postavení podle [§ 5 zákona o veřejném zdravotním pojištění](../sources/esbirka/sb-1997-48/2026-11-01.md#-5). Použít stávající roční limity.
- Vypočítat pojistné obou stran, čistou odměnu i náklad. Při souběhu se mzdou předat každý základ jednou, včetně návaznosti na zdravotní minimum, OBZP a OSVČ.
- Ověřit korunu pod hranicí, přesnou hranici a korunu nad ní pro každý rok. V roce 2026 porovnat dvě DPP po 6 000 Kč v jednom měsíci. U jediného plátce očekávat účast, u dvou různých plátců žádnou. Změna volby zahrnout srážku do přiznání nesmí změnit pojistné. [VZP k dohodám](https://www.vzp.cz/platci/informace/zamestnavatel/dohody-o-provedeni-prace)
