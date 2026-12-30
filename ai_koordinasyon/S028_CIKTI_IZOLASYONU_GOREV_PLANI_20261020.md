# S-028 çıktı izolasyonu — görev ve alt adımlar

Sahip Codex; aktif ana ikili başlangıcı S-024/S-027 aday2 (c586a528...).
Bu görev bitince sıra S-030 kalan kapsamları, sonra S-031 ve numara sırasıdır.

- [x] T1: İki temiz/farklı CWD ve boşluklu ayrı out-root ile eski kusuru ölç.
- [x] T2: Önişlemci A/B INCLUDE+makro; AST/MIR/native/legacy/JS/WASM gerçek çıktı,
  preprocess_result ve runtime_route_matrix konum/içeriklerini denetle.
- [x] T3: Native kilidi çıktı dizinine bağla; ortak CWD build/manual yazımını kaldır.
  Farklı çıktı dizinleri paralel derlenebilmeli; aynı dizin korunmalı.
- [x] T4: AST varsayılan FFI policy/resolver yollarını derleyici EXE klasörüne
  bağla (config/ffi_allowlist.txt, interop/ffi_call_x86_resolver.csv). Açık
  ExecSet... API yolları aynen korunur. REPORT_ONLY/ENFORCE kararı değişmez;
  CWD'deki tesadüfi dosya varsayılan politikayı değiştirmemeli. Yeni CLI yok.
- [x] T5: Ayrı release adayı ve kaynak hash; kalıcı testler, önce/sonra ve
  önceki MIR/web/NUL/PRINT/OOP gerilemeleri. Beklenti gevşetilmeyecek.
- [x] T6: S-028 kapsamını kanıtla kapat; V2 kaynak şablonunu, günlükleri,
  sorun envanterini ve bağlam indeksini güncelle. Kabulden sonra yedekli ana
  ikili geçişi ve aktif yol çalıştırması. Eski arşiv/CLAIM silinmez.

Canlı kaynak gözlemi: PreprocessRun artık diske JSON yazmıyor, sonucu çağırana
veriyor; ana output contract artifactRoot altında yazar. Bu gözlem kapanış
sayılmaz. CWD yerel native kilidi ve AST FFI manual varsayılanları hâlâ canlı.
Kanıtlar reports/s028_20261020 altında; genel dil/deneysel hedefler açık.


## 20 Ekim ilk ölçüm ve ek kök neden

T1: Baseline yolları 2/6; AST basit makro programı doğru, native iki CWD'de
çıktı doğru ama CWD dizinleri kirleniyor, FFI iki CWD'de yanlış yerel politikayı
okuyor. Ayrı baseline ilk INCLUDE ölçümü makro kapsam kusuru S-632'yi açtı.
İlk FFI denemesi yanlış imza nedeniyle ret aldı; fixture düzeltildi ve yollar
baseline_paths ile yeniden ölçüldü. İlk başarısız rapor silinmedi.
T3/T4 kaynak düzeltildi, aday1 ayrı derleniyor. S-632 için nesne makroları
çeviri birimine taşındı; sıfırlama gerçek FreeBASIC kaynak probuyla sınanacak.
Bu ek düzeltme aynı INCLUDE kabulünü hedeflediği için bu görev dilimine dahildir.


İkinci aday isolation_fixed52/52, %%INCLUDE ayrı6/6. Son regresyon ve belge/ana ikili geçişi bekleniyor.


Son kabul450/450; ana ikili geçişi58/58. S-028 görevi kapsamıyla tamam, S-030 sırada.
