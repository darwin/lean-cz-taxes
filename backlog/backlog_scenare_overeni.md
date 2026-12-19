# [backlog_scenare_overeni] Nezávislé číselné ověření fondu a holdingu

[Testy propojených plánů](../doc/overeni.md#propojené-roční-plány) pracují se syntetickými příběhy.
K [pravidlům výplat](../CzLaw/Zdp/Dppo/Payments.lean) doplnit pro každou oblast alespoň jeden případ
s částkami, které spočítal nezávislý zdroj.

- Pro fond hledat plnění ze zisku a ostatního majetku s rozpisem částek a srážky.
  Pro holding hledat výplatu dcery matce s posouzením osvobození a úpravou základu daně matky.
- Rozšířit [kontrolu vnějších případů](../tools/external_cases.py) o propojené vstupy a dohledání výsledků
  podle ID plátce, platby a příjemce. Rozlišit, co zdroj zadal a co sám vypočítal.
- Podle [formátu záznamu](../doc/overeni.md#formát-záznamu) doložit období, odkaz včetně strany a datum ověření.
  Převzít jen skutečně zveřejněné hodnoty, vysvětlit odchylky a vyznačit části mimo model.
  Obnovit přehled pokrytí a ověřit, že změna očekávané částky o korunu kontrolu zastaví.
