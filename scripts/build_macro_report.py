"""Assemble the macro-only synthesis and preserve a source-file evidence manifest."""
from pathlib import Path
import csv
import hashlib
import io
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "reports/macro"
RESEARCH = ROOT / "research/macro"
SOURCES = [
    "SRAM_DCIM_MACRO_范围与结构总览.md",
    "SRAM_DCIM_MACRO_位单元与整数数据通路.md",
    "SRAM_DCIM_MACRO_浮点与数值精度.md",
    "SRAM_DCIM_MACRO_阵列映射复用与设计取舍.md",
    "SRAM_DCIM_MACRO_评估时序与可靠性.md",
    "SRAM_DCIM_MACRO_设计方法与技术结论.md",
]
COMBINED = BASE / "SRAM_DCIM_MACRO_技术总结与详细分析.md"
DISPLAY_NAMES={
 'chih_2021_22nm_fullprecision':'22nm全精度整数宏', 'colonnade_65nm':'Colonnade',
 'tsmc_5nm_12t_1r1w':'5nm 12T双端口宏','yan_2022_dynamic_dcc':'28nm动态逻辑宏',
 'tsmc_3nm_int12_parallel':'3nm INT12并行MAC','tsmc_3nm_int8_fp16_compiler':'3nm INT8/FP16 compiler',
 'intel_18a_booth_latch':'18A Booth/latch宏','tsmc_2nm_multi_mac_compiler':'2nm多MAC/weight compiler',
 'joint_alignment_residue_protected':'联合对齐与残数保护宏','mxfp_sdbs_adaptive_pbw':'MXFP可调PBW宏',
 'tcl_sign_embedded_lossless':'TCL符号嵌入宏','etcim_faci_bw_ecc_pcec':'ETCIM',
 'os_cim_dls_rpq':'OS-CIM','oa_cim_mixed_int4_bf16':'OA-CIM',
 'pd_cim_posit_exact_rewrite':'PD-CIM精确POSIT','posit_approx_fcf_macc_amas':'近似POSIT宏',
 'transpose_cwm_dualmode':'双模式转置宏','fp8_hdea_smspa_ssat':'FP8 HDEA宏',
 'mitchell_multiplyfree_8t':'Mitchell近似乘法宏','db6t_sharefloat_v2':'DB6T / ShareFloat v2',
 'star_sram_symmetric_prealign':'STAR-SRAM','d6cim_static_dual_wl':'D6CIM',
}
LABELS={'input':'输入','weight':'权重','output':'输出','latency_cycles':'延迟拍数','ii_cycles':'II拍数',
 'condition':'条件','ii_evidence':'II依据','macro_mm2':'宏面积mm²','includes':'包含范围',
 'mode':'模式','vdd_v':'VDD(V)','frequency_hz':'频率Hz','temperature_c':'温度°C',
 'metrics':'指标','data_conditions':'数据条件','measure_scope':'测量范围','evidence_kind':'证据类型',
 'source_locator':'原文定位','missing_condition_policy':'缺失处理',
 'energy_efficiency_TOPS_W':'能效TOPS/W','throughput_TOPS':'吞吐TOPS',
 'compute_density_TOPS_mm2':'密度TOPS/mm²','energy_efficiency_TFLOPS_W':'能效TFLOPS/W',
 'throughput_TFLOPS':'吞吐TFLOPS','compute_density_TFLOPS_mm2':'密度TFLOPS/mm²'}
EVIDENCE_LABELS={'silicon_measured':'硅测','post_layout_simulation':'版图后仿真',
 'simulation':'仿真','estimated':'估计','paper_estimated':'原文估计','model_evaluated':'模型评估'}


def value(v):
    if v is None: return "未报告/未确认"
    if isinstance(v, list): return "；".join(value(x) for x in v) if v else "未报告/未确认"
    if isinstance(v, dict): return "；".join(f"{LABELS.get(k,k)}: {value(x)}" for k,x in v.items())
    return EVIDENCE_LABELS.get(str(v),str(v))


def cell(v):
    return value(v).replace("|",r"\|").replace("\n"," ")


