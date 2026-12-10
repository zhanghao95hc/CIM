"""Assemble the chronological SRAM DCIM study without changing the existing library."""
from pathlib import Path
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'reports/evolution'
RESEARCH=ROOT/'research/evolution'
SOURCE=BASE/'SRAM_DCIM_技术路线演进与PPA研究.md'
MODULES=[
 'SRAM_DCIM_演进主线与判读方法.md',
 'SRAM_DCIM_早期起点与范围.md',
 'SRAM_DCIM_2020-2023_整数宏演进.md',
 'SRAM_DCIM_2023-2026_分支与PPA.md',
 'SRAM_DCIM_新增文献核对与研究结论.md',
]
NAMES={
 'E1992_CRAM':'C-RAM：列旁SRAM数字PE','E2017_ComputeCaches':'Compute Caches：位逻辑与缓存复用',
 'E2019_ComputeSRAM':'Compute SRAM：可编程INT/FP','E00_COLONNADE':'Colonnade：列内位串行',
 'E01_CIM_SPIN':'CIM-Spin：非MAC数字状态更新','E02_22NM_ADDER_TREE':'6T+NOR与并行加树',
 'E03_5NM_12T':'12T独立端口与静态读','E04_DYNAMIC_LOGIC':'动态逻辑共享DCC',
 'E05_RECIM_BOOTH':'ReCIM：Booth位乘','E06_12NM_LUT':'LUT与多输入并行',
 'E07_12NM_TIMESTEAL':'时序借用与短路径控制','E08_4NM_OAI':'双8T+OAI局部共优化',
 'E09_4NM_TIMING':'混合Vt、流水与符号CLA','E10_D6CIM_STATIC_HCA':'D6CIM：双WL/混合压缩',
 'E11_D6CIM_BFA':'D6CIM：位序与双向累加',
 'recent-10477933':'DB6T：双位读出/分级近似','recent-10454556':'3nm INT12并行MAC',
 'recent-10684274':'S2D：脉动输入/二维写入','recent-10873364':'PD-CIM：POSIT等价重编码',
 'recent-11007640':'ETCIM：表示/结果/存储保护','recent-11543489':'STAR：对称对齐与门控',
 'recent-10983358':'Pro-Cache：乘积复用','recent-11016687':'OA-CIM：混合异常值槽',
 'recent-11113258':'POSIT：尾数近似与跳周期','recent-11316899':'3nm INT8/FP16 compiler',
 'recent-11456066':'OS-CIM：输出驻留与PSUM',
 'recent-11409034':'MXFP：可调保留窗口','recent-11409207':'18A可综合数字宏',
 'recent-11409250':'SNN-CNN：硬件/时间步复用','recent-11577204':'2nm：多个MAC共享权重',
 'recent-11577409':'联合对齐与残数保护','recent-11577503':'FP8：层级指数对齐',
 'recent-11641834':'TCL：符号嵌入与分级使能',
 'frontier-2606.08430':'公开编译集成/浮点可配近似',
}
METRICS={'area':'面积','energy':'能量','power':'功率','latency':'延迟','throughput':'吞吐',
 'frequency':'fmax','leakage_power':'漏电功率','logic_area':'逻辑面积','integration_area':'集成面积',
 'integration_power':'集成功率','critical_path_delay':'关键路径','clock_period':'周期',
 'energy_efficiency':'能效','transistor_count':'晶体管数'}


def safe(s):return str(s).replace('|',r'\|').replace('\n',' ')
def number(v):return f'{v:.5g}' if isinstance(v,(int,float)) else str(v)
def ident(n):return n.get('milestone_id',n.get('id'))


