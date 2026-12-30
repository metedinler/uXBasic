from pathlib import Path
import zipfile
from datetime import datetime

base = Path("C:\\Users\\mete\\Downloads\\BasicOyunSource\\UXBc_Clean\\UXBc\\uxb\\tool_py\\uxbasic_codex_emirleri_paketi")
if base.exists():
    for p in sorted(base.rglob("*"), reverse=True):
        if p.is_file():
            p.unlink()
        elif p.is_dir():
            p.rmdir()
base.mkdir(parents=True, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
zip_path = Path(f"C:\\Users\\mete\\Downloads\\BasicOyunSource\\UXBc_Clean\\UXBc\\uxb\\tool_py\\uxbasic_codex_uygulama_emirleri_2_{timestamp}.zip")

files = {}

files["00_OKU_BENI.txt"] = '''UXBASIC CODEX UYGULAMA EMİRLERİ 2 - OKU BENİ

Bu paket, uXBasic derleyicisinin test harici tamirat, bağlama, orchestrator, artifact ve emekliye ayırma emirlerini içerir.

Paketin amacı:
1. Uygulayıcı yapay zekânın token sınırını verimli kullanması.
2. Uygulayıcı yapay zekânın kullanıcı kararlarından sapmaması.
3. Preprocessor → Lexer → Parser → AST → Semantic → Type → MIR → Interpreter → Backend → Artifact hattının açık emirlerle bağlanması.
4. Dosya silmeden, gerekirse dosyaları “emekli” olarak sınıflandırıp zaman damgalı zip’e alma yaklaşımını standartlaştırmak.
5. x64 asm üretiminin NASM + FreeBASIC / dış bat-ps1 zinciriyle object/exe üretmesine saygı göstermek; derleyicinin dış build zincirini yeniden icat etmemesini sağlamak.

Kullanım önerisi:
Önce 01_UYGULAYICI_YAPAY_ZEKA_KURALLARI.txt dosyasını uygulat.
Sonra 02_SIRALI_ISLEM_SIRASI_EMRI.txt dosyasındaki sırayı takip ettir.
Sonra 03_UXBASIC_CODEX_UYGULAMA_EMIRLERI_2.txt içindeki ayrıntılı emirleri katman katman uygulat.
En son 04_DOSYA_EMEKLIYE_AYIRMA_KURALLARI.txt dosyasındaki kurallara göre sınıflandırma/zipleme yaptır.

Önemli:
Hiçbir dosya kullanıcı onayı olmadan silinmeyecek.
“Retired / emekli” klasörü çöp değildir.
Emekliye alınacak dosya önce gerekçelendirilecek, zaman damgalı zip’e klasör ağacı korunarak konacak, sonra kullanıcı karar verecektir.
'''

files["01_UYGULAYICI_YAPAY_ZEKA_KURALLARI.txt"] = '''UYGULAYICI YAPAY ZEKA KURALLARI

Bu dosya Codex, Copilot, ChatGPT veya başka bir uygulayıcı yapay zekâya verilecek kesin çalışma kurallarını içerir.

1. Kullanıcının mimari kararları değiştirilmeyecek.
Kullanıcı uXBasic mimarisini katmanlı tasarlamıştır:
preprocessor → lexer → parser → AST → semantic → type → MIR → interpreter → backend → artifact.
Bu katmanlar birbirine karıştırılmayacaktır.

2. Preprocessor lexer’dan önce çalışacaktır.
Preprocessor lexer’ın içine gömülmeyecek.
Preprocessor ayrı hat olarak kalacaktır.
%%INCLUDE gibi preprocess komutları ile dilin INCLUDE komutu ayrılacaktır.

3. Parser ve AST ayrı katmanlardır.
Parser tokenlardan AST üretir.
AST ayrı doğrulanır.
Parser ve AST tek başlık altında eritilmeyecektir.

4. Semantic ve type ayrı katmanlardır.
Semantic analiz, symbol çözümleme ve type binding ayrı değerlendirilecektir.
Type inference semantic içinde kaybolmayacaktır.

5. MIR experimental değildir.
MIR hattı hedef mimarinin kalıcı ve olgun katmanıdır.
“experimental MIR” ifadesi aktif policy’den kaldırılacak veya deprecated uyarısına çekilecektir.

6. Backend hedefleri ayrı tutulacaktır.
x64 native, x86 transitional, JS, WAT/WASM ve browser backendleri tek tip kabul edilmeyecektir.
JS/WASM/browser hedefleri canonical MIR üzerinden ilerlemelidir.

7. Derleyici dış object/link/exe zincirini yeniden icat etmeyecektir.
uXBasic asm üretir.
NASM object üretir.
FreeBASIC veya mevcut bat/ps1 scriptleri link/exe üretir.
Derleyici bu dış zinciri artifact manifest olarak kayıt altına alır; gereksiz yere “Amerika’yı yeniden keşfetmez”.

8. Dosya silinmeyecek.
Hiçbir kaynak dosya doğrudan silinmeyecektir.
Kullanıcı dışında hiçbir yapay zekâ dosya silme kararı alamaz.

9. Emekli klasörü çöp değildir.
Gereksiz veya eski hale gelen dosyalar “retired/emekli” olarak işaretlenir.
Taşıma gerekiyorsa önce zaman damgalı zip hazırlanır.
Zip içinde kaynak klasör ağacı korunur.
Zip kökünde her dosyanın neden emekli önerildiğini açıklayan txt bulunur.

10. Uygulayıcı yapay zekâ plan dışına çıkmayacaktır.
Önce önerilen kodlarla değişiklikleri yapacaktır.
Testleri uygulayacaktır.
Çözüm yoksa sonra hata arayacak ve düzeltecektir.
Kullanıcının planından saptıracak yeni mimari öneri sunmayacaktır.

11. Emirler açık uygulanacaktır.
Her değişiklikte:
- Hedef dosya
- Kaynak dosya
- Eklenecek yer
- Değiştirilecek fonksiyon/sub/type
- Eklenecek kod
- Doğrulama komutu veya raporu
net yazılacaktır.

12. Kanıtsız karar verilmeyecek.
Bir dosyanın aktif/legacy/retired olduğuna karar vermek için include graph, public API kullanımı, çağrı zinciri ve rapor çıktısı incelenecektir.
“Planda öyle yazıyordu” gerekçe değildir.
'''

files["02_SIRALI_ISLEM_SIRASI_EMRI.txt"] = '''UXBASIC SIRALI İŞLEM SIRASI EMRİ

Bu dosya uygulayıcı yapay zekânın işi hangi sırayla yapacağını belirtir.
Bu sıra bozulmayacaktır.

AŞAMA 1 - Proje Envanteri
1. src klasörünü recursive tara.
2. Tüm .fbs, .bas, .bi, .bat, .ps1, .md, .json, .csv dosyalarını listele.
3. include_graph.csv üret.
4. public_api_index.csv üret.
5. duplicate_or_similar_files.csv üret.
6. Dosya sınıflandırması için source_classification_draft.csv üret.

AŞAMA 2 - Ana Bundle ve Entry Kontrolü
1. src/build içindeki main_*_include_bundle.fbs dosyalarını tara.
2. main.bas veya ana giriş dosyasını tespit et.
3. main_program_entry.fbs varsa incele, yoksa oluştur.
4. main.bas dosyasını doğrudan modül yığını olmaktan çıkaracak plan üret.
5. Henüz kod silme yapma.

AŞAMA 3 - Preprocessor Hattı
1. src/preprocessor klasörünü tara.
2. Canonical preprocessor giriş dosyasını bul.
3. main_frontend_include_bundle.fbs içine lexer’dan önce bağla.
4. Preprocessor sonucu lexer’a verilecek expandedSource akışını kur.
5. preprocess_result.json ve preprocess_source_map.json üretimini planla.

AŞAMA 4 - Lexer Surface Manifest
1. Lexer keyword, operator, type, preprocessor ve file extension yüzeyini çıkar.
2. lexer_surface_manifest.csv üret.
3. THREAD, PARALEL, MAGIC kanonik kararlarını doğrula.
4. THREAT, PARALLEL, SIHIRLIMETOT gibi hatalı/deprecated yüzeyleri diagnostic’e bağla.

AŞAMA 5 - Parser ve AST Contract
1. Parser’ın kabul ettiği statement/expression/type yüzeyini çıkar.
2. parser_surface_matrix.csv üret.
3. AST node türlerini çıkar.
4. ast_contract_report.json üret.
5. Parser ve AST katmanlarını birbirine karıştırmadan doğrula.

AŞAMA 6 - Semantic / Symbol / Type
1. symbol_table, scope_table, symbol_resolver dosyalarını sırala.
2. type_registry, type_infer_expr, type_layout dosyalarını sırala.
3. semantic_pass gerçek ana akışını tespit et.
4. semantic_report.json, symbols.json, types.json, layouts.json üret.
5. Type ve semantic katmanlarının ayrılığını koru.

AŞAMA 7 - MIR ve Canonical MIR
1. semantic MIR modelini çıkar.
2. canonical MIR modelini çıkar.
3. semantic_to_canonical_mir_bridge.fbs dosyasını oluştur veya güçlendir.
4. mir_bridge_report.csv üret.
5. MIR verify gate’i backend öncesi zorunlu yap.
6. mir_verify_report.json PASS olmadan backend çalıştırma.

AŞAMA 8 - Interpreter
1. AST interpreter public route fonksiyonunu belirle.
2. MIR interpreter public route fonksiyonunu belirle.
3. interpreter.fbs yalnız include dosyasıysa public bridge ekle.
4. ast_exec_result.json ve mir_exec_result.json çıktısı planla.

AŞAMA 9 - Runtime Services
1. runtime service catalog dosyalarını tara.
2. file/string/console/memory/math servislerini catalog’a bağla.
3. Dummy runtime servisleri tespit et.
4. runtime_route_matrix.json üret.
5. Native-only servisleri JS/WASM/browser için fail-close diagnostic’e bağla.

AŞAMA 10 - x64 Backend
1. x64_codegen_policy.fbs içinde experimental MIR ifadelerini temizle.
2. nasm_data.fbs string escape hatasını düzelt.
3. var_mapping.fbs kapasite aşımı sessiz geçişini engelle.
4. mir_x64_* dosyalarını include/route açısından kontrol et.
5. x64_codegen_policy.json ve x64_emit_report.json üret.

AŞAMA 11 - x86 Backend
1. x86 route’un transitional rewrite olduğunu açık raporla.
2. x86_emit_registry gate’ini koru.
3. x86_backend_report.json içine routeKind=TRANSITIONAL_X86_REWRITE yaz.
4. x86’nin üretim kalitesini x64 ile eşit gösterme.

AŞAMA 12 - JS / WAT / WASM / Browser
1. JS/WASM/browser backendlerini canonical MIR verify sonucuna bağla.
2. Native-only yüzeyleri fail-close yap.
3. Shim-required ve host-import-required ayrımını raporla.
4. js_surface_matrix.csv, wasm_surface_matrix.csv, browser_surface_matrix.csv üret.

AŞAMA 13 - Object / Link / Exe Artifact Manifest
1. Derleyicinin asm ürettiği gerçek path’i tespit et.
2. NASM object üretim bat/ps1 komutunu manifest’e yaz.
3. FreeBASIC veya mevcut link script yolunu manifest’e yaz.
4. exe_artifact_manifest.json üret.
5. Derleyici dış build scriptlerini yeniden yazmaya çalışma.

AŞAMA 14 - Diagnostic / Report Sistemi
1. json_builder.fbs güvenli derinlik kontrolü ekle.
2. report_writer.fbs klasör oluşturma ve dosya yazma güvenliğini düzelt.
3. diagnostic.fbs ve source_mapping.fbs çıktılarını tek rapor klasörüne bağla.
4. final_diagnostics.json üret.

AŞAMA 15 - Retired / Legacy Sınıflandırma
1. Dosya silme yapma.
2. retired_candidates.csv üret.
3. Her retired adayı için neden yaz.
4. package_retired_sources.py ile zaman damgalı zip hazırla.
5. Orijinal dosyaları yerinde bırak.
6. Kullanıcı onayı olmadan hiçbir dosyayı taşıma/silme.

AŞAMA 16 - Son Kapanış
1. full_coverage_matrix.csv üret.
2. layer_coverage_matrix.csv üret.
3. final_architecture_status.md üret.
4. Yapılan değişiklikleri katman bazında özetle.
5. “Eksik kalanlar” listesini açıkça yaz.
'''

files["03_UXBASIC_CODEX_UYGULAMA_EMIRLERI_2.txt"] = '''UXBASIC CODEX UYGULAMA EMİRLERİ 2
Test Harici Tamirat, Bağlama, Orchestrator, Artifact ve Emekliye Ayırma Emirleri

Bu emirler, uXBasic kaynak kodunda testler dışında yapılması gereken bağlama ve tamirat işlerini tarif eder.

============================================================
1. UYGULAMA EMRİ YAZIM STANDARDI
============================================================

Her emir şu kesin formatla yazılacaktır:

Emir ID:
Katman:
Hedef dosya:
Kaynak dosya / yeni dosya:
İşlem türü:
Eklenecek yer:
Değiştirilecek yer:
Amaç:
Uygulama adımları:
Önerilen kod / iskelet:
Doğrulama:
Başarı ölçütü:
Retired / legacy etkisi:

Kısa emir formatı:
Emir: [kaynak dosya] dosyasını [hedef dosya] içine [hangi include satırından sonra / hangi satırdan önce] bağla; [hangi fonksiyon/type/gate] ana hatta çağrılsın; [hangi JSON/CSV/diagnostic çıktısı] üretildiği doğrulansın.

============================================================
2. BUILD / ANA ORCHESTRATOR EMİRLERİ
============================================================

Emir ID: BUILD-001
Katman: build / main orchestrator
Hedef dosya: src/build/main_program_entry.fbs
İşlem türü: oluştur veya güçlendir
Amaç: uXBasic derleme hattı tek ana orchestrator üzerinden çalışacaktır.

Uygulama adımları:
1. main_program_entry.fbs dosyası yoksa oluştur.
2. Varsa içeriğini kontrol et.
3. Bu dosya şu sırayı kesin olarak yönetsin:
   - CLI parse
   - preprocessor
   - lexer
   - parser
   - AST contract validate
   - semantic pass
   - type binding
   - layout resolve
   - semantic MIR üretimi
   - canonical MIR bridge
   - MIR verify
   - AST interpreter route
   - MIR interpreter route
   - backend master route
   - object/link/exe artifact manifest
   - final close gate
   - diagnostic/report write

Önerilen iskelet:
#ifndef UXB_BUILD_MAIN_PROGRAM_ENTRY_FBS
#define UXB_BUILD_MAIN_PROGRAM_ENTRY_FBS

#include once "main_frontend_include_bundle.fbs"
#include once "main_semantic_include_bundle.fbs"
#include once "main_canonical_mir_include_bundle.fbs"
#include once "main_interpreter_include_bundle.fbs"
#include once "main_backend_include_bundle.fbs"
#include once "main_artifact_include_bundle.fbs"

Function UXBMainProgramEntry() As Integer
    ' Uygulayıcı yapay zekâ:
    ' Burada mevcut CLI, parser, semantic, MIR ve backend gerçek API adlarını bul.
    ' Uydurma fonksiyon adı kullanma.
    ' Eksik API varsa ince bridge oluştur.
    Return 0
End Function

#endif

Doğrulama:
main.bas yalnızca ana include bundle’ları ve UXBMainProgramEntry çağrısını içermelidir.

Başarı ölçütü:
Derleme komutu çalıştığında main_program_entry.fbs gerçek ana akışı başlatır.

------------------------------------------------------------

Emir ID: BUILD-002
Katman: build / main.bas sadeleştirme
Hedef dosya: src/main.bas veya mevcut ana giriş dosyası
İşlem türü: include sadeleştirme
Amaç: main.bas dosyası yüzlerce include taşıyan dağınık yapı olmaktan çıkacaktır.

Uygulama adımları:
1. main.bas içindeki doğrudan modül include listesini incele.
2. Tek tek modül include’ları bundle dosyalarına taşınmışsa main.bas içinden kaldır.
3. main.bas içinde yalnız ana bundle’lar ve main_program_entry kalsın.
4. Doğrudan parser/codegen/runtime alt modülü main.bas içinde bırakma.

Önerilen kod:
#include once "build/main_frontend_include_bundle.fbs"
#include once "build/main_semantic_include_bundle.fbs"
#include once "build/main_canonical_mir_include_bundle.fbs"
#include once "build/main_interpreter_include_bundle.fbs"
#include once "build/main_backend_include_bundle.fbs"
#include once "build/main_artifact_include_bundle.fbs"
#include once "build/main_program_entry.fbs"

End UXBMainProgramEntry()

Retired / legacy etkisi:
Hiçbir dosya silinmeyecek. Eski include listesi gerekirse docs/legacy_main_include_snapshot.txt içine kopyalanacak.

============================================================
3. PREPROCESSOR EMİRLERİ
============================================================

Emir ID: PREPROCESSOR-001
Katman: preprocessor
Hedef dosya: src/build/main_frontend_include_bundle.fbs
Kaynak dosya / yeni dosya: src/preprocessor/preprocessor.fbs veya mevcut canonical preprocessor dosyası
İşlem türü: include bağlantısı
Amaç: Preprocessor lexer’dan önce çalışan ayrı bir katman olarak ana frontend hattına bağlanacaktır.

Eklenecek yer:
main_frontend_include_bundle.fbs içinde lexer include satırlarından önce eklenmelidir.

Uygulama adımları:
1. src/preprocessor/ klasörünü tara.
2. Canonical preprocessor giriş dosyasını bul.
3. Yoksa src/preprocessor/preprocessor.fbs bridge dosyası oluştur.
4. Lexer öncesi çalışacak public fonksiyonu belirle.
5. Preprocessor sonucu lexer’a expandedSource olarak verilsin.

Önerilen bridge iskeleti:
#ifndef UXB_PREPROCESSOR_FBS
#define UXB_PREPROCESSOR_FBS

Type UXBPreprocessResult
    ok As Integer
    expandedSource As String
    diagnosticsJson As String
    sourceMapJson As String
    manifestJson As String
End Type

Function UXBRunPreprocessor(ByRef sourcePath As String, ByRef sourceText As String, ByRef result As UXBPreprocessResult, ByRef errText As String) As Integer
    result.ok = 1
    result.expandedSource = sourceText
    result.diagnosticsJson = "{}"
    result.sourceMapJson = "{}"
    result.manifestJson = "{}"
    errText = ""
    Return 1
End Function

#endif

Not:
Bu iskelet geçici no-op gibi bırakılmayacaktır. Mevcut preprocessor fonksiyonları bulunursa bu bridge onların üzerine bağlanacaktır.

Doğrulama:
Lexer doğrudan ham kaynak metni değil, preprocessor sonucu olan expandedSource metnini almalıdır.

Başarı ölçütü:
preprocess_result.json ve preprocess_source_map.json artifact olarak üretilmelidir.

------------------------------------------------------------

Emir ID: PREPROCESSOR-002
Katman: preprocessor / include ayrımı
Hedef dosya: src/preprocessor/* ve src/parser/*
İşlem türü: davranış ayrımı
Amaç: %%INCLUDE preprocess komutu, INCLUDE ise dil komutu olarak ayrılacaktır.

Uygulama adımları:
1. %%INCLUDE yalnız preprocessor içinde genişletilsin.
2. INCLUDE lexer/parser yüzeyinde dil komutu olarak kalsın.
3. Parser INCLUDE gördüğünde bunu runtime/import/manifest hattına taşısın.
4. %%INCLUDE kaynak haritasında expanded source ilişkisi oluştursun.

Doğrulama:
%%INCLUDE lexer token listesinde normal INCLUDE gibi görünmemelidir.
INCLUDE parser AST içinde görünmelidir.

Başarı ölçütü:
coverage matrix içinde iki satır ayrı görünmelidir:
- %%INCLUDE: PREPROCESSOR_ACTIVE
- INCLUDE: LANGUAGE_SURFACE_ACTIVE

============================================================
4. LEXER / PARSER / AST EMİRLERİ
============================================================

Emir ID: LEXER-001
Katman: lexer
Hedef dosya: src/lexer/* veya src/parser/lexer/*
İşlem türü: surface registry sabitleme
Amaç: Lexer keyword, operator, type ve preprocessor yüzeyi tek canonical listeden okunacaktır.

Uygulama adımları:
1. Lexer keyword tablosunu bul.
2. Operator tablosunu bul.
3. Type keyword tablosunu bul.
4. Preprocessor token listesi varsa ayrı tut.
5. Bunlardan lexer_surface_manifest.csv üretilecek bridge yaz.

Önerilen çıktı alanları:
surface,kind,canonical_text,alias_of,lexer_token,parser_expected,notes

Doğrulama:
THREAD, PARALEL, MAGIC kanonik olarak görünmelidir.
THREAT, PARALLEL, SIHIRLIMETOT aktif keyword yapılmamalıdır; varsa deprecated alias diagnostic üretmelidir.

------------------------------------------------------------

Emir ID: PARSER-001
Katman: parser
Hedef dosya: src/parser/parser_surface_contract.fbs veya mevcut parser surface contract dosyası
İşlem türü: sözleşme genişletme
Amaç: Lexer yüzeyindeki her öğenin parser tarafındaki durumu açık yazılacaktır.

Durum değerleri:
PARSE_ACTIVE
PARSE_DECL_ONLY
PARSE_EXPR_ONLY
PARSE_PREPROCESS_ONLY
PARSE_RESERVED
PARSE_FORBIDDEN
PARSE_DEPRECATED
PARSE_MISSING

Uygulama adımları:
1. Lexer surface manifest oku.
2. Parser contract ile eşleştir.
3. Eksik öğeleri PARSE_MISSING olarak raporla.
4. Preprocessor öğelerini PARSE_PREPROCESS_ONLY yap.
5. Native-only ama parser tarafından tanınan öğeleri PARSE_ACTIVE yap; hedef desteği backend gate’e bırak.

Doğrulama:
parser_surface_matrix.csv üretilmelidir.

------------------------------------------------------------

Emir ID: AST-001
Katman: AST
Hedef dosya: src/parser/ast_contract_validate.fbs
İşlem türü: contract genişletme
Amaç: Parser’ın ürettiği her AST node türü AST contract validator tarafından tanınacaktır.

Uygulama adımları:
1. Parser node üretim noktalarını tara.
2. AST kind sabitlerini tara.
3. ast_contract_validate.fbs içinde bilinmeyen node türlerini kontrol et.
4. Eksik node türleri için validator case ekle.
5. Node türü henüz desteklenmiyorsa AST_UNSUPPORTED_NODE diagnostic üret.

Özellikle kontrol edilecek node aileleri:
CLASS, METHOD, PROPERTY, CONSTRUCTOR, DESTRUCTOR, INTERFACE, IMPLEMENTS, OPERATOR, MAGIC, ENUM, CALL_DLL, CALL_API, IMPORT_SOURCE, INCLUDE_SOURCE

Doğrulama:
ast_contract_report.json içinde unknown_node_count sıfır olmalıdır.

============================================================
5. SEMANTIC / TYPE / SYMBOL EMİRLERİ
============================================================

Emir ID: SEMANTIC-001
Katman: semantic
Hedef dosya: src/build/main_semantic_include_bundle.fbs
Kaynak dosyalar:
src/symbols/symbol_table.fbs
src/symbols/symbol_resolver.fbs
src/symbols/scope_table.fbs
src/type_binding/type_registry.fbs
src/type_binding/type_infer_expr.fbs
src/semantic/semantic_pass.fbs
İşlem türü: include ve pass sırası düzeltme
Amaç: Semantic, symbol ve type katmanları ayrı ama sıralı çalışan hale getirilecektir.

Eklenecek sıra:
1. symbol_table
2. scope_table
3. symbol_resolver
4. type_registry
5. type_infer_expr
6. type_layout
7. semantic_pass
8. semantic gates
9. MIR builder

Uygulama adımları:
1. main_semantic_include_bundle.fbs dosyasını aç.
2. Yukarıdaki dosyaları gerçek path’e göre sırala.
3. Duplicate include varsa kaldırma; önce yorumla ve bundle_manifest içine yaz.
4. semantic_pass sonunda symbol/type/layout/MIR route integrity kontrollerini çağır.

Doğrulama:
semantic_report.json, symbols.json, types.json, layouts.json üretilmelidir.

------------------------------------------------------------

Emir ID: TYPE-001
Katman: type binding
Hedef dosya: src/type_binding/type_infer_expr.fbs
İşlem türü: builtin type registry bağlantısı
Amaç: Builtin fonksiyonların dönüş tipleri dağınık tahminle değil registry üzerinden belirlenecektir.

Uygulama adımları:
1. Builtin fonksiyon listelerini tara.
2. LEN, VAL, STR, LEFT, RIGHT, MID, INSTR, ASC, CHR, ABS, SIN, COS, TAN, LOG, EXP, SQR, RND, TIMER için dönüş tipi tanımla.
3. BIGF, BIGD, BALL, F80, F128 için external FP policy kontrolü ekle.
4. Bilinmeyen builtin sessiz I64 dönmesin; TYPE_INFER_MISSING diagnostic üretsin.

Doğrulama:
type_infer_report.csv içinde her builtin için returnType görünmelidir.

------------------------------------------------------------

Emir ID: SEMANTIC-CLASS-001
Katman: semantic / class layout
Hedef dosya: src/semantic/type_layout* veya mevcut layout bridge dosyası
İşlem türü: class/type layout kesinleştirme
Amaç: Class ve Type field offsetleri backend aşamasına kalmadan semantic/layout aşamasında kesinleşecektir.

Uygulama adımları:
1. TYPE ve CLASS field node’larını tara.
2. Her field için typeName, sizeBytes, alignBytes, offsetBytes hesapla.
3. PROPERTY GET/SET varsa accessor routine adı üret.
4. THIS/ME receiver scope içine yaz.
5. Backend field access dosyaları offset missing hatası vermeden semantic layout sonucunu kullanabilsin.

Doğrulama:
layouts.json içinde her class/type field offseti görünmelidir.

============================================================
6. MIR / CANONICAL MIR EMİRLERİ
============================================================

Emir ID: MIR-001
Katman: MIR
Hedef dosya: src/build/main_canonical_mir_include_bundle.fbs
Kaynak dosya / yeni dosya: src/semantic/semantic_to_canonical_mir_bridge.fbs
İşlem türü: bridge oluşturma
Amaç: semantic/mir hattı ile src/mir canonical hattı birbirine bağlanacaktır.

Uygulama adımları:
1. semantic/mir modelindeki MIRModule, MIRFunction, MIRBlock, MIRInstruction yapılarını tara.
2. src/mir canonical modelindeki karşılıkları tara.
3. Alan eşleşme tablosu oluştur.
4. Eksik alan varsa bridge içinde default değil diagnostic üret.
5. sourceLocation, astNodeId, typeName, operandCount alanları korunacak.

Önerilen çıktı:
mir/semantic_mir.json
mir/canonical_mir.json
mir/mir_bridge_report.csv

Doğrulama:
canonical MIR verify çalışmadan JS/WASM/browser backend çalışmamalıdır.

------------------------------------------------------------

Emir ID: MIR-VERIFY-001
Katman: MIR verification
Hedef dosya: src/semantic/mir_verification_gate.fbs veya src/mir/*verify*
İşlem türü: verify gate zorunlu yapma
Amaç: MIR doğrulama isteğe bağlı rapor değil, backend öncesi zorunlu kapı olacaktır.

Kontrol edilecekler:
1. Boş opcode yok.
2. Unknown opcode yok.
3. operandCount gerçek operand sayısıyla uyumlu.
4. result type boş değil.
5. branch target var.
6. call target var.
7. source location mümkünse dolu.
8. compile-time-only yüzey runtime opcode üretmiyor.
9. target support matrix üretiliyor.

Doğrulama:
mir_verify_report.json içinde status PASS olmadan backend çalışmaz.

============================================================
7. INTERPRETER EMİRLERİ
============================================================

Emir ID: INTERP-001
Katman: interpreter
Hedef dosya: src/interpreter/interpreter.fbs
İşlem türü: include bundle’dan public route dosyasına dönüştürme
Amaç: interpreter.fbs yalnız include dosyası olmayacak; AST ve MIR interpreter route eden public API içerecektir.

Uygulama adımları:
1. Mevcut interpreter.fbs içindeki include’ları koru.
2. UXBRunAstInterpreter ve UXBRunMirInterpreter public bridge fonksiyonlarını ekle.
3. Her iki fonksiyon UXBInterpResult döndürsün.
4. stdoutText, stderrText, returnValue, serviceCallCount alanlarını doldursun.

Önerilen iskelet:
Function UXBRunAstInterpreterPublic(ByRef ast As ASTPool, ByVal rootNode As Integer, ByRef result As UXBInterpResult, ByRef errText As String) As Integer
    ' Mevcut UXBAstInterpRun gerçek fonksiyonuna bağla.
End Function

Function UXBRunMirInterpreterPublic(ByRef mir As MIRModule, ByRef result As UXBInterpResult, ByRef errText As String) As Integer
    ' Mevcut MIR interpreter gerçek fonksiyonuna bağla.
End Function

Doğrulama:
execution/ast_exec_result.json ve execution/mir_exec_result.json üretilebilmelidir.

============================================================
8. RUNTIME / SERVICE EMİRLERİ
============================================================

Emir ID: RUNTIME-001
Katman: runtime/service
Hedef dosya: src/build/main_runtime_service_include_bundle.fbs
Kaynak dosya: src/runtime/file/runtime_file.fbs
İşlem türü: include + service gate bağlantısı
Amaç: File runtime servisleri runtime catalog, signature, gate ve matrix sistemine bağlanacaktır.

Eklenecek yer:
runtime_service_catalog.fbs include satırından sonra,
runtime_service_gate.fbs include satırından önce.

Uygulama adımları:
1. runtime_file.fbs içindeki public servisleri bul.
2. OPEN, CLOSE, GET, PUT, SEEK, EOF, LOF, KILL servislerini catalog içine kaydet.
3. Her servis için argCount, argTypes, returnType, targets, sideEffects doldur.
4. Native-only file servisleri JS/WASM/browser hedeflerinde fail-close diagnostic döndürsün.

Doğrulama:
runtime_route_matrix.json içinde file servisleri görünmelidir.

------------------------------------------------------------

Emir ID: RUNTIME-002
Katman: runtime/string
Hedef dosya: src/build/main_runtime_service_include_bundle.fbs
Kaynak dosya: src/runtime/string/runtime_string.fbs veya mevcut string runtime dosyası
İşlem türü: runtime catalog bağlantısı
Amaç: String builtin servisleri tek runtime service catalog içine bağlanacaktır.

Servisler:
LEN, LEFT$, RIGHT$, MID$, INSTR, VAL, STR$, CHR$, ASC, UCASE$, LCASE$, LTRIM$, RTRIM$, SPACE$, STRING$

Uygulama adımları:
1. Mevcut string runtime dosyasını bul.
2. Yoksa runtime/string/runtime_string_bridge.fbs oluştur.
3. Her servis catalog içine signature ile kaydedilsin.
4. Global buffer kullanan servisler RUNTIME_GLOBAL_BUFFER uyarısı üretsin.

Doğrulama:
runtime_string_services.csv üretilmelidir.

------------------------------------------------------------

Emir ID: RUNTIME-003
Katman: runtime/console
Hedef dosya: src/codegen/x64/x64_codegen_builtin_support_helpers.fbs veya runtime console dosyası
İşlem türü: dummy servis tespiti
Amaç: Sadece ret dönen console servisleri gerçek implementation veya resmi fail-close durumuna alınacaktır.

Kontrol edilecek servisler:
__uxb_runtime_cls
__uxb_runtime_locate
__uxb_runtime_color
__uxb_builtin_getkey
__uxb_builtin_inkey

Uygulama adımları:
1. Bu semboller sadece ret veya xor rax,rax + ret dönüyorsa dummy say.
2. Gerçek implementation varsa runtime service’e bağla.
3. Yoksa dummy olarak bırakma; UNSUPPORTED_RUNTIME_SERVICE diagnostic üret.
4. Coverage matrix içinde durumunu göster.

Doğrulama:
runtime_dummy_services_report.csv içinde dummy_count görünmelidir.

============================================================
9. X64 BACKEND EMİRLERİ
============================================================

Emir ID: X64-MIR-001
Katman: codegen/x64/MIR
Hedef dosya: src/codegen/x64/x64_codegen_policy.fbs
İşlem türü: experimental adlarını kaldırma
Amaç: MIR x64 resmi route olacaktır; experimental adları aktif policy’den kaldırılacaktır.

Uygulama adımları:
1. MIR_X64_EXPERIMENTAL geçen yerleri tara.
2. Aktif policy adı olarak X64_MIR veya MIR_X64 kullan.
3. Eski CLI anahtarı varsa deprecated diagnostic üret.
4. JSON raporda actualEmitter alanı AST_X64 veya MIR_X64 olsun.

Değiştirilecek kavram:
MIR_X64_EXPERIMENTAL → MIR_X64
experimental_mir_emitter_requested → mir_emitter_requested veya deprecated_mir_flag_used

Doğrulama:
x64_codegen_policy.json içinde experimental kelimesi aktif route olarak geçmemelidir.

------------------------------------------------------------

Emir ID: X64-NASM-001
Katman: codegen/x64/NASM
Hedef dosya: src/codegen/x64/nasm_data.fbs
İşlem türü: string literal escape düzeltmesi
Amaç: NASM string literal üretiminde çift tırnaklar silinmeyecek; doğru escape edilecektir.

Mevcut risk:
Replace(textValue, Chr(34), "") kullanımı string içindeki tırnakları yok eder. Bu veri kaybıdır.

Uygulama adımları:
1. UXBNasmStringLiteral fonksiyonunu değiştir.
2. Çift tırnak, ters slash, CR/LF karakterleri güvenli db dizisine çevrilsin.
3. Basit metinlerde okunabilir db "text",0 korunabilir.
4. Karma metinlerde byte listesi üret.

Doğrulama:
ali + çift tırnak + veli örneği gibi string literal veri kaybetmeden NASM çıktısına yazılmalıdır.

------------------------------------------------------------

Emir ID: X64-VARMAP-001
Katman: codegen/x64/var mapping
Hedef dosya: src/codegen/x64/var_mapping.fbs
İşlem türü: kapasite aşımı hatası ekleme
Amaç: VarMapping kapasite aşımında sessiz Exit Sub yapmayacaktır.

Mevcut risk:
If vm.count > 2047 Then Exit Sub satırı hata üretmeden değişken kaydını düşürür.

Uygulama adımları:
1. VarMappingAddLocal fonksiyonunu hata döndüren Function haline getirmek mümkünse değiştir.
2. Public API bozuluyorsa VarMappingAddLocalChecked adında yeni fonksiyon ekle.
3. Kapasite aşımında errText veya diagnostic üret.
4. Çağıran kodlar checked fonksiyona geçirilsin.

Doğrulama:
2048 üstü local kaydında sessiz başarı olmamalıdır.

============================================================
10. X86 BACKEND EMİRLERİ
============================================================

Emir ID: X86-001
Katman: codegen/x86
Hedef dosya: src/codegen/x86/mir_x86_rewrite_from_x64.fbs
İşlem türü: transitional route olarak işaretleme
Amaç: x64 assembly string replace ile x86 üretimi gerçek production backend gibi gösterilmeyecektir.

Uygulama adımları:
1. Bu route’un raporuna TRANSITIONAL_X86_REWRITE yaz.
2. Register mapping çakışmaları diagnostic warning olarak raporlansın.
3. x86 backend result içine transitional=true alanı eklensin.
4. Bu dosya silinmeyecek; legacy/transitional olarak sınıflandırılacak.

Doğrulama:
x86_backend_report.json içinde routeKind=TRANSITIONAL_X86_REWRITE görünmelidir.

============================================================
11. JS / WASM / BROWSER EMİRLERİ
============================================================

Emir ID: WEB-001
Katman: backend/web
Hedef dosya: src/backend/backend_web_pipeline.fbs
İşlem türü: canonical MIR verify bağı
Amaç: JS, WASM ve Browser backendleri native x64 başarısına değil canonical MIR verify sonucuna bağlı çalışacaktır.

Uygulama adımları:
1. backend_web_pipeline.fbs içinde giriş şartını kontrol et.
2. x64 asm üretimi web backend ön şartı olmasın.
3. canonical MIR verify PASS değilse web backend çalışmasın.
4. Native-only surface varsa backend_native_surface_scan diagnostic üretsin.

Doğrulama:
x64 backend başarısız olsa bile canonical MIR geçerli ise JS/WASM route denenebilir.

------------------------------------------------------------

Emir ID: WASM-001
Katman: codegen/wasm/wat
Hedef dosya: src/codegen/wasm/* veya src/codegen/wat/*
İşlem türü: unsupported native yüzey fail-close
Amaç: WASM’da doğrudan karşılığı olmayan BASIC öğeleri sessizce çevrilmeyecek.

Native-only sayılacak örnekler:
CALL(DLL), CALL(API), DECLARE LIB, POKE native address, PEEK native address, OPEN native file, OS direct call, inline ASM

Uygulama adımları:
1. WAT/WASM surface contract içine targetStatus alanı ekle.
2. Desteklenmeyen öğelerde NATIVE_ONLY_UNSUPPORTED_ON_WASM diagnostic üret.
3. Shim ile yapılabilecek öğelerde SHIM_REQUIRED yaz.
4. Host import ile yapılabilecek öğelerde HOST_IMPORT_REQUIRED yaz.

Doğrulama:
wasm_surface_matrix.csv içinde her lexer öğesinin wasm durumu görünmelidir.

============================================================
12. OBJECT / LINK / EXE ARTIFACT EMİRLERİ
============================================================

Emir ID: ARTIFACT-EXE-001
Katman: artifact / external build
Hedef dosya: src/artifacts/exe_artifact_manifest.fbs veya yeni dosya
İşlem türü: artifact manifest oluşturma
Amaç: Derleyici NASM/FreeBASIC/bat/ps1 ile yapılan object ve exe üretimini yeniden icat etmeyecek; bu dış zinciri artifact manifest içinde kayıt altına alacaktır.

Uygulama adımları:
1. Derleyicinin ürettiği asm path kaydedilsin.
2. NASM ile üretilecek obj path kaydedilsin.
3. FreeBASIC veya linker ile üretilecek exe path kaydedilsin.
4. Kullanılan bat/ps1 dosyası path olarak yazılsın.
5. Komutlar sadece manifestte gösterilsin; derleyici dış build scriptlerini yeniden yazmak zorunda değildir.

Manifest alanları:
sourceFile
asmPath
objPath
exePath
nasmCommand
freebasicCommand
linkScriptPath
target
backendRoute
status
diagnostics

Doğrulama:
dist/artifacts/<run_id>/exe_artifact_manifest.json oluşmalıdır.

============================================================
13. COMMON / DIAGNOSTIC / REPORT EMİRLERİ
============================================================

Emir ID: COMMON-JSON-001
Katman: common/json
Hedef dosya: src/common/json_builder.fbs
İşlem türü: güvenli API ekleme
Amaç: JSON builder indent/comma state taşmalarında sessiz clamp yapmayacaktır.

Uygulama adımları:
1. Mevcut UXBJsonBuilder korunacak.
2. Safe wrapper fonksiyonları eklenecek:
   - UXBJsonCanPush
   - UXBJsonPushLevel
   - UXBJsonPopLevel
3. indentLevel > 63 durumunda diagnostic veya errText döndüren API kullanılacak.
4. Eski API kırılmayacak; yeni raporlar safe API kullanacak.

Doğrulama:
Derin nested JSON üretiminde bozuk JSON oluşmamalıdır.

------------------------------------------------------------

Emir ID: COMMON-REPORT-001
Katman: common/report
Hedef dosya: src/common/report_writer.fbs
İşlem türü: klasör oluşturma ve dosya yazma güvenliği
Amaç: Rapor dosyası yazılırken klasör yoksa sessiz hata yerine klasör oluşturulacak veya açık hata dönecektir.

Uygulama adımları:
1. UXBReportEnsureDir helper ekle.
2. UXBReportWriteText çağrısında outPath klasörü yoksa oluştur.
3. Open öncesi Err temizliği yapılacak.
4. Open başarısızsa errText açık yazılacak.
5. Close güvenli yapılacak.

Doğrulama:
dist/artifacts/<run_id>/diagnostics/report.json klasörü yokken bile yazılabilmelidir.

============================================================
14. EMEKLİYE AYIRMA / DOSYA SINIFLANDIRMA EMİRLERİ
============================================================

Emir ID: RETIRED-001
Katman: repository hygiene
Hedef dosya: tools/classify_sources.py veya yeni araç
İşlem türü: dosya sınıflandırma aracı
Amaç: Tüm .fbs/.bas/.bi dosyaları ACTIVE, BRIDGE, LEGACY, RETIRED, GENERATED, TO_REVIEW olarak sınıflandırılacaktır.

Kurallar:
ACTIVE: Ana hatta include edilen ve public fonksiyonu çağrılan dosya.
BRIDGE: Eski/yeni katman arasında adaptör dosya.
LEGACY: Eski ama referans değeri olan dosya.
RETIRED: Aktif hatta kullanılmayacak ama silinmeyecek dosya.
GENERATED: Otomatik üretilmiş tablo/contract dosyası.
TO_REVIEW: Sınıflandırma için yeterli kanıt yok.

Uygulama adımları:
1. src klasörünü tara.
2. include graph çıkar.
3. public Function/Sub/Type listesini çıkar.
4. main bundle dosyalarından erişilebilirlik analizi yap.
5. retired adaylarını doğrudan taşıma; önce CSV üret.

Çıktılar:
source_classification.csv
include_graph.csv
retired_candidates.csv
active_public_api.csv

Doğrulama:
Hiçbir dosya silinmeyecek.

------------------------------------------------------------

Emir ID: RETIRED-002
Katman: retired packaging
Hedef dosya: tools/package_retired_sources.py veya yeni araç
İşlem türü: emekli zip üretme
Amaç: RETIRED adayları kullanıcı onayı olmadan silinmeyecek; zaman damgalı zip içine alınacaktır.

Uygulama adımları:
1. retired_candidates.csv oku.
2. Her dosyanın varlığını doğrula.
3. Klasör ağacını koruyarak retired_uxbasic_YYYY-MM-DD_HHMMSS.zip içine ekle.
4. Zip köküne RETIRED_REASON.txt yaz.
5. Her dosya için teknik neden yaz.
6. Orijinal dosyayı yerinde bırak.

Doğrulama:
Zip oluşur ama src içinden hiçbir dosya kaybolmaz.

============================================================
15. KAPANIŞ HEDEFİ
============================================================

Bu ikinci emir planı bittiğinde amaç şudur:
uXBasic artık “çok dosyalı ama kopuk kaynak yığını” değil,
preprocessor → lexer → parser → AST → semantic/type → MIR → interpreter → backend → artifact
hattı açıkça bağlanmış modüler derleyici olacaktır.

Başarı ölçütü:
1. main_program_entry gerçek ana akışı yönetir.
2. Preprocessor lexer’dan önce çalışır.
3. Parser ve AST ayrı doğrulanır.
4. Semantic ve type ayrı rapor üretir.
5. MIR verify zorunlu hale gelir.
6. AST interpreter ve MIR interpreter ayrı route edilir.
7. x64_ast ve x64_mir ayrı backend olarak görünür.
8. JS/WASM/browser canonical MIR üzerinden çalışır.
9. .asm üretimi object/exe artifact manifest ile dış build zincirine bağlanır.
10. Hiçbir dosya silinmez; emekli dosyalar ziplenir ve gerekçelendirilir.
'''

files["04_DOSYA_EMEKLIYE_AYIRMA_KURALLARI.txt"] = '''DOSYA EMEKLİYE AYIRMA KURALLARI

Bu kurallar uXBasic kaynak ağacında silme, taşıma, legacy ve retired kararları için geçerlidir.

1. Silme yasaktır.
Uygulayıcı yapay zekâ hiçbir dosyayı doğrudan silemez.
Dosya silme yetkisi yalnız kullanıcıdadır.

2. Emekli klasörü çöp değildir.
Emekli dosyalar ileride geri dönebilecek, referans olabilecek veya karşılaştırma için saklanabilecek dosyalardır.

3. Emekliye ayırma önce raporlanır.
Her emekli adayı önce retired_candidates.csv içine yazılır.
Bu CSV olmadan zipleme veya taşıma yapılmaz.

4. Her dosyanın gerekçesi yazılır.
Gerekçe şu biçimde olmalıdır:
- Dosya yolu
- Mevcut görev
- Neden aktif hatta gerekmediği
- Yerini hangi dosyanın aldığı
- Silinmemesi gereken sebep
- Geri dönüş gerekirse hangi durumda kullanılacağı

Kötü gerekçe örneği:
“Planda öyle yazıyordu.”

İyi gerekçe örneği:
“Bu dosya x86 üretimini x64 asm metni üzerinde string replace ile yapıyor. Yeni hedefte x86 için gerçek MIR tabanlı backend planlandığından aktif üretim hattında kullanılmamalı; ancak transitional route ve geçmiş test karşılaştırmaları için saklanmalıdır.”

5. Zip zaman damgalı olacaktır.
Örnek:
retired_uxbasic_2026-06-05_234455.zip

6. Zip içinde klasör ağacı korunacaktır.
src/codegen/x86/mir_x86_rewrite_from_x64.fbs dosyası zip içinde yine:
src/codegen/x86/mir_x86_rewrite_from_x64.fbs
olarak duracaktır.

7. Zip kökünde gerekçe dosyası olacaktır.
RETIRED_REASON.txt veya RETIRED_MANIFEST.csv zip kökünde bulunacaktır.

8. Orijinal dosya yerinde kalacaktır.
Kullanıcı açıkça “taşı” veya “sil” demedikçe dosya kaynak klasöründe kalır.

9. Sınıflandırma değerleri:
ACTIVE: Ana hatta include edilen ve çağrılan dosya.
BRIDGE: İki katman arasında adaptör dosya.
LEGACY: Eski ama referans değeri olan dosya.
TRANSITIONAL: Geçiş çözümü; kalıcı mimari değildir ama şimdilik kullanılabilir.
RETIRED: Aktif hatta kullanılmayacak ama saklanacak dosya.
GENERATED: Otomatik üretilmiş dosya.
TO_REVIEW: Kanıt yetersiz, insan incelemesi gerekir.

10. Retired işlemi kullanıcı onayıyla tamamlanır.
Araç yalnız paket hazırlar.
Son karar kullanıcıdadır.
'''

files["05_KATMAN_BAZLI_KISA_EMIR_LISTESI.txt"] = '''KATMAN BAZLI KISA EMİR LİSTESİ

BUILD
Emir: src/build/main_program_entry.fbs dosyasını oluştur veya güçlendir; CLI → preprocessor → lexer → parser → AST → semantic → type → MIR → interpreter → backend → artifact akışını tek yerden yönetsin.
Emir: main.bas dosyasını ana include bundle dosyalarına indir; yüzlerce doğrudan include varsa bundle dosyalarına taşı; eski listeyi legacy snapshot olarak sakla.

PREPROCESSOR
Emir: preprocessor dosyasını main_frontend_include_bundle.fbs içinde lexer include satırlarından önce bağla; preprocessor sonucu expandedSource olarak lexer’a verilsin.
Emir: %%INCLUDE ve INCLUDE ayrımını yap; %%INCLUDE preprocess katmanında, INCLUDE dil yüzeyinde kalsın.

LEXER
Emir: Lexer keyword/operator/type/preprocessor yüzeyini çıkaran lexer_surface_manifest.csv üretici araç yaz.
Emir: THREAD, PARALEL, MAGIC kanonik; THREAT, PARALLEL, SIHIRLIMETOT deprecated diagnostic olarak işaretlensin.

PARSER
Emir: Parser surface contract dosyasını lexer surface ile eşleştir; her öğe için PARSE_ACTIVE, PARSE_MISSING, PARSE_RESERVED veya PARSE_PREPROCESS_ONLY durumunu yaz.
Emir: parser_surface_matrix.csv üret.

AST
Emir: ast_contract_validate.fbs içinde parser’ın ürettiği her AST node kind için case bulunsun; bilinmeyen node sessiz geçmesin.
Emir: ast_contract_report.json üret.

SEMANTIC
Emir: symbol_table, scope_table, symbol_resolver, type_registry, type_infer_expr, type_layout ve semantic_pass dosyalarını main_semantic_include_bundle.fbs içinde gerçek bağımlılık sırasına göre bağla.
Emir: semantic_report.json, symbols.json, types.json, layouts.json üret.

TYPE
Emir: Builtin fonksiyon dönüş tiplerini registry üzerinden belirle; bilinmeyen builtin sessiz I64 dönmesin.
Emir: BIGF, BIGD, BALL, F80, F128 external FP policy ile doğrulansın.

MIR
Emir: semantic MIR ile canonical MIR arasında semantic_to_canonical_mir_bridge.fbs oluştur veya güçlendir.
Emir: MIR verify gate backend öncesi zorunlu olsun; mir_verify_report.json PASS değilse backend çalışmasın.

INTERPRETER
Emir: interpreter.fbs yalnız include paketi olmasın; AST ve MIR interpreter public route fonksiyonları içersin.
Emir: ast_exec_result.json ve mir_exec_result.json üretimi bağlansın.

RUNTIME
Emir: runtime/file/runtime_file.fbs dosyasını build/main_runtime_service_include_bundle.fbs içine bağla; service signature, arg count, arg type, return type ve target status runtime service gate ile dogrulansın.
Emir: runtime/string servislerini catalog’a bağla; LEN, LEFT$, RIGHT$, MID$, INSTR, VAL, STR$, CHR$, ASC, UCASE$, LCASE$, LTRIM$, RTRIM$, SPACE$, STRING$ listelensin.
Emir: CLS, LOCATE, COLOR, GETKEY, INKEY dummy ise runtime_dummy_services_report.csv içinde açıkça raporlansın.

X64
Emir: x64_codegen_policy.fbs içinde MIR_X64_EXPERIMENTAL aktif policy adını kaldır; MIR_X64 resmi route olsun.
Emir: nasm_data.fbs içinde UXBNasmStringLiteral çift tırnakları silmesin; doğru NASM escape üretsin.
Emir: var_mapping.fbs kapasite aşımında sessiz Exit Sub yapmasın; checked API veya diagnostic üret.

X86
Emir: mir_x86_rewrite_from_x64.fbs transitional route olarak işaretlensin; production backend gibi gösterilmesin.
Emir: x86_backend_report.json içine routeKind=TRANSITIONAL_X86_REWRITE yazılsın.

WEB / JS / WASM
Emir: backend_web_pipeline.fbs canonical MIR verify sonucuna bağlı çalışsın; x64 asm başarısı web için ön şart olmasın.
Emir: WASM’da CALL(DLL), CALL(API), inline ASM, native file, direct OS ve native memory access fail-close diagnostic üretsin.

ARTIFACT
Emir: Derleyici dış NASM/object/link/exe zincirini yeniden icat etmesin; exe_artifact_manifest.json içinde asm, obj, exe, nasmCommand, freebasicCommand, linkScriptPath alanlarını yazsın.

COMMON
Emir: json_builder.fbs için safe depth/comma state API ekle; indentLevel > 63 sessiz clamp olmasın.
Emir: report_writer.fbs klasör yoksa açık hata veya otomatik klasör oluşturma yapsın.

RETIRED
Emir: tools/classify_sources.py yaz; ACTIVE, BRIDGE, LEGACY, TRANSITIONAL, RETIRED, GENERATED, TO_REVIEW sınıflandırması yapsın.
Emir: tools/package_retired_sources.py yaz; retired adaylarını silmeden zaman damgalı zip içine klasör ağacı korunarak paketlesin.
'''

files["06_UYGULAMA_SONRASI_BASARI_OLCUTLERI.txt"] = '''UYGULAMA SONRASI BAŞARI ÖLÇÜTLERİ

1. Derleyici ana akışı tek yerden görülebilir olmalıdır.
Başarı göstergesi:
src/build/main_program_entry.fbs dosyası gerçek orchestration fonksiyonunu içerir.

2. Preprocessor lexer’dan önce çalışmalıdır.
Başarı göstergesi:
preprocess_result.json ve preprocess_source_map.json üretilir.

3. Lexer yüzeyi çıkarılabilir olmalıdır.
Başarı göstergesi:
lexer_surface_manifest.csv oluşur.

4. Parser yüzeyi lexer ile karşılaştırılabilir olmalıdır.
Başarı göstergesi:
parser_surface_matrix.csv oluşur.

5. AST contract doğrulanabilir olmalıdır.
Başarı göstergesi:
ast_contract_report.json içinde unknown_node_count sıfırdır veya her bilinmeyen node açık diagnostic üretir.

6. Semantic, symbol ve type ayrı rapor üretmelidir.
Başarı göstergesi:
semantic_report.json, symbols.json, types.json, layouts.json oluşur.

7. MIR verify backend öncesi zorunlu olmalıdır.
Başarı göstergesi:
mir_verify_report.json PASS değilse x64/js/wasm/browser backend çalışmaz.

8. AST interpreter ve MIR interpreter ayrı çalıştırılabilir olmalıdır.
Başarı göstergesi:
ast_exec_result.json ve mir_exec_result.json üretilebilir.

9. Runtime servisleri catalog ve gate ile denetlenmelidir.
Başarı göstergesi:
runtime_route_matrix.json ve runtime_dummy_services_report.csv oluşur.

10. x64 MIR resmi route olmalıdır.
Başarı göstergesi:
x64_codegen_policy.json içinde aktif route olarak MIR_X64 görünür; experimental aktif route değildir.

11. x86 transitional route olarak raporlanmalıdır.
Başarı göstergesi:
x86_backend_report.json içinde routeKind=TRANSITIONAL_X86_REWRITE yazılıdır.

12. JS/WASM/browser canonical MIR üzerinden yürümelidir.
Başarı göstergesi:
js_surface_matrix.csv, wasm_surface_matrix.csv, browser_surface_matrix.csv oluşur.

13. Object/link/exe dış zincir manifest ile kayıt altına alınmalıdır.
Başarı göstergesi:
exe_artifact_manifest.json oluşur ve asmPath, objPath, exePath, nasmCommand, freebasicCommand, linkScriptPath alanlarını içerir.

14. Hiçbir dosya silinmemelidir.
Başarı göstergesi:
retired adayları önce retired_candidates.csv içinde listelenir; zaman damgalı zip hazırlanır; orijinal dosyalar yerinde kalır.

15. Final coverage matrisi oluşmalıdır.
Başarı göstergesi:
full_coverage_matrix.csv ve layer_coverage_matrix.csv üretilir.
'''

# write files with utf-8-sig to help Windows Notepad/PowerShell show Turkish correctly
for name, content in files.items():
    (base / name).write_text(content, encoding="utf-8-sig")

manifest_lines = ["UXBASIC CODEX EMIRLERI PAKET MANIFESTI", ""]
for name in sorted(files):
    path = base / name
    manifest_lines.append(f"{name}\t{path.stat().st_size} bytes")
(base / "MANIFEST.txt").write_text("\n".join(manifest_lines), encoding="utf-8-sig")

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(base.rglob("*")):
        if path.is_file():
            z.write(path, arcname=path.relative_to(base.parent))

print(str(zip_path))
print("Dosyalar:")
for p in sorted(base.iterdir()):
    print("-", p.name, p.stat().st_size, "bytes")
