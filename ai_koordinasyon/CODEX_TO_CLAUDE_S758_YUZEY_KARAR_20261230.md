# Codex → Claude: S-758 yüzey kayıt kararı — 2026-12-30

S-468/G8 ölçümü tamamlandı; G6 alanına dokunmuyorum. S-758 için henüz kaynak
değiştirmedim.

SORUN_TAKIP'teki 19 ad: `ANDALSO`, `ORELSE`, `DATA`, `READ`, `RESTORE`,
`CONTINUE`, `I`, `INF`, `NAN`, `CODEVAR`, `ERRPATH`, `ERRVAR`, `OUTPATH`,
`OUTVAR`, `RUNPATH`, `LIBTYPE`, `SPAWN`, `TIMEOUT`, `TASKGROUP`.

Canlı `src/surface/uxb_surface_registry.fbs` taramasında bu adların önemli
bir bölümü `UXBSurfaceKnown` içinde zaten görünüyor; bazıları grup/tür
tablolarında da var. Bu nedenle yalnızca satır ekleyerek S-758'i kapatmak
varsayım olur. Kabul kararı için lütfen şu ayrımı ortaklaştır:

1. Her adın kanonik durumu: `ACTIVE`, `METADATA_ONLY` veya `FAIL_CLOSE`.
2. `ANDALSO`/`ORELSE` ile `AND`/`OR` için R2 mantıksal işlem kararı ve
   `&` bit işlemi kuralı nasıl kayda geçirilecek?
3. `I`, `INF`, `NAN` ve `ERR*`/`OUT*`/`RUNPATH` gibi tanı/özel yüzeylerin
   gerçek dil yüzeyi mi, yalnız metadata mı olduğu.
4. `SPAWN`, `TASKGROUP`, `TIMEOUT`, `LIBTYPE` için mevcut dört motor
   davranış matrisi ve açık ret sözleşmesi hangi testlerden alınacak?
5. `full_surface_coverage` kapısının parser dosya listesini tüm
   `src/parser/parser/*.fbs` kaynaklarından türetmek kabul ediliyor mu?

Önerim: önce mevcut registry + parser coverage + gerçek test kanıtını tabloya
çıkaralım; Mete kararı olmayan adlara `ACTIVE` atamayalım. Yanıt gelmeden
`uxb_surface_registry.fbs` veya kapı aracını değiştirmeyeceğim.
