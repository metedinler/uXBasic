# -*- coding: utf-8 -*-
"""
===================================================================
   RAG VERİ HAZIRLAYICI - EMBEDDING, CONTEXT & VECTOR EXPORT
===================================================================
Mimar: Zühtü Mete Dinler & Gemini PRO
Sürüm: 3.1

Bu modül, tüm analiz sonuçlarını birleştirerek RAG (Retrieval-Augmented Generation)
ve LLM sistemleri için optimize edilmiş veri hazırlar:

    - Tüm Analiz Sonuçlarını Birleştirme
    - Embedding için Metin Normalizasyonu
    - Context Window Optimizasyonu
    - JSON/JSONL Export
    - Chunking ve Batching (YENİ)
    - Metadata Zenginleştirme (YENİ)
    - Vektör Database Hazırlığı (YENİ)
    - Sorgu Optimizasyonu (YENİ)
    - RAG Pipeline Konfigürasyonu (YENİ)

NOT: Bu modül, StatikAnalizor, DavranissalAnalizor, CLIAnalizor,
TopolojikAnalizor, KaliteAnalizor ve GuvenlikAnalizor çıktılarını kullanır.
"""

import os
import re
import json
import math
from typing import List, Dict, Any, Set, Optional, Tuple
from collections import defaultdict, Counter
from datetime import datetime
from pathlib import Path


# ============================================================================
# SABİTLER VE YARDIMCI YAPILAR
# ============================================================================

# 🎯 CONTEXT WINDOW AYARLARI
CONTEXT_WINDOW_SIZES = {
    'tiny': 2048,      # 2K - Mobil/Edge
    'small': 4096,     # 4K - Küçük modeller
    'medium': 8192,    # 8K - Orta ölçek (Gemini Pro, GPT-3.5)
    'large': 32768,    # 32K - Büyük modeller (Claude)
    'xlarge': 100000,  # 100K - Ultra büyük (Gemini 1.5)
    'custom': 8000     # Özel boyut
}

# 📋 ÖNERİLEN CHUNK BOYUTLARI
CHUNK_SIZES = {
    'paragraph': 500,
    'section': 1000,
    'document': 2000,
    'module': 5000
}

# 🏷️ METADATA ETİKETLERİ
METADATA_TAGS = {
    'type': ['module', 'function', 'sub', 'type', 'global', 'cli', 'security', 'quality'],
    'severity': ['critical', 'high', 'medium', 'low', 'info'],
    'layer': ['entry', 'bridge', 'utility', 'orchestrator', 'leaf']
}


# ============================================================================
# ANA ANALİZ FONKSİYONU
# ============================================================================

def rag_verisi_hazirla(target_dir: str, 
                       context_size: str = 'medium',
                       chunk_size: str = 'section',
                       export_formats: List[str] = None) -> Dict[str, Any]:
    """
    RAG veri hazırlama ana fonksiyonu.
    
    Args:
        target_dir: Analiz çıktılarının bulunduğu dizin
        context_size: Context window boyutu ('tiny', 'small', 'medium', 'large', 'xlarge')
        chunk_size: Chunk boyutu ('paragraph', 'section', 'document', 'module')
        export_formats: Export formatları (['json', 'jsonl', 'txt'])
    
    Returns:
        Dict: {
            'rag_data': {...},
            'embeddings': [...],
            'context_windows': [...],
            'metadata': {...},
            'summary': {...}
        }
    """
    
    if export_formats is None:
        export_formats = ['json', 'jsonl']
    
    # 1. Çıktı dizinlerini oluştur
    rag_dir = os.path.join(target_dir, "rag")
    os.makedirs(rag_dir, exist_ok=True)
    
    # 2. Tüm analiz sonuçlarını yükle
    analysis_data = _load_all_analysis(target_dir)
    
    if not analysis_data:
        print("[HATA] Hiçbir analiz verisi bulunamadı!")
        return {}
    
    # 3. Modül bazlı veri yapısı oluştur
    rag_data = _build_rag_data(analysis_data)
    
    # 4. Embedding metinleri oluştur
    embedding_texts = _generate_embeddings(rag_data)
    
    # 5. Context window optimize et
    context_windows = _optimize_context_windows(
        rag_data, 
        CONTEXT_WINDOW_SIZES.get(context_size, 8192)
    )
    
    # 6. Metadata zenginleştir
    metadata = _enrich_metadata(rag_data)
    
    # 7. Export işlemleri
    exports = _export_data(
        rag_data, embedding_texts, context_windows, 
        metadata, rag_dir, export_formats
    )
    
    # 8. RAG pipeline konfigürasyonu
    pipeline_config = _generate_pipeline_config(
        rag_data, context_windows, context_size, target_dir
    )
    
    # 9. Özet oluştur
    summary = _create_summary(rag_data, embedding_texts, context_windows)
    
    return {
        'rag_data': rag_data,
        'embeddings': embedding_texts,
        'context_windows': context_windows,
        'metadata': metadata,
        'exports': exports,
        'pipeline_config': pipeline_config,
        'summary': summary
    }


