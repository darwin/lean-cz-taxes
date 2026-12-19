# [backlog_scenare_roky] Propojené scénáře ve více letech

[Plán se subjekty](../doc/scenare.md#propojený-plán) zatím počítá jediný kalendářní rok.
Rozšířit [řadu let](../doc/scenare.md#nezávislé-roky-a-řada-let) o výběr varianty pro každý rok.

- Přes [stálá ID](../adrs/0018-2026-12-19-propojene-scenare.md) navázat ztráty a zálohy jednotlivých
  poplatníků, stav nerozděleného zisku firem, zůstatky fondu a otevřené kontroly držby podílu.
  U každé položky rozlišit automatický přenos a stav, který vyžaduje potvrzení z účetnictví.
- Umožnit převzetí roční varianty z Markdownu i [uloženého snímku](../doc/podklady.md#snímek-výpočtu).
  Při odhadu budoucího období vyznačit převzatá pravidla a neznámé parametry u dotčených subjektů.
- V [holdingu](../examples/scenare/holding.md) rozhodnout o výplatě v prosinci a zaplatit v lednu.
  Ověřit roky 2025–2027 jednotlivě i v řadě. Platbu započítat jednou, rozlišit přejmenování od změny ID
  a zopakovat výpočet ze snímku bez původních souborů.
