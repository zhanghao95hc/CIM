// Run via slides.ps1 from a private build directory with data.json.
import fs from "node:fs/promises";
import {execFileSync} from 'node:child_process';
import path from "node:path";
import {fileURLToPath,pathToFileURL} from "node:url";
import {Presentation,PresentationFile} from "@oai/artifact-tool";
const env=process.env, dir=path.dirname(fileURLToPath(import.meta.url)), root=path.resolve(dir,'../..');
const lib=file=>path.join(env.SKILL_DIR,'container_tools',file);
const {resolvePresentationFont,applyPresentationChartFont,makeSpeakerNotesParagraphs,finalizePresentation}=await import(pathToFileURL(lib('artifact_tool_utils.mjs')));
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(lib('native_layout_slots.mjs')));
const {nodes:N,tracks:T,rows:R}=JSON.parse(await fs.readFile(path.join(dir,'data.json'),'utf8'));
const font=resolvePresentationFont({fontFamily:'Microsoft YaHei'}), fontPolicy={basis:"design",families:[font]};
const p=Presentation.create({slideSize:{width:1280,height:720}});
const ink='#102C40',teal='#00796C',grey='#465E71',paper='#FFFFFF';
const charts=[],tables=[],chartSources={},used=new Set();
let mapName;
const box=(left,top,width,height)=>({left,top,width,height});
const style=(pt,color=ink,bold=false,alignment='left')=>({fontSize:pt+'pt',typeface:font,color,bold,alignment,wrap:'square',autoFit:'none',verticalAlignment:'middle',insets:{left:0,right:0,top:0,bottom:0}});
const check=t=>{if(/[。.]$/.test(t))throw Error('Heading: '+t);return t};
const master=p.masters.add('技术讲解'),layout=p.layouts.add('演进与证据');
layout.setParentLayoutId(master.id);
addSlideNumber(master,{position:box(1150,664,75,34),style:style(11,grey,false,'right')});
function slot(name,type,index,position,sty){return defineLayoutSlot(layout,{name,type,index,position,style:sty})}
const slots=[slot('Section','body',3,box(56,22,1168,30),style(13,teal,true)),slot('Title','title',0,box(54,55,1174,64),style(31,ink,true)),slot('Subtitle','subtitle',1,box(56,127,1168,57),style(17,grey)),slot('Source','body',2,box(56,663,1090,36),{...style(10.5,grey),italic:true})];
const refs='《SRAM DCIM 技术路线演进与 PPA 研究》';
function text(s,name,t,pos,pt,col=ink,b=false,align='left'){
 const o=s.shapes.add({name,geometry:'textbox',position:pos,fill:'none',line:{style:'solid',width:0,fill:'none'}});
 o.text=t;o.text.style=style(pt,col,b,align);return o;
}
function notes(s,ids,ref,cues){
 const sources=[refs+'，'+ref,...ids.map(i=>{used.add(i);const n=N[i];return n.name+'，报告第 '+n.page+' 页。'+n.url+(n.pick>=0?'，'+R[n.pick].source_locator:'')})];
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});
}
const sections=['演进概览','早期探索','整数乘加与存储','数据复用与调度','浮点与近似计算','可靠性与集成'];
function page(sec,title,sub,ref,ids,cue){
 const s=p.slides.add({layoutId:layout.id});s.background.fill=paper;
 [sections[sec],check(title),check(sub),'来源　'+refs+'，'+ref].forEach((v,j)=>fillLayoutSlot(s,slots[j],v));
 notes(s,ids,ref,[cue,...ids.map(i=>N[i].how+' '+N[i].cost)]);
 return s;
}
function table(s,values,widths,opts={}){
 const {x=56,y=200,h=365,sz=15,right=[],shade=false,accent=0}=opts;
 const rows=values.length, columns=widths.length;
 if(values.some(z=>z.length!==columns))throw Error('table shape');
 const t=s.tables.add({rows,columns,left:x,top:y,width:widths.reduce((a,b)=>a+b),height:h,columnWidths:widths,values});
 tables.push(p.slides.items.length);
 t.styleOptions={headerRow:false,bandedRows:false,firstColumn:false,lastColumn:false};
 t.borders.assign({style:'solid',fill:'#FFFFFF',width:2});
 for(let i=0;i<rows;i++){
   t.rows[i].height=i===0?54:(h-54)/(rows-1);
   for(let j=0;j<columns;j++){
     const cell=t.getCell(i,j);
     const bg=!i?ink:shade&&values[i][j]&&j>0?['','#D9F3EB','#DCEBFA','#FCECD7','#F0E6FF','#FCE2E8'][i]:(i%2?'#EDF3F7':'#F7F9FB');
     t.cells.block({row:i,column:j,rowCount:1,columnCount:1}).assign({fill:bg,anchor:'center',margins:{left:12,right:12,top:4,bottom:4}});
     cell.text.style=style(i===0?14:sz,i===0?paper:j===accent?teal:ink,i===0||j===accent,right.includes(j)?'right':shade&&j>0?'center':'left');
   }
 }
 return t;
}
function bottom(s,t){text(s,'Reading',t,box(56,581,1168,69),17,teal,true)}
function chart(s,label,categories,series,max,fmt,src){
 const no=p.slides.items.length;
 charts.push(no);chartSources['ppt/charts/chart'+charts.length+'.xml']=refs+'，'+src+'。'+label;
 text(s,'Panel heading',check(label),box(56,188,704,45),17,ink,true);
 const ax={typeface:font,fontSize:18,fill:grey};
 const chart=s.charts.add('bar',{position:box(52,248,690,365),categories,
   series:series.map(([name,values],i)=>({name,values,fill:series.length===1?teal:i===0?'#91ABC5':teal,valuesFormatCode:fmt})),
   barOptions:{direction:'column',grouping:'clustered',gapWidth:65},hasLegend:series.length>1,legend:{position:'bottom',textStyle:ax},
   xAxis:{textStyle:ax,majorGridlines:null},yAxis:{min:0,max,numberFormatCode:max<10?'0.0':'#,##0',textStyle:{...ax,fontSize:16},majorGridlines:{style:'solid',fill:'#DFE6EC',width:1}},
   dataLabels:{showValue:true,showLegendKey:false,showCategoryName:false,showSeriesName:false,showPercent:false,showBubbleSize:false,position:'outEnd',numberFormatCode:fmt,numberFormatSourceLinked:false,textStyle:{typeface:font,fontSize:18,bold:true,fill:ink}}});
 applyPresentationChartFont(chart,{fontFamily:font});
}
function side(s,num,label,t1,t2){
 text(s,'Comparison',num,box(791,191,434,92),41,teal,true);
 text(s,'Panel heading',check(label),box(793,291,434,50),18,ink,true);
 text(s,'Mechanism',t1,box(793,349,429,125),16.5,ink);
 text(s,'Scope',t2,box(793,486,429,141),16,grey);
}
const a=(...ids)=>ids.map(i=>Number(R[i].after)),b=(...ids)=>ids.map(i=>Number(R[i].before));
// Technical monograph cover. All copy is editable.
{
const s=p.slides.add();s.background.fill=ink;
text(s,'Period','1992 至 2026',box(76,78,1100,54),23,'#66E2CA',true);
text(s,'Title','SRAM 数字存算一体',box(72,195,1135,116),55,paper,true);
text(s,'Subtitle','技术路线演进与 PPA 权衡',box(74,320,1130,91),40,'#87EDDC',true);
text(s,'Scope','31 份主文献中的 34 个技术节点',box(78,550,1080,54),21,paper);
text(s,'Date','研究截至 2026 年 12 月 10 日',box(79,614,1080,41),14,'#BDD4E0').text.italic=true;
notes(s,[],'第 3 至 8 页',['一项优化减少的到底是某个单元的开销、整宏的能量，还是完成任务的时间？沿着计算路径，逐一核对这三种分母。']);
}
{
const s=page(0,'从列旁运算到整宏优化，瓶颈怎样变化？','PPA 指功耗、性能和面积。对照时还要固定数据位宽、工作电压和有效工作量','第 4 至 8 页',[],'先辨认资料类型。机制节点可以共用论文，仿真方案也可以形成节点，因此不能按节点数统计芯片。');
table(s,[['年份','主要问题','代表性改变','页码'],['1992 至 2020','数据能否留在存储附近？','列旁处理、位串行、状态驻留','4 至 5'],['2021 至 2023','宽点积怎样减少翻转和等待？','混合加法树、编码、独立读写','6 至 10'],['2023 至 2026','有限的输入能否用满计算列？','位优先、脉动传输、动态调度','11 至 14'],['2023 至 2026','对齐和累加要保留多少位？','共享指数、可变位宽、异常值处理','15 至 17'],['2024 至 2026','保护与集成怎样改变总成本？','结果校验、时序门控、面积分解','18 至 20']],[220,400,412,136],{sz:15,h:405});
}
{
const s=page(0,'五条技术分支沿时间轴并行发展','放映时点击技术名称查看原理和算例，再翻一页看前后对照图。早期探索见下一页','第 14 至 35 页',[],'2021 年前的探索在下一页展开。留白表示本报告未在该处选取节点，不能据此断言当年没有相关工作。');
const name=mapName={5:'混合加法树',6:'12T 读写',7:'动态读出',8:'Booth',9:'查表',10:'锁存借时',11:'DB6T',12:'双 8T',13:'混合阈值',14:'混合压缩器',15:'位优先',16:'双电源',17:'S2D-CIM',18:'精确 POSIT',19:'ETCIM',20:'STAR',21:'乘积缓存',22:'OA-CIM',23:'近似 POSIT',24:'多行装载',25:'OS-CIM',26:'OpenACM',27:'MXFP',28:'写侧编码',29:'双模型复用',30:'双 MAC',31:'余数校验',32:'FP8 双指数',33:'TCL 门控'};
const years=[2021,2022,2023,2024,2025,2026];
table(s,[['分支',...years.map(String)],...T.slice(1).map(([a,,l])=>[a,...years.map(y=>l.filter(i=>i!==null&&N[i].year===y).map(i=>name[i]).join('\n'))])],[175,160,164,164,164,164,177],{h:432,sz:14,shade:true});
}
{
const s=page(1,'早期设计先把数据留在存储附近','1992 年的样片已经把处理单元放到 SRAM 列旁。放映时点击设计名称可查看工作原理和算例','第 9 至 16 页',[0,1,2,3,4],'这里的起点是现有资料能回溯的实物原型。列旁处理、可编程算术和专用状态更新代表不同目标。');
table(s,[['路线年','设计','数据如何留在本地','代表结果与条件'],['1992','C-RAM','64 个处理单元各接 128 位','原型读算写周期 114 ns'],['2017','Compute Caches','复用缓存中的位线逻辑','所选应用模拟平均加速 1.9 倍'],['2019','Colonnade','在列内做位乘和累加','权重精度可选 1 至 16 位'],['2019','Compute SRAM','进位和条件标签就地保存','FP32 加减需 4,978 周期'],['2020','CIM-Spin','系数留在阵列，状态就地更新','四步合为一步，路径功率降 90.9%']],[120,246,374,428],{h:370,sz:15});
bottom(s,'这些数据分属应用、指令和更新路径，不能合成一条乘加能效曲线。');
}
{
const s=page(1,'列内计算的精度越高，可并行的输出越少','Colonnade 在一列内分配 128 个位置。每路输出除了权重位，还要占用 7 个扩展位置','第 15 页',[2],'先把一列当成可分配的位置，再分别代入不同权重位宽。输入按位串行还会消耗时间维度的周期。');
chart(s,'不同权重位宽下的并行输出数（路）',['1 位','4 位','8 位','16 位'],[['输出路数',[1,4,8,16].map(w=>Math.floor(128/(w+7)))]],20,'0','第 15 页，128 除以权重位数与 7 之和，向下取整');
side(s,'16 路降至 5 路','增加位宽会占用更多列位置','1 位权重每路占 8 个位置。128 个位置正好放下 16 路输出。','16 位权重每路占 23 个位置。剩余空间放不下第六路。这是结构推导，未计入流水和访存时间。');
}
{
const s=page(2,'混合全加器让求和树的能效提高 30%','2021 年的 22 nm 设计用 256 路并行归约保留整数精度，前几级加法器数量最多','第 16 页',[5],'对照只改变加法器方案。固定每次操作的计数规则，能效与单位操作能量互为倒数。');
chart(s,'加法树仿真结果（各指标基线为 100）',['能效','每次操作能量'],[['全用 28T',[100,100]],['交错使用 14T 与 28T',[130,76.92]]],155,'0.00','第 16 页，原图 16.4.3，能量取能效的倒数');
side(s,'−23.08%','每次操作的能量降幅','混合设计减轻节点负载。每次操作的能量降至原来的 76.92%。','功率还取决于每秒完成的工作量。仅凭树的仿真能效，不能推算整宏功率。');
}
{
const s=page(2,'每轮处理两位输入，ReCIM 的速率翻倍','2022 年的基 4 Booth 编码保留有符号精度，减少串行轮数，同时引入编码和补偿电路','第 18 页',[8],'三个输入位有一位与相邻组重叠，因此每轮向前推进两位。负数补偿是精确结果成立的前提。');
chart(s,'有符号 INT8 和 INT16 设计对照（基线为 100）',['处理速率','等工作量能量'],[['常规位串行',[100,100]],['基 4 Booth',[200,54.35]]],240,'0.00','第 18 页，原图 15.5.4，同工艺重建基线');
side(s,'−45.65%','完成相同工作所需的能量降幅','电路从 0、±W 和 ±2W 中选择部分积。负权重需要取反并补偿，重编码逻辑的面积增加 6.4%。','对照采用 28 nm、1 V、220 MHz 的重建设计。图中能量由 1.84 倍节省因子换算。');
}
{
const s=page(2,'预加查表能否省面积，取决于输入并行度','2022 年的 12 nm 设计在装载权重时先计算 A+B，后续只要按输入位选择结果','第 18 至 19 页',[9],'以两个输入位为例，四种组合分别对应 0、A、B 和 A+B。更换权重时必须更新预计算结果。');
chart(s,'整宏面积估算（各位宽的无查表版本为 100）',['1 位输入','4 位输入'],[['不查表',[100,100]],['共享查表',[107,84]]],130,'0','第 18 页，原图 3');
side(s,'+7% 与 −16%','并行输入可分摊查表开销','单比特输入难以分摊查表开销。四位输入可以共用一组预加结果。','两组面积各有基线。通路功率另降 21%，整宏节能幅度仍需单独测量。');
}
{
const s=page(2,'三种读写电路分别解决等待、密度和布线问题','从 2022 到 2023 年，独立端口和共享逻辑改变了读写时序，也改变了面积的统计范围','第 17 至 20 页',[6,7,12],'读写重叠只在异地址且有数据可写时生效。对比面积前，应先确认面积属于全加器、读出电路还是存储与位乘组合。');
table(s,[['设计','电路改变','原文对照','适用条件'],['2022　12T','读写各用一套时钟，静态读端省去逐拍预充','反极性全加器面积减 12.5%，乘加功率减 15%','异地址可并发读写'],['2022　动态读出','多行共享逻辑，预充后按输入放电并锁存','读出面积为所选逐次逼近型 ADC 的 1/17.5','计算时间小于 600 ns，读出功能有差异'],['2023　双 8T','把读选择和位乘合并到共享的或与非门','器件从 28 个减至 24 个，局部版图面积减 11%','器件数与版图面积降幅不同']],[214,320,335,299],{sz:15,h:405});
}
{
const s=page(2,'时钟速度与漏电要分开优化','锁存借时改变允许的时钟周期，混合阈值改变漏电，有符号进位逻辑缩短关键路径','第 19 至 20 页',[10,13],'借时例子是图中约束的复算。静态时序用同一工艺角、供电和温度对照超前进位版本。');
table(s,[['技术','作用位置','原始值','新值','结果与证据'],['2022　锁存借时','最短路径延至 0.7 ns','1.71 ns','1.35 ns','示意时钟周期缩短 21.05%'],['2023　混合阈值','非关键路径用高阈值','100','61.4','阵列漏电功率下降 38.6%'],['2023　符号进位','优化超前进位路径','1.36 GHz','1.49 GHz','静态时序频率提高 9.56%']],[240,275,150,150,353],{sz:15,h:348,right:[2,3]});
bottom(s,'漏电功率以全低阈值阵列为 100。频率对照取 0.9 V、−40°C 慢角，实测任务速度还受供数影响。');
}