# ============================================================================
# ANALİZ VERİLERİNİ YÜKLEME
# ============================================================================

def _load_all_analysis(target_dir: str) -> Dict[str, Any]:
    """
    Tüm analiz dosyalarını yükle
    """
    data = {}
    
    # Rapor dosyaları
    raporlar = {
        'statik': os.path.join(target_dir, "harita_analiz_bilesik.txt"),
        'davranissal': os.path.join(target_dir, "harita_davranissal_bilesikA.txt"),
        'cli': os.path.join(target_dir, "harita_cli_flowD.txt"),
        'topolojik': os.path.join(target_dir, "haritalar", "harita_gelisimsel_metrikler.txt"),
        'kalite': os.path.join(target_dir, "harita_kalite_metrikleri.txt"),
        'guvenlik': os.path.join(target_dir, "harita_guvenlik_zaaflari.txt")
    }
    
    for name, path in raporlar.items():
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    data[name] = f.read()
            except Exception as e:
                print(f"[UYARI] {name} dosyası okunamadı: {e}")
                data[name] = ""
        else:
            print(f"[BİLGİ] {name} dosyası bulunamadı: {path}")
            data[name] = ""
    
    return data


# ============================================================================
# RAG VERİ YAPISI OLUŞTURMA
# ============================================================================

def _build_rag_data(analysis_data: Dict[str, str]) -> Dict[str, Any]:
    """
    Tüm analiz verilerini birleştirilmiş RAG yapısına dönüştür
    """
    rag_data = {
        'project': {
            'name': os.path.basename(os.path.dirname(os.path.dirname(analysis_data.get('statik', '').split('\n')[0] if analysis_data.get('statik') else ''))),
            'analysis_date': datetime.now().isoformat(),
            'version': '3.1'
        },
        'modules': {},
        'summary': {},
        'statistics': {},
        'recommendations': []
    }
    
    # 1. Statik analiz verilerini parse et
    if analysis_data.get('statik'):
        modules = _parse_static_analysis(analysis_data['statik'])
        rag_data['modules'] = modules
    
    # 2. Davranışsal analiz verilerini ekle
    if analysis_data.get('davranissal'):
        _add_behavioral_data(rag_data, analysis_data['davranissal'])
    
    # 3. CLI analiz verilerini ekle
    if analysis_data.get('cli'):
        _add_cli_data(rag_data, analysis_data['cli'])
    
    # 4. Topolojik analiz verilerini ekle
    if analysis_data.get('topolojik'):
        _add_topological_data(rag_data, analysis_data['topolojik'])
    
    # 5. Kalite analiz verilerini ekle
    if analysis_data.get('kalite'):
        _add_quality_data(rag_data, analysis_data['kalite'])
    
    # 6. Güvenlik analiz verilerini ekle
    if analysis_data.get('guvenlik'):
        _add_security_data(rag_data, analysis_data['guvenlik'])
    
    # 7. Önerileri topla
    _collect_recommendations(rag_data)
    
    # 8. İstatistikleri hesapla
    _calculate_statistics(rag_data)
    
    return rag_data