def sha256_bytes(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assemble():
    catalogue = json.loads((ROOT/"reports/文献总台账.json").read_text(encoding="utf-8"))
    papers = {p["ieee_id"]:p for p in catalogue["papers"]}
    file_to_article={(ROOT/f['path']).resolve():p['publisher_url'] for p in catalogue['papers'] for f in p.get('files',[])}
    matrix_path = RESEARCH/"macro_evidence_matrix.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    records = matrix["records"]
    text = ["# SRAM DCIM MACRO 技术总结与详细分析\n", "# 阅读说明\n",
            "版本日期：2026-12-03。独立宏层专题，基于现有原文；宏的位单元、数据通路、数值与接口是主要分析对象。\n",
            "阅读顺序：结构与边界 → 位单元/整数MAC → 浮点与精度 → 映射/复用/接口 → 评估/时序/可靠性 → 设计方法。后附代表宏证据摘要、绑定条件的工作点及原文索引。\n",
            "PDF包含可点击目录和章节书签。Markdown为可编辑正文；结构化证据表、CSV与教学复算脚本独立保存。该专题没有新增原文下载，也未改变既有全文获取状态。\n"]
    source_components=[]
    for n,name in enumerate(SOURCES,1):
        p=BASE/name
        s=p.read_text(encoding="utf-8")
        # A Git-published synthesis links publisher records; originals stay in the local library.
        def resolve_paper_link(match):
            url=match.group(1)
            if not url.startswith(('https://','http://','#')):
                target=(p.parent/url).resolve()
                if target in file_to_article:return ']('+file_to_article[target]+')'
            return match.group(0)
        s=re.sub(r'\]\(([^)]+)\)',resolve_paper_link,s)
        lines=s.splitlines()
        assert lines[0].startswith("# "),name
        lines[0]=f"# 第{n}章　"+lines[0][2:]
        text.append("\n".join(lines)+"\n")
        source_components.append({"path":p.relative_to(ROOT).as_posix(),
                                  "sha256":hashlib.sha256(p.read_text(encoding='utf-8').encode('utf-8')).hexdigest(),
                                  "sha256_scope":"utf8_lf"})

    text += ["# 附录A　代表宏的证据摘要\n",
             f"本表选取{len(records)}条代表家族记录。它是机制采样，不是独立流片总数，也不是能效排行榜。会议/期刊对应关系、文件SHA、证据性质、缺失项和工作点原始条件见[结构化证据矩阵](../../research/macro/macro_evidence_matrix.json)及[CSV](../../research/macro/macro_evidence_matrix.csv)。\n",
             "| 主版本 / 家族 | 工艺 | 单元 / 存储结构 | 容量bit | 格式 / 算子 | 原文定位 |\n|---|---|---|---|---|---|\n"]
    for d in records:
        ident=str(d['ieee_id'])
        locators=[]
        for loc in d.get('source_locators',[]):locators.extend(re.findall(r'PDF (p[0-9–\-]+)',loc))
        compact='；'.join(dict.fromkeys(locators)) or '详见附录B与证据矩阵'
        name=DISPLAY_NAMES.get(d['design_family'],d['design_family'])
        text.append("|"+"|".join([f"[{ident}](https://ieeexplore.ieee.org/document/{ident}/) / {cell(name)}",cell(d.get('process')),cell(d.get('cell')),cell(d.get('capacity_bits')),cell(d.get('formats'))+" / "+cell(d.get('operator')),cell(compact)])+"|\n")

    text.append("\n# 附录B　工作点、测量边界与缺失条件\n")
    text.append("下列记录逐设计保留原文条件，不将最佳能效与最高吞吐/密度拼接，不对不同算子、格式或稀疏条件排序。null/NR表示该字段未明确报告或本专题未能确认；不等于物理上不存在。宏外数据仅用于标注边界，不能当作宏测量值。\n")
    labels = [('evidence_kind','证据性质'),('cycles_or_ii','周期/II'),('area_boundary','面积范围'),
              ('working_points','工作点'),('sparsity','稀疏与活动'),('measure_scope','测量范围'),('limitations','限制与待确认项')]
    for d in records:
        ident=str(d['ieee_id'])
        text.append(f"\n## {DISPLAY_NAMES.get(d['design_family'],d['design_family'])} / IEEE {ident}\n\n")
        text.append(f"- **容量范围**：{value(d.get('capacity_scope'))}\n")
        for key,label in labels:
            if key=='working_points' and isinstance(d.get(key),list):
                for i,point in enumerate(d[key],1):text.append(f"- **工作点{i}**：{value(point)}\n")
            else:text.append(f"- **{label}**：{value(d.get(key))}\n")
        text.append(f"- **完整原文定位**：{value(d.get('source_locators'))}\n")
        for v in d.get('versions',[]):
            vid=str(v['ieee_id'])
            text.append(f"- **版本**：[{vid}](https://ieeexplore.ieee.org/document/{vid}/)；{value(v.get('conditions_and_differences'))}\n")

    body="\n".join(text)
    ids=sorted(set(re.findall(r"ieeexplore\.ieee\.org/document/(\d+)",body)))
    manifest=[]
    body += "\n# 附录C　引用原文与版本索引\n\n"
    body += "本索引只列本专题实际引用的主目录文献；本地原文文件和哈希保存在[来源清单](../../research/macro/macro_source_manifest.json)。原始全文不随Git发布。参考文献引到文章页，正文同时给出本地PDF页码/原图编号。\n\n"
    for ident in ids:
        if ident not in papers: raise ValueError(f"Uncatalogued citation: {ident}")
        p=papers[ident]
        files=[]
        for f in p.get('files',[]):
            path=ROOT/f['path']
            assert path.is_file(),path
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            assert digest==f['sha256'],f['path']
            files.append({k:f.get(k) for k in ['path','version','sha256','pages','bytes','source_url']})
        assert files, f"Macro synthesis cites an unavailable original: {ident}"
        manifest.append(dict(ieee_id=ident,title=p['title'],publisher_url=p['publisher_url'],files=files,
                             related_publication_ids=p.get('related_publication_ids',[])))
        body+=f"- [{ident}] [{p['title']}]({p['publisher_url']})；关联版本：{value(p.get('related_publication_ids',[])) if p.get('related_publication_ids') else '本索引未列关联版本'}。\n"

    COMBINED.write_text(body,encoding="utf-8")
    standards=[]
    for standard in json.loads((ROOT/'research/numeric_standards_downloads.json').read_text(encoding='utf-8')):
        if standard.get('source_url') in body and standard.get('status')=='verified_pdf':
            check_path=ROOT/standard['path']
            assert sha256_bytes(check_path)==standard['sha256']
            standards.append(standard)
    m=dict(title="SRAM DCIM MACRO专题来源清单",as_of="2026-12-03",new_downloads=0,
           evidence_matrix_records=len(records),cited_article_records=len(manifest),
           base_catalogue_records=catalogue['record_count'],base_local_pdf_records=catalogue['downloaded_papers'],
           source_components=source_components,sources=manifest,standards=standards,
           analysis_scope="既有全文的宏层综合；来源文件存在与SHA校验不等于新增本轮全文阅读声明。")
    (RESEARCH/"macro_source_manifest.json").write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    csv_fields=['ieee_id','design_family','process','cell','capacity_bits','formats','operator','evidence_kind',
                'cycles_or_ii','area_boundary','working_points','sparsity','measure_scope','source_locators','limitations']
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=csv_fields,lineterminator='\n');writer.writeheader()
    for d in records: writer.writerow({k:json.dumps(d.get(k),ensure_ascii=False) if isinstance(d.get(k),(dict,list)) else d.get(k) for k in csv_fields})
    (RESEARCH/"macro_evidence_matrix.csv").write_text(stream.getvalue(),encoding="utf-8-sig",newline='')
    return m


if __name__=="__main__":
    m=assemble()
    print(json.dumps({"report":COMBINED.relative_to(ROOT).as_posix(),"cited_articles":m['cited_article_records'],
                      "matrix_records":m['evidence_matrix_records']},ensure_ascii=False))