def build():
    data=json.loads((RESEARCH/'evolution_evidence.json').read_text(encoding='utf-8'))
    counts=data['counting'];core=data['milestones'];boundary=data['boundary_and_unverified'];all_nodes=core+boundary
    pdf_links={}
    for n in all_nodes:
        i=n['_integration'];p=i.get('primary_pdf');url=i.get('source_url')
        if p and url:pdf_links[(ROOT/p).resolve()]=url
    components=[]
    text=['# 基于SRAM的数字存算一体：技术路线演进与PPA研究\n','# 阅读说明\n',
          '研究更新：2026-12-10。可核早期原型从1992年起，后续按技术首次公开版本排列，不以期刊扩展年份冒充发明年份。\n',
          f"本专题组织{counts['verified_core_nodes']}个主链机制节点、{counts['boundary_or_unverified_nodes']}个边界/待核节点；对{counts['independently_recalculated_numeric_pairs']}组前后数值独立复算。机制节点、论文版本、仿真和样片不一一对应，不据这些数量统计流片芯片。\n",
          f"统一台账含{counts['csv_records']}条比较、绝对值或NR记录；相对变化保留原分母和条件。正文讲机制与代价，末尾索引便于按时间检索，完整数据见[CSV](../../research/evolution/ppa_comparisons.csv)和[结构化证据](../../research/evolution/evolution_evidence.json)。\n",
          '主链表示本文范围与证据足以支持技术分析，仍包括非MAC数字侧支和后布局实现；不表示所有节点都是同一种算子或同等级硅测。灰色边界中有已读但属于模拟归约的文献，也有尚未取得全文的历史线索。\n']
    for index,name in enumerate(MODULES,1):
        p=BASE/name;s=p.read_text(encoding='utf-8');lines=s.splitlines()
        assert lines[0].startswith('# '),name
        def resolve_link(match):
            u=match[1]
            if u.startswith(('http://','https://','#')):return match[0]
            target=(p.parent/u).resolve()
            if target in pdf_links:return ']('+pdf_links[target]+')'
            if target.is_relative_to(RESEARCH/'sources'):
                return '](../../research/evolution/evolution_source_manifest.json)'
            return match[0]
        s=re.sub(r'\]\(([^)]+)\)',resolve_link,s)
        lines=s.splitlines();lines[0]=f'# 第{index}章　'+lines[0][2:]
        text.append('\n'.join(lines)+'\n')
        components.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_text(encoding='utf-8').encode('utf-8')).hexdigest(),sha256_scope='utf8_lf'))

    text+=['# 附录A　按时间检索的机制与PPA索引\n',
           '下表每节点最多摘录两项有原始前后值的对照；这些是索引，不是累计提升或能效排名。单位、基线、证据与其余面积/功率/能量/延迟/吞吐项在对应正文及CSV中完整保存。正号表示数值上升，负号表示数值下降；是否有利取决于指标。\n',
           '| 路线年 | 主要机制 | 部分已复算变化 | 分母与来源 |\n|---|---|---|---|\n']
    for n in core:
        i=n['_integration'];nid=ident(n);pairs=[];scopes=[]
        for record in i.get('comparison_records',[]):
            c=record['computed'];o=record['original']
            if c.get('status')!='independently_recalculated':continue
            metric=METRICS.get(o.get('metric'),o.get('metric','指标'))
            pairs.append(f"{metric}：{number(c['numeric_before'])}→{number(c['numeric_after'])} {o.get('unit') or ''}（{c['pct']:+.2f}%）")
            scopes.append(o.get('scope') or o.get('conditions') or '原文范围')
            if len(pairs)==2:break
        if not pairs:pairs=['未给可分离的数值前后对照；原文绝对值/作者比值见正文']
        url=i.get('source_url');ref=n.get('ieee_id') or n.get('id') or nid
        link=f'[{ref}]({url})' if url else str(ref)
        label=NAMES.get(nid,n.get('name',n.get('title',nid)))
        scope='；'.join(dict.fromkeys(scopes))
        if len(scope)>110:scope=scope[:108]+'…（完整条件见CSV）'
        text.append('|'+ '|'.join([str(n['year']),safe(label),safe('；'.join(pairs)),safe(scope)+'；'+link])+'|\n')

    text+=['\n## 边界、摘要线索与待核节点\n',
           '这些节点保留在历史地图和出处中，但不混入纯数字宏的已验证增益链。完整技术域判断见早期章节或新增文献核对。\n',
           '| 年份 | 文献 | 保留/排除原因 |\n|---|---|---|\n']
    for n in boundary:
        i=n['_integration'];url=i.get('source_url');title=n.get('title',ident(n))
        reason=n.get('why_in_scope_or_boundary') or '；'.join(i.get('exclusion_reasons',[]))
        if not reason:reason='不进入已验证定量主链；详见原节点限制'
        text.append('|'+ '|'.join([str(n['year']),f'[{safe(title)}]({url})' if url else safe(title),safe(reason)])+'|\n')

    text+=['\n# 附录B　原始来源与版本索引\n',
           '下列是本文机制节点直接使用的来源。完整PDF身份与本地路径见[来源清单](../../research/evolution/evolution_source_manifest.json)；只有语法校验的网页不冒充逐页全文核读。原论文、会话摘录、作者稿和仅摘要的线索保持各自层级。\n']
    seen=set()
    for n in sorted(all_nodes,key=lambda x:(x['year'],str(ident(x)))):
        i=n['_integration'];url=i.get('source_url') or n.get('source_url') or n.get('url')
        key=i.get('primary_pdf') or url or ident(n)
        if key in seen:continue
        seen.add(key)
        title=n.get('title',n.get('name',ident(n)))
        pub=n.get('publication',{});evidence=n.get('evidence_kind') or n.get('evidence_level') or pub.get('type') or '见逐节点证据'
        year_note=f"路线年{n['year']}"
        py=pub.get('year',pub.get('public_year'))
        if py is not None:year_note+=f"；核读版本公开年{py}"
        if pub.get('formal_issue_year'):year_note+=f"；正式卷期年{pub['formal_issue_year']}"
        text.append(f"- [{safe(title)}]({url})；{year_note}；{safe(evidence)}。\n")
    combined=re.sub(r'(?<=\|)\n\n(?=\|)','\n','\n'.join(text))
    SOURCE.write_text(combined,encoding='utf-8',newline='\n')
    build=dict(as_of='2026-12-10',report=SOURCE.relative_to(ROOT).as_posix(),source_components=components,
               counts=counts,evidence_sha256=hashlib.sha256((RESEARCH/'evolution_evidence.json').read_bytes()).hexdigest(),
               source_index_entries=len(seen),new_downloads_are_supplementary=True)
    (RESEARCH/'evolution_report_build.json').write_text(json.dumps(build,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'report':build['report'],'core_nodes':counts['verified_core_nodes'],'boundaries':counts['boundary_or_unverified_nodes'],
                      'numeric_pairs':counts['independently_recalculated_numeric_pairs'],'source_index_entries':len(seen)},ensure_ascii=False))


if __name__=='__main__':build()
