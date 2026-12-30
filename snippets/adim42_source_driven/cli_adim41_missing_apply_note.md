# ADIM42 CLI notu

`src(30.05_4).zip` içinde ADIM41 dosyaları yok:

- `src/cli/cli_registry_adim41.fbs` yok
- `src/cli/cli_output_contract_adim41.fbs` yok
- `src/main_cli_bridge_adim41.fbs` yok
- `src/main_output_contract_bridge_adim41_ext.fbs` yok

Bu nedenle ADIM41 yaması tekrar uygulanmalı veya ADIM42 sonrası ayrıca ADIM41B gerçek output-run gate yapılmalı.

Türkçe aliaslar geri eklenmeyecek:

- `--ayikla` -> hata, öneri `--debug`
- `--sessiz` -> hata, öneri `--quiet`
- `--semantik` -> hata, öneri `--semantic`