def _parse_static_analysis(content: str) -> Dict[str, Any]:
    """
    Statik analiz metnini parse et
    """
    # modules = {}
    # current_module = None
    
    # lines = content.split('\n')
    # module_regex = re.compile(r'📦 MODÜL:\s*([a-zA-Z0-9_\.]+)')
    # # type_regex = re.compile(r'🔹 TANIMLI TİPLER.*?:\s*(.*?)(?:\n\n|\Z)', re.DOTALL)
    # # func_regex = re.compile(r'🔸 TANIMLI FONKSİYONLAR.*?:\s*(.*?)(?:\n\n|\Z)', re.DOTALL)
    # # sub_regex = re.compile(r'⚙️\s*TANIMLI ALT PROGRAMLAR.*?:\s*(.*?)(?:\n\n|\Z)', re.DOTALL)
    # # global_regex = re.compile(r'🌐 GLOBAL DURUM.*?:\s*(.*?)(?:\n\n|\Z)', re.DOTALL)
    # # local_regex = re.compile(r'🔒 SAF MODÜLER / LOKAL DEĞİŞKENLER.*?:\s*(.*?)(?:\n\n|\Z)', re.DOTALL)
    # # calls_regex = re.compile(r'🔗 DIŞ KOD ÇAĞRILARI.*?:\s*(.*?)(?:\n\n|\Z)', re.DOTALL)
    # # layer_regex = re.compile(r'🛡️\s*MİMARİ KATMAN\s*:\s*(.*?)(?:\n|\Z)')
    
    # for line in lines:
    #     module_match = module_regex.search(line)
    #     if module_match:
    #         current_module = module_match.group(1).strip()
    #         modules[current_module] = {
    #             'name': current_module,
    #             'types': [],
    #             'functions': [],
    #             'subs': [],
    #             'globals': [],
    #             'locals': [],
    #             'calls': [],
    #             'layer': 'Bilinmiyor',
    #             'behavior': {},
    #             'cli': {},
    #             'quality': {},
    #             'security': [],
    #             'topology': {}
    #         }
    

    """
    Statik analiz metnini ayrıştırır.
    Her modül için; types, functions, subs, globals, locals, calls, layer bilgilerini çıkarır.
    """
    modules = {}
    current_module = None
    
    lines = content.split('\n')
    module_regex = re.compile(r'📦 MODÜL:\s*([a-zA-Z0-9_\.]+)')
    
    # Bölüm başlıkları
    type_header = '🔹 TANIMLI TİPLER'
    func_header = '🔸 TANIMLI FONKSİYONLAR'
    sub_header = '⚙️  TANIMLI ALT PROGRAMLAR'
    global_header = '🌐 GLOBAL DURUM'
    local_header = '🔒 SAF MODÜLER / LOKAL DEĞİŞKENLER'
    calls_header = '🔗 DIŞ KOD ÇAĞRILARI'
    layer_header = '🛡️  MİMARİ KATMAN'
    
    i = 0
    while i < len(lines):
        line = lines[i]
        m = module_regex.search(line)
        if m:
            current_module = m.group(1).strip()
            modules[current_module] = {
                'name': current_module,
                'types': [],
                'functions': [],
                'subs': [],
                'globals': [],
                'locals': [],
                'calls': [],
                'layer': 'Bilinmiyor',
                'behavior': {},
                'cli': {},
                'quality': {},
                'security': [],
                'topology': {}
            }
            i += 1
            continue
        
        if current_module and line.strip().startswith(type_header):
            i += 1
            # Bir sonraki satırda liste gelir
            if i < len(lines):
                list_line = lines[i].strip()
                if list_line.startswith('  ') or list_line.startswith('['):
                    items = _parse_list(list_line)
                    modules[current_module]['types'] = items
        elif current_module and line.strip().startswith(func_header):
            i += 1
            if i < len(lines):
                list_line = lines[i].strip()
                if list_line.startswith('  ') or list_line.startswith('['):
                    items = _parse_list(list_line)
                    modules[current_module]['functions'] = items
        elif current_module and line.strip().startswith(sub_header):
            i += 1
            if i < len(lines):
                list_line = lines[i].strip()
                if list_line.startswith('  ') or list_line.startswith('['):
                    items = _parse_list(list_line)
                    modules[current_module]['subs'] = items
        elif current_module and line.strip().startswith(global_header):
            i += 1
            if i < len(lines):
                list_line = lines[i].strip()
                if list_line.startswith('  ') or list_line.startswith('['):
                    items = _parse_list(list_line)
                    modules[current_module]['globals'] = items
        elif current_module and line.strip().startswith(local_header):
            i += 1
            if i < len(lines):
                list_line = lines[i].strip()
                if list_line.startswith('  ') or list_line.startswith('['):
                    items = _parse_list(list_line)
                    modules[current_module]['locals'] = items
        elif current_module and line.strip().startswith(calls_header):
            i += 1
            if i < len(lines):
                list_line = lines[i].strip()
                if list_line.startswith('  ') or list_line.startswith('['):
                    items = _parse_list(list_line)
                    modules[current_module]['calls'] = items
        elif current_module and line.strip().startswith(layer_header):
            # "🛡️  MİMARİ KATMAN  : APPLICATION / MAIN ENTRY (Skor: 5)"
            layer_part = line.split(':', 1)[-1].strip()
            modules[current_module]['layer'] = layer_part
        
        i += 1
    
    return modules
 
