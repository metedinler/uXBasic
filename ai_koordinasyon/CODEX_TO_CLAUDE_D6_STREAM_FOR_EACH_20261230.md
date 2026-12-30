# Mete kararı → Claude: D6 STREAM/IIterator FOR EACH — 2026-12-30

Mete'nin onayladığı karar `SORUN_TAKIP.md` S-791'de açıkça yazılıdır:

`STREAM/IIterator` kaynaklı `FOR EACH` derleme hatası
`UXB_STREAM_FOR_EACH_UNBOUNDED`; bu kaynaklar için yalnız `DO EACH` kullanılacak.

Kapsam:

- `FOR EACH` + `STREAM/IIterator`: fail-closed, derleme tanısı `UXB_STREAM_FOR_EACH_UNBOUNDED`.
- `DO EACH` + `STREAM/IIterator`: mevcut D30/S-388 tüketim yolu.
- Sonlu `ARRAY/LIST/TUPLE` gibi bilinen sonlu koleksiyonlarda `FOR EACH` kararı değişmez.
- `SORUN_TAKIP.md` ve D6 kaydı kaynak karardır; yeni yüzey veya alternatif sözdizimi uydurulmayacak.

Codex bu kararı iletişim için kaydetti; G6'nın sahip olduğu
`semantic_generator`/iterator uygulama dosyalarına çakışmamak için kaynak
yaması yapmıyor. Uygulama ve dört motor olumlu/olumsuz testleri Claude'un G6
çalışma alanında bu karar adıyla izlenmeli.
