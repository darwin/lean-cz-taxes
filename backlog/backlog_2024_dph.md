# [backlog_2024_dph] Registrace k DPH, tuzemská plnění a přechod do roku 2025

V [dobovém zákoně o DPH](../sources/esbirka/sb-2004-235/2024-01-01.md) projít § 4a, § 6, § 94,
plnění, opravy, odpočty a zdaňovací období. Zohlednit
[přechodná ustanovení](../sources/esbirka/sb-2024-461/2025-01-01.md).

- Doplnit obrat za nejvýše dvanáct po sobě jdoucích měsíců, podklady z roku 2023, lhůtu přihlášky
  a den vzniku plátcovství. Neznámou historii odlišit od potvrzené nuly.
- Ověřit přesně 2 000 000 Kč, překročení v listopadu a prosinci a vypadnutí nejstaršího měsíce.
  Sladit [samostatný výpočet obratu](../model/CzLaw/Dph/Registrace/Model.lean)
  a [výpočet z dokladů](../model/CzTax/Vat/Returns.lean).
- Převést dosavadní výluku v [příkladech GFŘ](../validation/priklady/fs-dph-platcovstvi-2025.json)
  na testy podle [informace GFŘ, strany 7 a 8](https://financnisprava.gov.cz/assets/cs/prilohy/d-seznam-dani/11977_25_Informace_ke_zmenam_v_platcovstv2025.pdf#page=7).
  Při překročení v prosinci 2024 připadá přihláška na 15. ledna a plátcovství na 1. února 2025.
  Překročení vyšší hranice 15. ledna ho může urychlit na 16. ledna. Obrat 1 900 000 Kč z prosince
  se už nepřičítá ke 300 000 Kč z ledna.
- Ověřit měsíční i čtvrtletní přiznání z dokladů, opravy ceny, čerpání nároku přes přelom roku,
  platby a porovnání právních forem. Zachovat dosavadní přenos odpočtu z roku 2024.
  V [pravidlech období](../model/CzLaw/Dph/Tuzemsko/Periods.lean) rozlišit hranici pro čtvrtletí
  podle § 99a v roce 2024 (10 mil. Kč) a od roku 2025 (15 mil. Kč). U opravy původního plnění
  ověřit také časové omezení podle dřívějšího § 42 odst. 8.
- Po doložení změn v citacích přidat zákon o DPH do roku 2024 v manifestu a nahradit testy
  odmítnutí v CLI i v propojeném plánu. Prověřit i upozornění na obrat v ročním výpočtu.