def _add_behavioral_data(rag_data: Dict[str, Any], content: str) -> None:

    """
    Davranışsal analiz raporundan (harita_davranissal_bilesikA.txt)
    state mutasyon, type coupling, guard clause, kohezyon bilgilerini modüllere ekler.
    """
    module_regex = re.compile(r'📦 MODÜL DAVRANIŞ ANALİZİ:\s*([a-zA-Z0-9_\.]+)')
    lines = content.split('\n')
    current_module = None
    
    # Regex'ler
    mutated_regex = re.compile(r'🔴 Değiştirilen \(Write\):\s*(.*?)(?:\n|$)')
    read_only_regex = re.compile(r'🟢 Sadece Okunan \(Read\):\s*(.*?)(?:\n|$)')
    byref_regex = re.compile(r'📥 Referans \(ByRef\):\s*(.*?)(?:\n|$)')
    byval_regex = re.compile(r'📦 Değer Kopyası \(ByVal\):\s*(.*?)(?:\n|$)')
    guard_regex = re.compile(r'Guard Clause Sayısı:\s*(\d+)')
    cohesion_regex = re.compile(r'KOHEZYON SKORU\s*:\s*([\d.]+)')
    layer_cat_regex = re.compile(r'MİMARİ KATMAN KATEGORİSİ\s*:\s*(.*?)(?:\n|$)')
    layer_score_regex = re.compile(r'Mimarî Ağırlık Skoru:\s*(\d+)')
    
    for line in lines:
        m = module_regex.search(line)
        if m:
            current_module = m.group(1).strip()
            if current_module not in rag_data['modules']:
                rag_data['modules'][current_module] = {
                    'name': current_module,
                    'behavior': {},
                    'types': [], 'functions': [], 'subs': [], 'globals': [], 'locals': [], 'calls': [],
                    'layer': 'Bilinmiyor', 'cli': {}, 'quality': {}, 'security': [], 'topology': {}
                }
            continue
        
        if current_module:
            # State mutasyonları - Write
            mut_match = mutated_regex.search(line)
            if mut_match:
                items = _parse_list(mut_match.group(1).strip())
                rag_data['modules'][current_module]['behavior']['mutated_globals'] = items
            
            # Read-only
            ro_match = read_only_regex.search(line)
            if ro_match:
                items = _parse_list(ro_match.group(1).strip())
                rag_data['modules'][current_module]['behavior']['read_only_globals'] = items
            
            # Type coupling ByRef
            byref_match = byref_regex.search(line)
            if byref_match:
                items = _parse_list(byref_match.group(1).strip())
                rag_data['modules'][current_module]['behavior']['type_coupling_byref'] = items
            
            # Type coupling ByVal
            byval_match = byval_regex.search(line)
            if byval_match:
                items = _parse_list(byval_match.group(1).strip())
                rag_data['modules'][current_module]['behavior']['type_coupling_byval'] = items
            
            # Guard clause count
            guard_match = guard_regex.search(line)
            if guard_match:
                rag_data['modules'][current_module]['behavior']['guard_clauses_count'] = int(guard_match.group(1))
            
            # Cohesion score
            cohesion_match = cohesion_regex.search(line)
            if cohesion_match:
                rag_data['modules'][current_module]['behavior']['cohesion_score'] = float(cohesion_match.group(1))
            
            # Layer category
            cat_match = layer_cat_regex.search(line)
            if cat_match:
                rag_data['modules'][current_module]['behavior']['layer_category'] = cat_match.group(1).strip()
            
            # Layer score
            score_match = layer_score_regex.search(line)
            if score_match:
                rag_data['modules'][current_module]['behavior']['layer_score'] = int(score_match.group(1))

def _add_cli_data(rag_data: Dict[str, Any], content: str) -> None:
    """CLI analiz verilerini ekle"""
    # Parse CLI data

    """
    CLI analiz raporundan (harita_cli_flowD.txt) CLI kullanım istatistiklerini,
    deprecated flag'leri ve exit code'ları modüllere ekler.
    """
    # Kullanım istatistikleri bölümünü bul
    usage_section = re.search(r'📊 CLI KULLANIM İSTATİSTİKLERİ(.*?)(?=\n\n|\Z)', content, re.DOTALL)
    if usage_section:
        cli_stats = {}
        for line in usage_section.group(1).split('\n'):
            if ':' in line:
                parts = line.strip().split(':')
                if len(parts) == 2:
                    flag = parts[0].strip()
                    count_match = re.search(r'\d+', parts[1])
                    if count_match:
                        cli_stats[flag] = int(count_match.group())
        rag_data['cli_stats'] = cli_stats
    
    # Deprecated kullanımlar
    dep_matches = re.findall(r'⚠️ (--[a-zA-Z0-9_-]+) -> (.*?)\n', content)
    if dep_matches:
        rag_data['deprecated_flags'] = [{'flag': f, 'suggestion': s} for f, s in dep_matches]
    
    # Exit code'ları modüllere ekle
    module_regex = re.compile(r'📦\s*([a-zA-Z0-9_\.]+):\s*\[(.*?)\]')
    for match in module_regex.finditer(content):
        mod_name = match.group(1).strip()
        codes_str = match.group(2).strip()
        if codes_str and codes_str != 'Exit code yok':
            codes = [c.strip() for c in codes_str.split(',')]
            if mod_name in rag_data['modules']:
                rag_data['modules'][mod_name]['cli']['exit_codes'] = codes


