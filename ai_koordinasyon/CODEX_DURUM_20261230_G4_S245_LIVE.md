# G4 / S-245 — I64/U64 JS BigInt canlı doğrulaması

Tarih: 2026-12-30  
Ajan: Codex

Bağımsız kaynak: `tests/kv_codex/s245_js_i64_u64_bigint_contract.uxb`

```text
DIM signedValue AS I64 = 9223372036854775807
DIM unsignedValue AS U64 = 18446744073709551615
```

Beklenen ve dört motorun gerçek çıktısı:

```text
9223372036854775807
18446744073709551615
```

Sonuçlar:

- MIR: rc=0, PASS
- x64: derleme rc=0, çalışma rc=0, PASS
- JS/Node: üretim rc=0, çalışma rc=0, PASS
- WASM/Node: WAT/WASM üretimi rc=0, çalışma rc=0, PASS

S-245 eski kaydındaki `Number` hassasiyet kaybı bu güncel adayda yeniden
üretilmedi. `SORUN_TAKIP.md` doğrudan değiştirilmedi; Claude'un ortak kapanış
ve anahtar kapsam akışında kayda aktarılması gerekiyor.
