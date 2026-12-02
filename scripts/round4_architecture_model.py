"""Auditable arithmetic for the fourth-round architecture chapter.

This is a calculation artifact, not original-chip RTL simulation or a test suite.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
calculations = []

def add(ident, kind, inputs, equations, outputs, assumptions, locators=None):
    calculations.append(dict(id=ident, evidence_class=kind, inputs=inputs,
        equations=equations, outputs=outputs, assumptions=assumptions,
        source_locators=locators or []))

catalogue = json.loads((ROOT/'reports/文献总台账.json').read_text(encoding='utf-8'))
evidence_path = ROOT/'research/round4_architecture_calculation_review.json'
previous_evidence = json.loads(evidence_path.read_text(encoding='utf-8')) if evidence_path.exists() else {}
queue_ids=['11016687','11655557','10982870','10529063','10454387','10529079','10318181','10829928','11577409','11577204']
queue_gaps=[
    '异常值格式、标记/分组/配对、BF16与FP16描述差异、完整数值契约',
    '多任务扩散的内存分区、图像/3D/视频共享及系统带宽；会刊同族不双计',
    'FlashAttention在线softmax与tiling、稀疏对齐、prefill/decode适用边界',
    '异构张量引擎、GCN工作集容量与off-chip-less真实边界',
    '8T1R1W向量寄存器、RISC-V ISA/compiler与CPU开销',
    '在线压缩/解压的带宽、buffer和BF16系统能量分母',
    '4nm宏到MLPerf工作负载的形状/数据流/宏维度；系统为仿真而非新增硅测',
    'one-shot浮点语义、片上微调参数、优化器与状态；会刊关系待正文确认',
    'joint alignment、故障模型及覆盖；论文ASIL-D设计表述不替代产品认证',
    '每权重多MAC、更新端口/带宽、多个格式、不同电压峰值与活动条件'
]
queue=[]
for rank,(ident,gap) in enumerate(zip(queue_ids,queue_gaps),1):
    p=next(p for p in catalogue['papers'] if p['ieee_id']==ident)
    queue.append(dict(rank=rank,ieee_id=ident,title=p['title'],source_url=p['publisher_url'],
        existing_evidence=p['reading_level'],related_publication_ids=p.get('related_publication_ids',[]),
        relations=p.get('relations',[]),technical_gap=gap,pdf_present_at_audit=bool(p.get('files')),
        fulltext_reviewed_at_audit=bool(p.get('current_fulltext_reviewed'))))

# 1. ETCIM: bit-serial scheduling reproduces the order of the printed peak.
C,rK,rN,p,f=4,16,32,8,330e6
rop=C*rK*rN*2*f/p
rop16=C*rK*(rN//2)*2*f/16
add('etcim_dense_capacity','derivation_from_original_architecture',
    dict(cores=C,rows_parallel_per_core=rK,outputs_INT8=rN,input_bit_cycles_INT8=p,
         outputs_INT16=16,input_bit_cycles_INT16=16,frequency_Hz=f,reported_INT8_TOPS=.17,reported_INT16_TOPS=.04),
    ['R_OP=2*C*rK*rN*f/L','INT16 doubles input cycles and combines two 8bit weight blocks per output'],
    dict(ideal_INT8_TOPS=rop/1e12,ideal_INT16_TOPS=rop16/1e12,
         INT8_ops_per_clock=rop/f,INT16_ops_per_clock=rop16/f),
    ['稳态、所有核/行/列有效、无装载/排空/回压/修复停顿；结果是容量推导，不是新增测量。',
     '0.16896/0.04224与论文显示0.17/0.04使用不同显示精度，不能按显示值差异宣判原文错误。'],
    ['ETCIM PDF p4-5 SectionIII/Fig5; p9 Fig16 and SectionVII-A'])

macros=3*16
rop_t=macros*16*32*2*240e6/8
rop_t16=macros*16*16*2*240e6/16
add('trancim_dense_capacity','derivation_from_original_architecture',
    dict(engines=3,macros_per_engine=16,rows_per_macro=16,outputs_INT8=32,input_cycles_INT8=8,
         outputs_INT16=16,input_cycles_INT16=16,frequency_Hz=240e6),
    ['R_OP=2*N_macro*rK*rN*f/L'],
    dict(ideal_INT8_TOPS=rop_t/1e12,ideal_INT16_TOPS=rop_t16/1e12,reported_INT8_TOPS=1.48,reported_INT16_TOPS=.37),
    ['全48宏有效的总算术容量；attention流水时静态/动态引擎分工与依赖另计。',
     '推导1.47456/0.36864与论文显示1.48/0.37近似一致，不把小差异拟合为未知额外通路。'],
    ['TranCIM PDF p3-6 Figs5/11; p7 Fig15'])

# 2. A same-function GEMM teaching workload, explicitly not a chip benchmark.
M,K,N=32,128,32
mac=M*K*N
ops=2*mac
W=K*N
A=M*K
Y=M*N*4
ddr_reuse=W+A+Y
ddr_reload=M*W+A+Y
parts=math.ceil(K/rK)
psum_rw=(parts+parts-1)*Y
ddr_spill=W+A+psum_rw
cycles=(M//C)*math.ceil(K/rK)*8
time_compute=cycles/f
B=12.8e9
add('gemm_traffic_and_roof','self_defined_teaching_case',
    dict(M=M,K=K,N=N,activation_bits=8,weight_bits=8,output_bits=32,cores=C,rows_parallel=rK,
         output_columns_per_core=rN,serial_input_cycles=8,frequency_Hz=f,
         external_bandwidth_Bps=B,MAC_ops=2),
    ['MAC=M*K*N; OP=2*MAC','D_reuse=K*N+M*K+4*M*N',
     'D_reload=M*K*N+M*K+4*M*N','D_spill=K*N+M*K+(2*ceil(K/rK)-1)*4*M*N',
     'C_compute=(M/C)*ceil(K/rK)*8','T_compute=C_compute/f',
     'I=OP/D; B_crit=R_OP/I; R_roof=min(R_OP,B*I)'],
    dict(MAC=mac,OP=ops,weight_bytes=W,activation_bytes=A,output_bytes=Y,
         external_bytes_reuse=ddr_reuse,external_bytes_reload=ddr_reload,external_bytes_spill=ddr_spill,
         intensity_reuse_OP_per_byte=ops/ddr_reuse,intensity_reload_OP_per_byte=ops/ddr_reload,
         intensity_spill_OP_per_byte=ops/ddr_spill,compute_cycles=cycles,compute_time_us=time_compute*1e6,
         external_time_reuse_us=ddr_reuse/B*1e6,external_time_reload_us=ddr_reload/B*1e6,
         external_time_spill_us=ddr_spill/B*1e6,critical_bandwidth_reuse_GBps=rop/(ops/ddr_reuse)/1e9,
         critical_bandwidth_reload_GBps=rop/(ops/ddr_reload)/1e9,
         reuse_roof_TOPS=min(rop,B*ops/ddr_reuse)/1e12,
         reload_roof_TOPS=min(rop,B*ops/ddr_reload)/1e12,
         spill_roof_TOPS=min(rop,B*ops/ddr_spill)/1e12),
    ['教学矩阵与4核几何，不是ETCIM实际测试任务。M均分四核，每核本地复制同一4KiB权重，DRAM只取一次并广播，CIM接收总量16KiB。',
     '字节为实际8/32bit存储，未计burst padding/元数据；W重载例每输出向量重写整W；spill例每16项归约后把PSUM写片外，下块读回，初始PSUM=0。',
     'roof是理想重叠下的资源下界/吞吐上界，不含首次装载的依赖前缀、NoC、PSUM端口、输出排空与控制；不能称实测延迟。'])

# 3. Tail shape and a serialized loading counterexample.
M2,K2,N2=31,130,33
tasks=M2*math.ceil(N2/rN)
waves=math.ceil(tasks/C)
tail_cycles=waves*math.ceil(K2/rK)*8
tail_ops=2*M2*K2*N2
add('shape_tail_loss','self_defined_teaching_case',
    dict(M=M2,K=K2,N=N2,cores=C,rK=rK,rN=rN,L=8,frequency_Hz=f),
    ['tasks=M*ceil(N/rN); waves=ceil(tasks/C)',
     'C_compute=waves*ceil(K/rK)*L','U_shape=2*M*K*N/(C_compute*2*C*rK*rN/L)'],
    dict(output_tile_tasks=tasks,core_waves=waves,cycles=tail_cycles,time_us=tail_cycles/f*1e6,
         shape_utilization=tail_ops/(tail_cycles*2*C*rK*rN/8),effective_TOPS=tail_ops/(tail_cycles/f)/1e12),
    ['所有输出tile均占完整核，尾列不和其他输出拼接；K尾块补零；该假设有意展示不能自由打包时的损失。',
     '若实际支持跨tile打包、列分区或不对称K块，须按真实调度重算，不将本例当硬件必然。'])

sink_bytes=C*W
sink_B=4e9
tload=sink_bytes/sink_B
one_token_core_cycles=math.ceil(K/rK)*8
one_token_core_s=one_token_core_cycles/f
reuse_min=math.ceil(tload/one_token_core_s)
add('double_buffer_reuse_threshold','self_defined_teaching_case',
    dict(CIM_sink_write_bytes=sink_bytes,aggregate_CIM_sink_bandwidth_Bps=sink_B,
         per_core_cycles_per_token=one_token_core_cycles,frequency_Hz=f,
         tokens_per_core=M//C),
    ['T_load=D_sink/B_sink','R_min=ceil(T_load/(C_token/f))',
     'T_cold>=T_load+T_compute for the single dependent tile'],
    dict(load_time_us=tload*1e6,current_compute_time_us=time_compute*1e6,
         minimum_tokens_per_core_to_cover_load=reuse_min,minimum_global_tokens=C*reuse_min,
         cold_dependent_tile_lower_bound_us=(tload+time_compute)*1e6),
    ['4GB/s是假设的总CIM接收写带宽，不是论文接口测量；广播链路字节与4个接收端写入字节不是同一量。',
     '双buffer且写入/计算端口互不争用才可用max隐藏；单个冷启动tile先加载后计算，不能用max替代前缀依赖。'])

# 4. Energy ledger: every coefficient is self-defined, in pJ / unit.
mac_pJ=.1
dram_pJ_per_B=20
buffer_B=65536
buffer_pJ_per_B=.5
link_B=20480
link_pJ_per_B=.2
ctrl_nJ=5
leak_W=.001
T=(tload+time_compute)
parts_nJ=dict(MAC=mac*mac_pJ/1000,DRAM=ddr_reuse*dram_pJ_per_B/1000,
              buffer=buffer_B*buffer_pJ_per_B/1000,link=link_B*link_pJ_per_B/1000,
              control=ctrl_nJ,leakage=leak_W*T*1e9)
E=sum(parts_nJ.values())
add('teaching_energy_ledger','self_defined_teaching_case',
    dict(MAC=mac,e_MAC_pJ=mac_pJ,DRAM_bytes=ddr_reuse,e_DRAM_pJ_per_byte=dram_pJ_per_B,
         buffer_bytes=buffer_B,e_buffer_pJ_per_byte=buffer_pJ_per_B,
         link_bytes=link_B,e_link_pJ_per_byte=link_pJ_per_B,
         control_nJ=ctrl_nJ,leakage_W=leak_W,time_s=T),
    ['E_total=MAC*e_MAC+D_DRAM*e_DRAM+D_buffer*e_buffer+D_link*e_link+E_control+P_leak*T',
     'MAC_energy_halved_saving=0.5*E_MAC/E_total'],
    dict(parts_nJ=parts_nJ,total_nJ=E,MAC_energy_fraction=parts_nJ['MAC']/E,
         total_saving_if_MAC_energy_halved=.5*parts_nJ['MAC']/E,
         DRAM_reload_energy_nJ=ddr_reload*dram_pJ_per_B/1000),
    ['全部单价均为教学自设，不是厂商DRAM规格，也不是从四篇芯片功耗拟合的结果。',
     'buffer/link字节为自设轨迹；不可把DRAM一次取数等同所有片上接收与读写。',
     '这里只计动态交易+自设静态功率；所有量的边界和时间相同才可相加。'])

# 5. Formal conversions retain the publication's denominator.
eff=[('ETCIM_INT8_system',19.5),('ETCIM_INT16_system',4.87),
     ('TranCIM_INT8_chip',20.5),('TranCIM_INT16_chip',5.1),
     ('MulTCIM_INT8_hybrid_sparsity',101.1),('MulTCIM_INT16_hybrid_sparsity',60.3),
     ('LLM_CIM_INT4_system',145.0),('LLM_CIM_INT8_system',36.3),('LLM_CIM_LLaMA2_MM_hybrid',126.7)]
add('published_efficiency_formal_conversion','arithmetic_on_original_reported_values',
    dict(efficiencies_TOPS_per_W=dict(eff),MAC_ops=2),
    ['e_OP_pJ=1/EE_TOPS_per_W','e_MAC_equivalent_pJ=2/EE_TOPS_per_W'],
    {name:dict(TOPS_per_W=x,equivalent_pJ_per_MAC=2/x) for name,x in eff},
    ['仅将原作者OP分母做单位转换；不等于实际每个物理bit乘法能量，不消除稀疏/精度/宏/系统差异。',
     '不能在不同芯片或不同工作点用本表直接排优劣；LLM-CIM MM与一个NL OP定义也不同。'],
    ['ETCIM p9 Fig16','TranCIM p7-8 Fig15/TableI','MulTCIM p8 Fig16','LLM-CIM p3 Fig10/TableI'])

base,protected=21.3,19.5
overhead=base/protected-1
add('etcim_reliability_cost','arithmetic_on_original_reported_values',
    dict(base_system_TOPS_W=base,protected_system_TOPS_W=protected,
         base_macro_TOPS_W=31.1,protected_macro_TOPS_W=27.3,weight_data_bits_per_row=256,
         checksum_bits=13,residue_groups=6,residue_bits_per_group=2,total_data_KiB=16),
    ['efficiency_loss=1-protected/base','energy_per_OP_increase=base/protected-1',
     'metadata_extra=(13+6*2)/256','protected_storage=16KiB*(281/256)'],
    dict(system_efficiency_loss_fraction=1-protected/base,system_energy_increase_fraction=overhead,
         macro_energy_increase_fraction=31.1/27.3-1,metadata_extra_fraction=25/256,
         metadata_fraction_of_total=25/281,protected_storage_KiB=16*281/256),
    ['无容错对照排除三项特征，不是同样片ECC开关实测；25/256为存储开销，不是logic面积。'],
    ['ETCIM p4-7 Figs5/9/10; p9 Fig16/SectionVII-A'])

lo,hi=.65,.8
ratio=(lo/hi)**2*(1+overhead)
add('voltage_reliability_teaching_break_even','self_defined_teaching_case',
    dict(low_voltage=lo,high_voltage=hi,assumed_energy_overhead_fraction=overhead),
    ['E_low_protected/E_high_unprotected≈(V_low/V_high)^2*(1+h)',
     'break_even_V_ratio<1/sqrt(1+h)'],
    dict(dynamic_energy_ratio=ratio,dynamic_energy_saving_fraction=1-ratio,
         break_even_voltage_ratio=1/math.sqrt(1+overhead)),
    ['只演示CV²近似，借用显示值h作假设；没有频率、漏电、纠错事件、任务质量、活动变化，不能声称ETCIM实测跨电压收益。'])

lam=100
write_s=10e-6
error_event_J=1e-6
normal_power=.01
add('repair_window_and_fallback','self_defined_teaching_case',
    dict(new_error_rate_per_protection_domain_per_s=lam,repair_window_s=[100e-6,1e-3],
         stall_fallback_duration_s=write_s,extra_energy_per_event_J=error_event_J,normal_power_W=normal_power),
    ['P(new_error_before_repair)=1-exp(-lambda*T_clear)',
     'rare_event_stall_fraction≈lambda*T_stall','extra_power=lambda*E_event'],
    dict(new_error_probability=[1-math.exp(-lam*t) for t in [100e-6,1e-3]],
         rare_event_stall_fraction=lam*write_s,extra_power_W=lam*error_event_J,
         extra_power_fraction=lam*error_event_J/normal_power),
    ['Poisson独立事件与固定窗口仅为教学假设；lambda是同保护域事件率，不是论文每read SER，也不能直接乘全芯片读bit数后声称故障率。',
     '后续错误可能冲击单错假设，但该概率不直接等于输出错误概率或认证指标；PCEC可观测性使T_clear随输入变化。'])

# 6. EBB and OARU scheduling; exact arithmetic vs semantic pruning.
I=[13,1,9,93]
weights=[2,3,5,7]
partial=[70,9,56,17]
states=[]
s=0
for x in partial:
    s=2*s+x
    states.append(s)
assert s==sum(a*b for a,b in zip(I,weights))==725
add('ebb_route_weight_invariance','derivation_on_original_route_with_teaching_values',
    dict(effective_widths=[4,1,4,7],teaching_inputs=I,teaching_weights=weights,
         MSB_first_partial_MACs=partial,global_bit_positions=[3,2,1,0]),
    ['I3[p]*2^p*W3=I3[p]*2^q*(W3<<(p-q))','S_next=2*S+P',
     'ideal_balanced_cycles>=ceil(sum(widths)/lanes)'],
    dict(dot_product=s,Horner_states=states,unweighted_partial_sum=sum(partial),
         baseline_bit_positions=max([4,1,4,7]),ideal_balanced_cycles=4,
         ideal_cycle_speedup=7/4),
    ['原文Fig13路线、输入和权重自选；仅非负数，不能推出所有符号/溢出/邻居冲突正确。',
     '四拍省的是bit时间槽，整数MAC语义不变；不是725次MAC，也不是减少输出token。'],
    ['MulTCIM PDF p7 Figs13-14'])

g,rho=4,.125
base_cycles=2-(1-rho)**g
group_cycles=1+rho
add('oaru_expected_synchronization','self_defined_teaching_case',
    dict(lockstep_subarrays=g,outlier_probability_per_subarray_per_slot=rho,normal_cycles=1,outlier_cycles=2),
    ['E[L_unaligned]=1+P(any outlier)=2-(1-rho)^g','ideal E[L_grouped]=1+rho'],
    dict(mean_unaligned_cycles=base_cycles,ideal_mean_grouped_cycles=group_cycles,
         ideal_speedup=base_cycles/group_cycles),
    ['独立同分布、每子阵列相同outlier比例、足够长批次和FIFO，忽略重排/填充成本。',
     '不是LLM-CIM 1.68×/1.72×的复现；异步或outlier数不均时需按真实FIFO轨迹计算。'],
    ['LLM-CIM p2-3 Figs6-7 for mechanism only'])

WM,WN,cores=12,3,8
alloc=[]
for mm in range(1,cores):
    nl=cores-mm
    period=max(WM/mm,WN/nl)
    alloc.append(dict(mm_cores=mm,nl_cores=nl,period_ms=period,utilization=(WM+WN)/(cores*period)))
best=min(alloc,key=lambda x:x['period_ms'])
add('mm_nl_discrete_resource_balance','self_defined_teaching_case',
    dict(MM_work_core_ms=WM,NL_work_core_ms=WN,total_reconfigurable_cores=cores),
    ['T_period=max(W_MM/r,W_NL/(C-r))','U=(W_MM+W_NL)/(C*T_period)'],
    dict(allocations=alloc,optimal_discrete=best,continuous_lower_bound_ms=(WM+WN)/cores),
    ['core-ms已按两种模式各自服务率归一化；可分工作，忽略切换、系数更新、流水依赖/通信；非原芯片设计点。'],
    ['LLM-CIM p3 Figs8-9 for configurable MM/NL motivation'])

f_att,f_fc,f_other=.6,.3,.1
edge=(1-.7)*(1-.3)*(1-.5)
remain=f_att*edge+f_fc*.7+f_other
remain_ebb=f_att*edge*(4/7)+f_fc*.7+f_other
add('sparsity_denominators','self_defined_teaching_case',
    dict(attention_weight=.6,FC_weight=.3,other_weight=.1,attention_edge_pruned=.7,
         query_tokens_pruned=.3,key_tokens_pruned=.5,FC_tokens_retained=.7,EBB_time_ratio=4/7),
    ['remaining_cross_attention_edges=(1-s_edge)*(1-s_Q)*(1-s_K)',
     'remaining_total=f_att*edge_retained+f_FC*token_retained+f_other'],
    dict(attention_edge_retained_fraction=edge,ideal_attention_reduction=1/edge,
         total_remaining_without_EBB=remain,ideal_total_speedup_without_EBB=1/remain,
         total_remaining_with_EBB_on_attention=remain_ebb,ideal_total_speedup_with_EBB=1/remain_ebb),
    ['独立均匀edge/token掩码、工作量正比时间；实际global/local/跨模态掩码有相关性，不能把乘积作为真实模型量。',
     '忽略排序、top-n、mask、装载、缓存及带宽；是工作量下界而非芯片速度预测。'])

full=[12.55,5.98,3.10,2.24]
att=[10.35,3.66,1.75,1.28]
add('multcim_cumulative_and_marginal','arithmetic_on_original_reported_values',
    dict(full_model_uJ_per_input_token=full,attention_uJ_per_input_token=att),
    ['marginal_i=E_i/E_(i+1)','cumulative_i=E_0/E_i'],
    dict(full_marginal=[a/b for a,b in zip(full,full[1:])],full_total=full[0]/full[-1],
         attention_cumulative=[att[0]/x for x in att[1:]],
         attention_marginal=[a/b for a,b in zip(att,att[1:])]),
    ['显示值有舍入，不将5.60268改称精确5.61；分母是ViLBERT原始5120输入token，排除offchip。'],
    ['MulTCIM p9 Fig19; p8-9 TablesI-II'])

f=.6641
add('trancim_amdahl_boundary','arithmetic_on_original_reported_values',
    dict(baseline_attention_energy_fraction=f,attention_reductions=[2.36,7.99]),
    ['total_gain=1/(f/s+1-f)'],
    dict(total_gains=[1/(f/s+1-f) for s in [2.36,7.99]],incremental_pipeline_attention_gain=7.99/2.36),
    ['源内2.36→1.63的打印值与1.61996复算略不一致，保留原文属性；最终2.39一致；含DDR3的边界与15.59µJ/token芯片值不同。'],
    ['TranCIM p9 Fig19/TableII'])

add('input_token_vs_generated_token','arithmetic_on_original_reported_values',
    dict(trancim_chip_uJ_per_input_token=15.59,trancim_N=4096,
         multcim_model_uJ=[11461.73,39516.35],multcim_input_tokens=5120,
         llm_cim_model_mJ=512.8,llm_cim_input_positions=4096),
    ['E_sequence=e_input*N_input','e_input=E_sequence/N_input'],
    dict(trancim_BERT_base_chip_sequence_mJ=15.59*4096/1000,
         multcim_uJ_per_input_token=[x/5120 for x in [11461.73,39516.35]],
         llm_cim_uJ_per_input_position=512.8*1000/4096),
    ['三者模型、精度和定义不同，不比较高低；均不能改称新生成token能耗，且此处均不含外存。'],
    ['TranCIM p8 TableI','MulTCIM p9 TableII','LLM-CIM p3 Fig10'])

add('facim_bitmap_storage','derivation_on_original_encoding',
    dict(weight_bits=8,bitmap_bits_per_original_weight=1,sparsity=[.5,.875]),
    ['compressed_bits_per_original_element=1+8*(1-s)',
     'saved_fraction=1-(1+8*(1-s))/8=s-1/8'],
    dict(saved_fraction=[s-.125 for s in [.5,.875]],break_even_sparsity=.125,
         compressed_fraction=[(1+8*(1-s))/8 for s in [.5,.875]]),
    ['原文Fig5编码+独立代数；未计burst/对齐/列头/bitmap控制，非全系统流量减少量。'],
    ['FACIM PDF p1 sparsity paragraph; p2 Fig5'])

seq,original_tile,new_tile=1281,128,117
old_tiles=math.ceil(seq/original_tile)
new_tiles=math.ceil(seq/new_tile)
add('facim_dtsa_tail_teaching_check','derivation_using_original_example',
    dict(sequence_items=seq,original_tile_size=original_tile,new_tile_size=new_tile),
    ['n_tiles=ceil(S/b)','last=S-(n_tiles-1)*b','mean_fill=S/(n_tiles*b)'],
    dict(old_tiles=old_tiles,new_tiles=new_tiles,old_last_items=seq-(old_tiles-1)*original_tile,
         new_last_items=seq-(new_tiles-1)*new_tile,
         old_last_fill=(seq-(old_tiles-1)*original_tile)/original_tile,
         new_last_fill=(seq-(new_tiles-1)*new_tile)/new_tile,
         old_mean_fill=seq/(old_tiles*original_tile),new_mean_fill=seq/(new_tiles*new_tile)),
    ['采用Fig4打印的1281/tile128→117，最后一块按顺序分段定义；非重建真实硬件调度。',
     '原图0.78%与99.22%标注不可混当同一全局平均分母；本例新平均99.53%与打印99.22%不同，保留未知。'],
    ['FACIM PDF p2 Fig4'])

scores=[0.0,0.0]
values=[2.0,4.0]
tile_m=[0.0,0.0]
tile_l=[1.0,1.0]
tile_u=[2.0,4.0]
merged_m=max(tile_m)
alpha=math.exp(tile_m[0]-merged_m)
beta=math.exp(tile_m[1]-merged_m)
merged_l=alpha*tile_l[0]+beta*tile_l[1]
merged_u=alpha*tile_u[0]+beta*tile_u[1]
add('facim_online_softmax_invariant','self_defined_teaching_case',
    dict(scores=scores,values=values,tile_m=tile_m,tile_l=tile_l,tile_u=tile_u),
    ['m=max(m_old,m_tile); alpha=exp(m_old-m); beta=exp(m_tile-m)',
     'l=alpha*l_old+beta*l_tile; u=alpha*u_old+beta*u_tile; O=u/l'],
    dict(merged_m=merged_m,merged_l=merged_l,merged_u=merged_u,correct_output=merged_u/merged_l,
         incorrect_unrescaled_old_output=2+(1/2)*4),
    ['独立实数域教学例；Fig3顶层O2简写没有完整列出旧结果归一化；下方PPU有指数缩放路径，但未给定点位宽/舍入完整规格。'],
    ['FACIM PDF p2 Fig3'])

add('facim_approximate_low_slice','derivation_on_original_operator',
    dict(two_bit_F=3,two_bit_W=3,exact_low_product=9,approximate_low_product=7),
    ['error_slice=7-9=-2','error_in_full_product=-2*2^(input_slice_offset+weight_slice_offset)'],
    dict(error_low_slice=-2,relative_error_low_slice=-2/9,
         error_for_slice_offsets_2_and_4=-2*2**(2+4)),
    ['Fig2仅明确3×3局部由1001变111；近似加法树补偿非逐输入精确性证明，符号/切片/进位应按完整路径验证。'],
    ['FACIM PDF p1 architecture paragraph; p2 Fig2 truth table'])

current_snapshot=dict(records=catalogue['record_count'],local_pdf_papers=catalogue['downloaded_papers'],
    pending_pdf=catalogue['record_count']-catalogue['downloaded_papers'],
    HTML_read_but_no_PDF=sum(bool(p.get('html_fulltext_read')) and not p.get('files') for p in catalogue['papers']),
    not_fulltext_reviewed=catalogue['record_count']-catalogue['current_fulltext_reviewed'])
doc=dict(as_of='2026-12-03',title='第四轮体系结构对比与复现模型复算',
    purpose='独立算术、资源与边界模型；不新增论文/芯片计数，不冒充原RTL或工艺仿真。',
    source_notes=['research/round3_ieee_system_reading_notes.json','research/round3_ieee_transformer_reading_notes.json','research/round4_facim_reading_notes.json'],
    catalogue_snapshot=previous_evidence.get('catalogue_snapshot',current_snapshot),
    current_catalogue_snapshot=current_snapshot,
    download_priority_queue=previous_evidence.get('download_priority_queue',queue),
    priority_queue_note='优先队列和catalogue_snapshot保留首次审计快照；重新运行仅更新算术与current_catalogue_snapshot，当前取得/阅读状态以总台账为准。',
    reproduction_script='scripts/round4_architecture_model.py',
    independent_review={'reviewer':'verify_remote','mode':'read-only peer calculation review',
        'calculations':['gemm_traffic_and_roof','shape_tail_loss','double_buffer_reuse_threshold'],
        'result':'独立复算三个模型输入/字节/周期/利用率/阈值，未见必须修正项；并非整份计算和芯片实现全部认证。'},
    calculation_count=len(calculations),calculations=calculations,
    derived_report='reports/第四轮体系结构对比与复现模型.md')
if previous_evidence.get('calculations') and previous_evidence['calculations'] != calculations:
    raise ValueError('Recomputed arithmetic differs from the reviewed calculation record; inspect before replacing evidence.')
evidence_path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({c['id']:c['outputs'] for c in calculations},ensure_ascii=False,indent=2))