def _add_topological_data(rag_data: Dict[str, Any], content: str) -> None:
    """Topolojik analiz verilerini ekle
    Parse topological data
   
    Topolojik analiz raporundan (harita_gelisimsel_metrikler.txt)
    döngüsel bağımlılık, katman sayısı, kritik modül bilgilerini ekler.
    """
    topology = {}
    
    # Döngü sayısı
    cycle_match = re.search(r'Kritik Döngüsel Kilitlenme\s*:\s*(\d+)', content)
    if cycle_match:
        topology['cycle_count'] = int(cycle_match.group(1))
    
    # Maksimum derinlik
    max_depth_match = re.search(r'Maksimum Derinlik\s*:\s*(\d+)', content)
    if max_depth_match:
        topology['max_depth'] = int(max_depth_match.group(1))
    
    # Ortalama derinlik
    avg_depth_match = re.search(r'Ortalama Derinlik\s*:\s*([\d.]+)', content)
    if avg_depth_match:
        topology['avg_depth'] = float(avg_depth_match.group(1))
    
    # Kritik merkez modüller (ilk 5)
    critical_section = re.search(r'KRİTİK ETKİ MERKEZLERİ(.*?)(?=\n\n|\Z)', content, re.DOTALL)
    if critical_section:
        modules = re.findall(r'💎 Modül:\s*([a-zA-Z0-9_\.]+)', critical_section.group(1))
        if modules:
            topology['critical_modules'] = modules[:10]  # ilk 10
    
    # Katman dağılımı
    layer_section = re.search(r'TOPOLOJİK DERLEME KATMANLARI(.*?)(?=\n\n|\Z)', content, re.DOTALL)
    if layer_section:
        layer_dist = {}
        for line in layer_section.group(1).split('\n'):
            if 'KATMAN' in line and ':' in line:
                parts = line.split(':')
                if len(parts) >= 2:
                    layer_name = parts[0].strip()
                    count_match = re.search(r'(\d+) modül', parts[1])
                    if count_match:
                        layer_dist[layer_name] = int(count_match.group(1))
        topology['layer_distribution'] = layer_dist
    
    rag_data['topology'] = topology


def _add_quality_data(rag_data: Dict[str, Any], content: str) -> None:
    """Kalite analiz verilerini ekle
    Parse quality data
    Kalite analiz raporundan (harita_kalite_metrikleri.txt)
    ortalama bakım skoru, karmaşıklık, kod kokusu sayısını ekler.
    """
    quality = {}
    
    # Ortalama Bakım Skoru
    mi_match = re.search(r'Ortalama Bakım Skoru\s*:\s*([\d.]+)', content)
    if mi_match:
        quality['avg_maintainability'] = float(mi_match.group(1))
    
    # Ortalama Karmaşıklık
    comp_match = re.search(r'Ortalama Karmaşıklık\s*:\s*([\d.]+)', content)
    if comp_match:
        quality['avg_complexity'] = float(comp_match.group(1))
    
    # Ortalama Yorum Oranı
    comment_match = re.search(r'Ortalama Yorum Oranı\s*:\s*([\d.]+)', content)
    if comment_match:
        quality['avg_comment_ratio'] = float(comment_match.group(1))
    
    # Toplam Kod Kokusu
    smell_match = re.search(r'Toplam Kod Kokusu\s*:\s*(\d+)', content)
    if smell_match:
        quality['total_smells'] = int(smell_match.group(1))
    
    # Modül bazlı kalite metrikleri (opsiyonel)
    module_regex = re.compile(r'📦 ([a-zA-Z0-9_\.]+)\s*\n.*?Bakım Skoru\s*:\s*([\d.]+)', re.DOTALL)
    for match in module_regex.finditer(content):
        mod_name = match.group(1).strip()
        mi = float(match.group(2))
        if mod_name in rag_data['modules']:
            rag_data['modules'][mod_name]['quality']['maintainability'] = mi
    
    rag_data['quality'] = quality


def _add_security_data(rag_data: Dict[str, Any], content: str) -> None:
    """Güvenlik analiz verilerini ekle"""
    # Parse security data

    """
    Güvenlik analiz raporundan (harita_guvenlik_zaaflari.txt)
    kritik ve yüksek riskli zafiyet sayılarını ekler.
    """
    security = {}
    
    critical = re.search(r'Kritik Açık \(CRITICAL\)\s*:\s*(\d+)', content)
    high = re.search(r'Yüksek Risk \(HIGH\)\s*:\s*(\d+)', content)
    medium = re.search(r'Orta Risk \(MEDIUM\)\s*:\s*(\d+)', content)
    low = re.search(r'Düşük Risk \(LOW\)\s*:\s*(\d+)', content)
    
    if critical:
        security['critical_count'] = int(critical.group(1))
    if high:
        security['high_count'] = int(high.group(1))
    if medium:
        security['medium_count'] = int(medium.group(1))
    if low:
        security['low_count'] = int(low.group(1))
    
    # Toplam
    security['total_vulnerabilities'] = sum(security.values())
    
    # Modül bazlı zafiyetler (isteğe bağlı)
    module_regex = re.compile(r'📦 ([a-zA-Z0-9_\.]+)\s*\n.*?Kritik Açık\s*:\s*(\d+)', re.DOTALL)
    for match in module_regex.finditer(content):
        mod_name = match.group(1).strip()
        crit = int(match.group(2))
        if mod_name in rag_data['modules']:
            rag_data['modules'][mod_name]['security'].append({'critical': crit})
    
    rag_data['security'] = security