{
const s=page(3,'D6CIM 减少了切换次数，乘加仍需 64 周期','2023 年的设计保留一组权重，先算完 8 个输入位，再切换到下一组权重','第 20 至 21 页',[14,15],'固定 8 个输入位和 8 组权重，分别按两个次序枚举。总工作量相同，但字线切换次数不同。');
chart(s,'两种执行顺序的资源用量（各项以输入优先为 100）',['字线与局部位线活动','移位器数','运算周期'],[['输入优先',[100,100,100]],['位优先',[12.5,22.22,100]]],125,'0.00','第 21 页，原图 5，分别按原始活动、9 个移位器和 64 周期归一');
side(s,'−87.5%','字线与局部位线活动降幅','8 个输入位共用一次权重选择。移位器从 9 个减到 2 个，乘加次数不变。','另一个改动用混合压缩器和传输门全加器替换传统加法树，局部算术器件数减少 52%。');
}
{
const s=page(3,'只需一路输出时，脉动传输的能效是广播的 5.76 倍','S2D-CIM 芯片实测（2024 年），0.6 V、8 位输入与权重、21 位输出、输入翻转率 12.5%、权重零值占 50%','第 25 页',[17],'让观众先预测满载时哪一种方式更高效，再看最右侧。广播一次服务全部列，脉动的额外寄存传输始终要付出代价。');
chart(s,'相同宏在不同有效输出数下的能效（TOPS/W）',['1 路','4 路','满载'],[['广播',b(120,119,122)],['脉动',a(120,119,122)]],30,'0.000','第 25 页，原图 6');
side(s,'−62.34%','满载时脉动模式的能效降幅','输出少时，逐列传入不同向量，让本来空闲的列参与计算。到 4 路输出时，能效增幅缩小到 48.85%。','满载时所有列都已有任务，额外传输只能增加开销。选择模式前要知道实际输出数。');
}
{
const s=page(3,'能效还取决于何时换权重、何处存结果','复用绕开了部分重复运算，也增加了缓存状态、调度逻辑或额外的存储位','第 24 至 27 页',[16,21,25,28,29],'先识别实测、仿真与调度示例。再判断相同模型的权重重用次数、非零项分布和片外带宽是否相近。');
table(s,[['路线年与技术','数据怎样移动','结果及适用范围'],['2024　3 nm 双电源','从不换行改为每 4 周期换行','实测能效从 32.5 降至 22.9 TOPS/W'],['2025　乘积缓存','提前两拍计算即将缺失的乘积','ResNet50 模拟吞吐约为无预取时的 1.9 倍'],['2025　OS-CIM','就地保留部分和，动态调度非零项','50% 稀疏示例从 16 拍减至 8 拍，利用率达 96%'],['2026　写侧编码','写入时把 8 位权重编码成 12 位','锁存器设计的计算功率降 28%，面积增 7%'],['2026　双模型复用','脉冲网络与卷积网络共享硬件','相比分离实现，架构模拟面积减 33%']],[244,391,533],{h:413,sz:14.5});
}
{
const s=page(3,'共享权重提高了算力密度，能效取决于换行频率','2025 年的编译器把权重装载从 64 拍缩至 32 拍。2026 年的双路设计让一次读出服务两路输入','第 24 至 25 页',[24,30],'装载周期是 2025 年 3 nm 方案的结构推导。下图只比较 2026 年 2 nm 芯片中的 A 和 B。');
chart(s,'2 nm 双路与单路的实测能效（TOPS/W）',['只算乘加','每拍换权重行'],[['单路 A',b(180,181)],['双路 B',a(180,181)]],120,'0.0','第 25 页，2 nm 设计原图 5');
side(s,'+21.86%','双路 B 的算力密度增幅','密度从 36.6 增至 44.6 TOPS/mm²。只算乘加时能效下降 7.11%，每拍换行时提高 2.16%。','两种实现均采用 0.5 V、INT8、64 输入、8 输出和 18 行。容量和计算资源也发生变化。');
}
{
const s=page(4,'缩短浮点数据通路，可以从对齐和表示入手','不同方案保留的数值信息不同。面积、功率和速度需要与各自的误差条件一起读','第 27 至 29 页',[11,18,20,27,32],'以低位近似乘法为例，3 乘 3 的结果可能由 9 改成 7。精确的整数归约也无法还原在此之前已舍弃的数值。');
table(s,[['设计','具体改动','局部或指定条件收益','精度与适用边界'],['2023　DB6T','双位并读并近似低位乘法','组合方案吞吐为原来的 2 倍','内部带宽需求减少 18.70%'],['2024　精确 POSIT','移位和按位或处理变长字段','尺度处理器面积减 67.8%','保持该字段的精确语义'],['2024　STAR','对称对齐并截断部分积','算术电路面积减 24.59%','均方根误差从 0.06% 升至 1.32%'],['2026　MXFP','用锁存器逐位移动数据','仿真乘加能量减 24.81%','固定 64 路乘加并保留 15 位'],['2026　FP8 双指数','分组对齐后恢复位权','串行对齐从 5 拍减至 4 拍','词错率 4.79%，后对齐为 4.55%']],[215,292,309,352],{h:430,sz:14});
}
{
const s=page(4,'近似 POSIT 省下的周期会带来多少误差？','2025 年的设计按多行尾数的需要分配计算周期。越早停止计算，舍弃的有效位可能越多','第 28 页',[23],'两个数值必须成对出现。这里的平均绝对百分比误差衡量算术结果偏差，不能改写成分类准确率损失。');
chart(s,'ResNet18 的相对速度（向上取整为 1）',['向上取整','向下取整','最小周期'],[['相对速度',[1,1.89,2.31]]],2.8,'0.00','第 28 页，原图 14a');
text(s,'Panel heading','平均绝对百分比误差',box(790,188,432,45),17,ink,true);
table(s,[['周期策略','误差'],['向上取整','0.13%'],['向下取整','3.24%'],['最小周期','6.85%']],[235,198],{x:790,y:258,h:242,right:[1]});
text(s,'Meaning','速度最高的方案误差也最大。这项误差度量算术偏差，任务准确率需要另测。',box(790,523,432,102),16,grey);
}
{
const s=page(4,'OA-CIM 三步优化后的累计能效为基线的 3.85 倍','普通值用 INT4，异常值用 BF16。一个异常值占用四个低位槽，其余三个位置需要置零','第 28 页',[22],'所有步骤都与同一混合精度基线比较。按相邻两根柱子的比值计算边际收益，不能把各阶段的累计倍数相乘。');
chart(s,'OPT 评估中的累计能效（初始方案为 1）',['初始方案','加入查表','再共享指数','再编码与门控'],[['累计能效',[1,...a(142,143,144)]]],4.6,'0.00','第 28 页，原图 20');
side(s,'+25%','最后一步相对上一步的增幅','查表让两种精度共用乘加硬件，共享指数进一步减少重复逻辑。最后通过编码与门控减少翻转。','最后一步的增幅是 3.85 / 3.08 − 1。采用哪种异常值阈值，还要检查被置零的数据对模型质量的影响。');
}
{
const s=page(5,'校验和门控的收益取决于参照电路','保护逻辑可以比传统方案小很多，但加入保护后，整宏依然要付出面积或能量成本','第 29 至 30 页',[19,31,33],'先问对比对象是否提供同样的故障覆盖。TCL 的使能是时序控制，不能据此推断低电压下永远正确。');
table(s,[['方案','优化原理','与已有方案相比','代价与条件'],['2024　ETCIM','翻转故障行，在输入端补偿','相对传统修复，修复模块面积减 92.23%','对照普通宏，受保护宏能效低 12.22%'],['2026　余数校验','权重和校验信息一起乘加，结果统一检查','相对分离保护，保护逻辑功率减 60.09%','对照无保护逻辑，面积增 8.41%，功率增 8.15%'],['2026　TCL','等待计数稳定后再启动后级加法器','布线后仿真能效为无门控版本的 1.42 倍','面积效率降 6%，计数仍须在相位内完成']],[208,289,332,339],{sz:15,h:408});
}
{
const s=page(5,'逻辑面积减少 68.97%，集成面积只减少 7.87%','2026 年 OpenACM 预印本给出同一 64×32 配置的布线后评估。两种实现的 SRAM 面积均为 48,642 μm²','第 31 页',[26],'总面积的变化量等于逻辑面积的变化量，但分母从 6,268 变成了 54,910。这里采用精确方案对比 AC4-4。');
chart(s,'精确与近似实现的面积（μm²）',['算术逻辑','含存储的整体'],[['精确实现',b(159,160)],['AC4-4',a(159,160)]],65000,'#,##0','第 31 页，表 II');
side(s,'5.24 ns','两种实现的关键路径延迟相同','原设计的逻辑仅占总面积约 11.4%。相同的 4,323 μm² 节省量，换成整宏面积作分母，降幅就小得多。','SRAM 访问仍限制速度。功率从 2.320 降至 0.642 mW，来自 100 MHz 的布线后评估。');
}
{
const s=page(5,'先确定工作负载，再选择优化位置','从一次有效点积出发，分别记录供数、计算、更新和校验的成本，保留每项改动的原始基线','第 6 至 8 页、第 30 至 32 页',[8,17,23,26,30],'把同一个实际模型映射到候选架构。固定精度和质量约束后重算整个任务的时延与能量，才能判断局部收益能否保留。');
table(s,[['观测到的问题','优先考察的技术','验证收益所需的对照'],['串行轮数过多','Booth 编码或共享查表','相同精度与并行度下的周期、补偿和表项面积'],['计算列经常空闲','脉动传输或稀疏调度','逐层有效输出数、空闲周期和额外传输能量'],['权重切换频繁','多行装载或双路权重复用','分别测量只做乘加和计入换行的能效'],['浮点对齐成本过高','分组指数或可变尾数位宽','同时记录任务质量、吞吐与整宏面积']],[260,354,554],{h:355,sz:15});
bottom(s,'局部节省能否转化为整宏收益，取决于该模块原来的占比，以及优化后哪个环节限制速度。');
}
if(used.size!==34||p.slides.items.length!==20)throw Error('Missing milestone or slide');
// Native slide links keep the year matrix and the early-history table usable as an index.
const links={3:{},4:{}};
const reference=p.layouts.add('技术原理与算例');
reference.setParentLayoutId(master.id);
const hot=(name,type,index,pos,sty)=>defineLayoutSlot(reference,{name,type,index,position:pos,style:sty,bodySubtitle:type==='subtitle'||name.startsWith('Explanation')});
const topic=hot('Section','body',3,box(56,22,745,30),style(13,teal,true));
const headline=hot('Title','title',0,box(54,55,1174,64),style(30,ink,true));
const prompt=hot('Subtitle','subtitle',1,box(56,124,1168,62),style(16.5,grey));
const sourceLine=hot('Source','body',2,box(56,661,1150,38),{...style(10.5,grey),italic:true});
const stepSlots=[0,1,2].map(j=>{
  const y=192+j*153;
  return [hot('Step '+j,'body',4+2*j,box(56,y,651,34),style(17,teal,true)),
          hot('Explanation '+j,'body',5+2*j,box(56,y+41,650,104),{...style(15.5,ink),verticalAlignment:'top'})];
});
const drawing=p.layouts.add('前后对照图');
drawing.setParentLayoutId(master.id);
const labelSlot=(name,type,index,position,style)=>defineLayoutSlot(drawing,{name,type,index,position,style});
const figureSection=labelSlot('Section','body',3,box(56,22,745,30),style(13,teal,true));
const figureTitle=labelSlot('Title','title',0,box(54,55,1174,64),style(29,ink,true));
const figureSource=labelSlot('Source','body',2,box(56,661,1090,38),{...style(10.5,grey),italic:true});
function navigation(s,no,back,caption,isFigure){
 const label=isFigure?'返回原理与算例':'查看前后对照图';
 links[no]={[label]:no+(isFigure?-1:1),[caption]:back};
 text(s,'Companion',label,box(815,20,205,34),13,teal,true,'right');
 text(s,'Back',caption,box(1030,20,194,34),13,teal,true,'right');
}
function panel(s,d,j){
 const x=j?674:56, accent=j?teal:'#934A0A', tag=j?'对照 B':'对照 A';
 text(s,tag+' heading',(j?'B    ':'A    ')+d.title,box(x,136,550,48),18,accent,true);
 const bars=d.nodes.map(({x:dx,y,w,h,lines,role,colors:[fill,border,fg]},k)=>{
   const shape=s.shapes.add({name:tag+' · '+k+' · '+lines[0],geometry:'rect',
     position:box(x+dx,202+y,w,h),fill,line:{style:'solid',width:role==='label'?0:1.3,fill:border}});
   shape.text=lines.join('\n');
   shape.text.style={...style(14,fg,!['idle','plain'].includes(role),'center'),wrap:'none'};
   return shape;
 });
 // A shared trunk at a split or merge is deliberate. Joined connectors only run
 // in the white channel between successive columns, never over a block label.
 for(const [a,b] of d.edges){
   const aligned=d.nodes[a].y+d.nodes[a].h/2===d.nodes[b].y+d.nodes[b].h/2;
   s.shapes.connect(bars[a],bars[b],{kind:aligned?'straight':'elbow3',fromSide:'right',toSide:'left',
     line:{style:'solid',fill:j?'#177D70':'#976337',width:2.4},tail:{type:'triangle',width:'med',length:'med'}});
 }
 const caption=text(s,tag+' explanation',d.caption,box(x,497,550,76),15,ink);
 caption.text.verticalAlignment='top';
}
for(const [i,n] of N.slice(0,34).entries()){
 const slide=p.slides.add({layoutId:reference.id}),d=n.lesson;
 slide.background.fill=paper;
 const back=i<5?4:3,caption=i<5?'返回早期探索':'返回技术路线';
 const no=21+i*2;
 links[back][i<5?n.name:mapName[i]]=no;
 navigation(slide,no,back,caption,false);
 fillLayoutSlot(slide,topic,n.year+'    /    '+n.name+'    /    '+T[n.track][0]);
 fillLayoutSlot(slide,headline,check(n.h));
 fillLayoutSlot(slide,prompt,check(d.question.replace(/。$/,'')));
 fillLayoutSlot(slide,sourceLine,'来源　'+refs+'，第 '+n.page+' 页。'+n.kind+'。'+(d.caption.startsWith('教学')?'教学示例用于解释机制，未计入论文的测量数据。':'原始对照条件与文献链接见备注。'));
 d.steps.forEach(([title,detail],j)=>{
  fillLayoutSlot(slide,stepSlots[j][0],'0'+(j+1)+'    '+title);
  fillLayoutSlot(slide,stepSlots[j][1],detail);
 });
 text(slide,'Panel heading',check(d.caption),box(744,191,480,40),16,ink,true);
 table(slide,d.table,[166,160,154],{x:744,y:243,h:251,sz:13.5});
 const read=text(slide,'How it works',d.reading,box(744,516,480,137),15,grey);
 read.text.verticalAlignment='top';
 notes(slide,[i],'第 '+n.page+' 页',[n.how,n.cost]);
 const figure=p.slides.add({layoutId:drawing.id}),g=n.diagram;
 figure.background.fill=paper;
 fillLayoutSlot(figure,figureSection,n.year+'    /    '+n.name+'    /    '+g.kind+'对照');
 fillLayoutSlot(figure,figureTitle,check(g.headline));
 navigation(figure,no+1,back,caption,true);
 g.panels.forEach((d,j)=>panel(figure,d,j));
 text(figure,'Comparison reading',g.takeaway,box(56,578,1168,71),16,teal,true);
 fillLayoutSlot(figure,figureSource,'来源　'+refs+'，第 '+n.page+' 页。教学示意图简化了实现细节，定量对照条件见备注。');
 notes(figure,[i],'第 '+n.page+' 页',[g.takeaway,n.how,n.cost,...(n.comparison?[n.comparison.context]:[])]);
}
if(p.slides.items.length!==88||Object.keys(links[3]).length!==29||Object.keys(links[4]).length!==5)throw Error('Check lesson links');
await fs.writeFile(path.join(dir,'links.json'),JSON.stringify(links));
const draft=path.join(dir,'candidate.pptx'), output=path.join(root,'reports/evolution/atlas','SRAM_DCIM_演进与PPA.pptx');
await (await PresentationFile.exportPptx(p)).save(path.join(dir,'raw.pptx'));
await fs.writeFile(path.join(dir,'sources.json'),JSON.stringify(chartSources));
execFileSync(env.RUNTIME_PYTHON,[path.join(root,'scripts/atlas/workbooks.py'),dir]);
const result=path.join(dir,'validated','edition-'+Date.now()+'.pptx');
await fs.mkdir(path.dirname(result),{recursive:true});
await finalizePresentation({
  workspaceDir:root,candidatePath:draft,finalPath:result,
  pythonExecutable:env.RUNTIME_PYTHON,
  integrityValidatorPath:lib('inspect_presentation_package_integrity.py'),
  layoutValidatorPath:lib('inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],
  requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:charts,
  fontPolicy,verifyArtifactToolImport:true,
  receiptPath:path.join(dir,'validation-'+Date.now()+'.json')
});
await fs.copyFile(result,output);
console.log(JSON.stringify({output,charts,tables,nodes:used.size}));
