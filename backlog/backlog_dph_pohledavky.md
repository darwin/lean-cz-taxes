# [backlog_dph_pohledavky] Oprava odpočtu u odběratele po opravě daně dodavatelem

Evidence počítá [opravu daně z nezaplaceného prodeje](../doc/dph.md#nezaplacený-prodej) u dodavatele i [odpočet vrácený po lhůtě](../doc/dph.md#nezaplacený-nákup) u odběratele. Zbývají
návaznosti mezi nimi podle [§ 74b](../sources/esbirka/sb-2004-235/2026-01-01.md#-74b) a [§ 46fa](../sources/esbirka/sb-2004-235/2026-01-01.md#-46fa).

- U odběratele doplnit snížení odpočtu, které navazuje na opravu u dodavatele (§ 74b odst. 1 a 2). Uchovat, kolik už
  bylo vráceno po lhůtě.
- Spočítat opravu dodavatele, který mezitím přestal být plátcem (§ 46fa).
- V propojeném plánu sdílet jednu opravu mezi oběma firmami a hlídat překážky u spojených osob (§ 46 odst. 4).