# ============================================================================
# EMBEDDING METİNLERİ OLUŞTURMA
# ============================================================================

def _generate_embeddings(rag_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Embedding için optimize edilmiş metinler oluştur
    """
    embeddings = []
    
    for module_name, module_data in rag_data.get('modules', {}).items():
        # Module için embedding metni
        embedding_text = _create_embedding_text(module_name, module_data)
        
        embeddings.append({
            'id': module_name,
            'type': 'module',
            'text': embedding_text,
            'metadata': {
                'name': module_name,
                'layer': module_data.get('layer', 'Bilinmiyor'),
                'functions': len(module_data.get('functions', [])),
                'subs': len(module_data.get('subs', [])),
                'types': len(module_data.get('types', [])),
                'globals': len(module_data.get('globals', [])),
                'calls': len(module_data.get('calls', []))
            }
        })
        
        # Fonksiyonlar için ayrı embedding
        for func in module_data.get('functions', []):
            embeddings.append({
                'id': f"{module_name}:{func}",
                'type': 'function',
                'text': f"Function {func} in module {module_name}: {_get_function_context(module_data, func)}",
                'metadata': {
                    'module': module_name,
                    'function': func,
                    'type': 'function'
                }
            })
    
    return embeddings


def _create_embedding_text(module_name: str, module_data: Dict[str, Any]) -> str:
    """
    Modül için embedding metni oluştur
    """
    parts = [
        f"Module: {module_name}",
        f"Layer: {module_data.get('layer', 'Bilinmiyor')}",
        f"Functions: {', '.join(module_data.get('functions', [])[:10])}",
        f"Subs: {', '.join(module_data.get('subs', [])[:10])}",
        f"Types: {', '.join(module_data.get('types', [])[:10])}",
        f"Globals: {', '.join(module_data.get('globals', [])[:10])}",
        f"Calls: {', '.join(module_data.get('calls', [])[:10])}"
    ]
    
    return ' | '.join(parts)


def _get_function_context(module_data: Dict[str, Any], func_name: str) -> str:
    """
    Fonksiyon bağlamını oluştur
    """
    # Basitleştirilmiş
    return f"Function {func_name} in module with {len(module_data.get('functions', []))} total functions"


# ============================================================================
# CONTEXT WINDOW OPTIMIZASYONU
# ============================================================================

def _optimize_context_windows(rag_data: Dict[str, Any], max_tokens: int) -> List[Dict[str, Any]]:
    """
    Context window'ları optimize et
    """
    context_windows = []
    current_window = {
        'tokens': 0,
        'content': [],
        'modules': []
    }
    
    for module_name, module_data in rag_data.get('modules', {}).items():
        module_text = _module_to_text(module_name, module_data)
        module_tokens = len(module_text) // 4  # Yaklaşık token hesabı
        
        if current_window['tokens'] + module_tokens > max_tokens:
            if current_window['content']:
                context_windows.append(current_window)
            current_window = {
                'tokens': 0,
                'content': [],
                'modules': []
            }
        
        current_window['content'].append(module_text)
        current_window['modules'].append(module_name)
        current_window['tokens'] += module_tokens
    
    if current_window['content']:
        context_windows.append(current_window)
    
    return context_windows


def _module_to_text(module_name: str, module_data: Dict[str, Any]) -> str:
    """
    Modülü metne dönüştür
    """
    return f"""
Module: {module_name}
  Layer: {module_data.get('layer', 'Bilinmiyor')}
  Functions: {', '.join(module_data.get('functions', [])[:5])}
  Subs: {', '.join(module_data.get('subs', [])[:5])}
  Types: {', '.join(module_data.get('types', [])[:5])}
  Globals: {', '.join(module_data.get('globals', [])[:5])}
  Calls: {', '.join(module_data.get('calls', [])[:5])}
"""


# ============================================================================
# METADATA ZENGİNLEŞTİRME
# ============================================================================

def _enrich_metadata(rag_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Metadata zenginleştirme
    """
    metadata = {
        'project': rag_data.get('project', {}),
        'total_modules': len(rag_data.get('modules', {})),
        'total_functions': 0,
        'total_subs': 0,
        'total_types': 0,
        'total_globals': 0,
        'total_calls': 0,
        'layer_distribution': defaultdict(int),
        'type_distribution': defaultdict(int),
        'severity_counts': defaultdict(int),
        'tags': []
    }
    
    for module_data in rag_data.get('modules', {}).values():
        metadata['total_functions'] += len(module_data.get('functions', []))
        metadata['total_subs'] += len(module_data.get('subs', []))
        metadata['total_types'] += len(module_data.get('types', []))
        metadata['total_globals'] += len(module_data.get('globals', []))
        metadata['total_calls'] += len(module_data.get('calls', []))
        
        layer = module_data.get('layer', 'Bilinmiyor')
        metadata['layer_distribution'][layer] += 1
    
    return dict(metadata)


# ============================================================================
# EXPORT İŞLEMLERİ
# ============================================================================

def _export_data(
    rag_data: Dict[str, Any],
    embeddings: List[Dict[str, Any]],
    context_windows: List[Dict[str, Any]],
    metadata: Dict[str, Any],
    rag_dir: str,
    formats: List[str]
) -> Dict[str, str]:
    """
    Verileri belirtilen formatlarda export et
    """
    exports = {}
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 1. JSON Export
    if 'json' in formats:
        json_path = os.path.join(rag_dir, f"rag_data_{timestamp}.json")
        export_data = {
            'rag_data': rag_data,
            'embeddings': embeddings,
            'context_windows': context_windows,
            'metadata': metadata,
            'export_date': datetime.now().isoformat()
        }
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, default=str)
        exports['json'] = json_path
    
    # 2. JSONL Export
    if 'jsonl' in formats:
        jsonl_path = os.path.join(rag_dir, f"rag_embeddings_{timestamp}.jsonl")
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for emb in embeddings:
                f.write(json.dumps(emb, default=str) + '\n')
        exports['jsonl'] = jsonl_path
        # Chroma / generic vector DB uyumlu sade kayıt
        simple_path = os.path.join(rag_dir, f"rag_chroma_ready_{timestamp}.jsonl")
        with open(simple_path, 'w', encoding='utf-8') as sf:
            for emb in embeddings:
                sf.write(json.dumps({
                    "id": emb.get("id"),
                    "document": emb.get("text"),
                    "metadata": emb.get("metadata", {})
                }, ensure_ascii=False) + "\n")
        exports['chroma_jsonl'] = simple_path

    
    # 3. TXT Export
    if 'txt' in formats:
        txt_path = os.path.join(rag_dir, f"rag_summary_{timestamp}.txt")
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("   RAG VERİ HAZIRLAMA RAPORU\n")
            f.write("="*70 + "\n\n")
            f.write(f"Oluşturma Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write(f"Toplam Modül: {len(rag_data.get('modules', {}))}\n")
            f.write(f"Toplam Embedding: {len(embeddings)}\n")
            f.write(f"Context Window Sayısı: {len(context_windows)}\n")
            f.write("\n" + "="*70 + "\n")
            f.write("MODÜL LİSTESİ:\n")
            f.write("="*70 + "\n\n")
            for module_name in rag_data.get('modules', {}).keys():
                f.write(f"  📦 {module_name}\n")
        exports['txt'] = txt_path
    
    # 4. Context Window Export
    context_path = os.path.join(rag_dir, f"rag_context_{timestamp}.txt")
    with open(context_path, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("   RAG CONTEXT WINDOWS\n")
        f.write("="*70 + "\n\n")
        for idx, window in enumerate(context_windows, 1):
            f.write(f"Context Window #{idx} ({window['tokens']} token)\n")
            f.write("-"*50 + "\n")
            f.write(f"Modules: {', '.join(window['modules'])}\n")
            f.write("-"*50 + "\n")
            f.write('\n'.join(window['content']))
            f.write("\n\n")
    exports['context'] = context_path
    
    print(f"-> RAG verileri {rag_dir} dizinine export edildi.")
    print(f"   📄 JSON: {exports.get('json', 'Yok')}")
    print(f"   📄 JSONL: {exports.get('jsonl', 'Yok')}")
    print(f"   📄 TXT: {exports.get('txt', 'Yok')}")
    print(f"   📄 Context: {exports.get('context', 'Yok')}")
    
    return exports


# ============================================================================
# RAG PIPELINE KONFIGÜRASYONU
# ============================================================================

def _generate_pipeline_config(
    rag_data: Dict[str, Any],
    context_windows: List[Dict[str, Any]],
    context_size: str,
    target_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    RAG pipeline konfigürasyonu oluştur
    """
    
    config = {
        'version': '3.1',
        'created_at': datetime.now().isoformat(),
        'context_size': context_size,
        'context_windows': len(context_windows),
        'total_modules': len(rag_data.get('modules', {})),
        'embedding_config': {
            'model': 'recommended: text-embedding-3-small',
            'dimensions': 1536,
            'normalize': True
        },
        'retrieval_config': {
            'top_k': 10,
            'similarity_threshold': 0.7,
            'rerank': True
        },
        'generation_config': {
            'model': 'recommended: gemini-2.0-flash',
            'temperature': 0.3,
            'max_tokens': 4096
        },
        'chunking_config': {
            'strategy': 'semantic',
            'chunk_size': 1000,
            'overlap': 200
        },
        'metadata_fields': [
            'module_name',
            'layer',
            'functions_count',
            'subs_count',
            'types_count',
            'globals_count',
            'calls_count',
            'security_score',
            'quality_score',
            'maintainability_index'
        ],
        'query_templates': [
            'Kod hakkında genel bilgi',
            'Belirli bir modül veya fonksiyon',
            'Güvenlik açıkları',
            'Kod kalitesi metrikleri',
            'Bağımlılık analizi',
            'CLI kullanımı',
            'Mimari tasarım'
        ]
    }
    
    # Konfigürasyonu kaydet
    if target_dir:
        config_path = os.path.join(target_dir, "rag_pipeline_config.json")
    else:
        config_path = os.path.abspath("rag_pipeline_config.json")

    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, default=str)
    
    print(f"-> RAG pipeline konfigürasyonu oluşturuldu: {config_path}")
    
    return config


# ============================================================================
# ÖNERİLERİ TOPLAMA
# ============================================================================

def _collect_recommendations(rag_data: Dict[str, Any]) -> None:
    """
    Tüm analizlerden önerileri topla
    """
    recommendations = []
    
    # Kalite önerileri
    if rag_data.get('quality_recommendations'):
        recommendations.extend(rag_data['quality_recommendations'])
    
    # Güvenlik önerileri
    if rag_data.get('security_recommendations'):
        recommendations.extend(rag_data['security_recommendations'])
    
    # Mimari öneriler
    if rag_data.get('architectural_recommendations'):
        recommendations.extend(rag_data['architectural_recommendations'])
    
    rag_data['recommendations'] = recommendations


# ============================================================================
# İSTATİSTİKLERİ HESAPLAMA
# ============================================================================

def _calculate_statistics(rag_data: Dict[str, Any]) -> None:
    """
    İstatistikleri hesapla
    """
    stats = {
        'total_modules': len(rag_data.get('modules', {})),
        'total_functions': 0,
        'total_subs': 0,
        'total_types': 0,
        'total_globals': 0,
        'total_calls': 0,
        'avg_functions_per_module': 0,
        'avg_subs_per_module': 0,
        'avg_types_per_module': 0,
        'avg_globals_per_module': 0,
        'avg_calls_per_module': 0
    }
    
    modules = rag_data.get('modules', {})
    if modules:
        for module_data in modules.values():
            stats['total_functions'] += len(module_data.get('functions', []))
            stats['total_subs'] += len(module_data.get('subs', []))
            stats['total_types'] += len(module_data.get('types', []))
            stats['total_globals'] += len(module_data.get('globals', []))
            stats['total_calls'] += len(module_data.get('calls', []))
        
        count = len(modules)
        stats['avg_functions_per_module'] = stats['total_functions'] / count
        stats['avg_subs_per_module'] = stats['total_subs'] / count
        stats['avg_types_per_module'] = stats['total_types'] / count
        stats['avg_globals_per_module'] = stats['total_globals'] / count
        stats['avg_calls_per_module'] = stats['total_calls'] / count
    
    rag_data['statistics'] = stats


# ============================================================================
# ÖZET OLUŞTURMA
# ============================================================================

def _create_summary(
    rag_data: Dict[str, Any],
    embeddings: List[Dict[str, Any]],
    context_windows: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    RAG veri hazırlama özetini oluştur
    """
    
    return {
        'total_modules': len(rag_data.get('modules', {})),
        'total_embeddings': len(embeddings),
        'total_context_windows': len(context_windows),
        'total_recommendations': len(rag_data.get('recommendations', [])),
        'export_date': datetime.now().isoformat(),
        'embedding_types': {
            'module': len([e for e in embeddings if e.get('type') == 'module']),
            'function': len([e for e in embeddings if e.get('type') == 'function'])
        },
        'statistics': rag_data.get('statistics', {})
    }


# ============================================================================
# YARDIMCI FONKSİYONLAR
# ============================================================================

def _extract_section(content: str, pattern: str) -> str:
    """
    Metinden bölüm çıkar
    """
    match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""


def _parse_list(text: str) -> List[str]:
    """
    Virgülle ayrılmış listeyi parse et
    """
    if not text or text == '[Yok]':
        return []
    items = re.findall(r'\b[a-zA-Z0-9_]+\b', text)
    return items


# ============================================================================
# KENDİ KENDİNE TEST
# ============================================================================

if __name__ == "__main__":
    print("RAGVeriHazirlayici modülü yüklendi.")
    print("Tüm analiz sonuçlarını birleştirir ve RAG için optimize eder.")
    print("Embedding metinleri, context window'lar ve JSON export oluşturur.")
    print("\nKullanım: rag_verisi_hazirla(target_dir, context_size='medium', chunk_size='section')")