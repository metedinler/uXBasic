import re, sys, io
yol = sys.argv[1]
t = io.open(yol, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
tamam = {'171':'1 2','172':'aralik','174':'1 3 4','175':'0.3','176':'5 300 2','178':'5 15 255','182':'aXYd','183':'5','184':'zzz','185':'10','187':'6','188':'1','189':'1'}
say = 0
for n, cikti in tamam.items():
    m = re.search(r'^## S-' + n + r'\b[^\n]*\n', t, re.M)
    if not m:
        print('yok', n); continue
    not_ = ('**G0 yeniden ölçüm 2026-12-29 (Claude):** **Durum:** `YAPILDI` — a18s/s849 ile MIR, x64, JS, WASM dördü de doğru (`'
            + cikti + '`); kanıt `tests/kv_kapanis/s' + n + '_g0_yeniden_olcum` (4/4).' + nl + nl)
    if 'G0 yeniden ölçüm' in t[m.end():m.end()+400]:
        continue
    t = t[:m.end()] + not_ + t[m.end():]
    say += 1
m = re.search(r'^## S-177\b[^\n]*\n', t, re.M)
if m and 'G0 yeniden ölçüm' not in t[m.end():m.end()+400]:
    t = t[:m.end()] + ('**G0 yeniden ölçüm 2026-12-29 (Claude):** **Durum:** `YAPILDI` (tasarım gereği ret: tip eki `$#%!` yasak). '
        'Ret iletisi bozuk (`unknown symbol: leftabc`) → S-850.' + nl + nl) + t[m.end():]
yeni = (nl + '## S-850 — `LEFT$("abc", 2)` gibi `$` ekli ad anlaşılmaz iletiyle reddediliyor (dört motor)' + nl +
 '**Bulundu:** 2026-12-29 (Claude, G0 bayat kayıt denetimi) · **Durum:** `ACIK`' + nl +
 '`PRINT LEFT$("abc", 2)` → `semantic-step3: type: unknown symbol: leftabc`. Ret doğru (tip eki yasak, S-177), ama ileti `$`\'ı ve '
 'parantezi yutup adı birleştiriyor; beklenen: `UXB_TYPE_SUFFIX: $ eki kullanılmaz; LEFT(...) yazın`.' + nl +
 '**Kök neden:** sözcük çözümleyici `$` karakterini sessizce atlıyor (araştırılacak).' + nl)
if '## S-850 ' not in t:
    i = t.find('## S-849')
    j = t.find(nl + '## ', i + 5)
    t = t[:j] + nl + yeni + t[j:] if j > 0 else t + yeni
io.open(yol, 'w', encoding='utf-8', newline='').write(t)
print('islendi', say)
