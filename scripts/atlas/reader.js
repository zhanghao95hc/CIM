'use strict';
const $=id=>document.getElementById(id);
const {nodes:N,rows:R,tracks:T}=JSON.parse($('data').textContent);
const core=N.slice(0,34), idOf=R.map((_,i)=>N.findIndex(n=>n.rows.includes(i)));
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const num=v=>Number.isFinite(+v)?(+v).toLocaleString('en-US',{maximumSignificantDigits:6}):esc(v);
const percent=v=>(v>0?'+':'')+(+v).toFixed(2)+'%';
const metricNames={power:'功率',area:'面积',energy:'能量',energy_efficiency:'能效',throughput:'处理速率',latency:'延迟',readout_area:'读出面积',clock_period_constraint_model:'时钟周期约束',transistor_count_combined:'算术器件数',WL_LBL_switching_activity:'字线与局部位线活动',leakage_power:'漏电功率',integration_area:'集成面积',density:'算力密度',logic_area:'逻辑面积',frequency:'频率',macro_area:'宏面积',clock_period:'时钟周期',critical_path_delay:'关键路径延迟',integration_power:'集成功率',control_steps:'更新步骤',transistor_count:'器件数',mapping_utilization:'映射利用率',shifter_count:'移位器数量',minimum_path_delay:'最短路径延迟',routing_tracks:'布线轨数'};
const label=r=>esc(metricNames[r.metric]||r.metric);
const unit=r=>esc((r.unit||'').replace(/^normalized.*/i,'归一值').replace('um2','μm²').replace('mm2','mm²').replace(/^cycle$/,'周期'));
const source=n=>/^https?:\/\//.test(n.url)?`<a href="${esc(n.url)}" target="_blank" rel="noopener">论文来源 ↗</a>`:'';
const opt=(v,name)=>`<option value="${v}">${esc(name)}</option>`;
const pdf=n=>`<a href="../SRAM_DCIM_技术路线演进与PPA研究.pdf#page=${n.page}" target="_blank">报告第 ${n.page} 页 ↗</a>`;
const bars=(s,cap=Math.max(...s.map(z=>z[1])))=>`<div class="bars">${s.map(([key,v])=>`<div class="bar"><span>${esc(key)}</span><div><i style="width:${v*100/cap}%"></i></div><strong>${num(v)}</strong></div>`).join('')}</div>`;
/*DIAGRAMS*/
let current=17,route=-1,tab='map',caseNo=0,point=0;
function show(key){
  replay.pause();
  tab=key;
  document.querySelectorAll('main>section').forEach(el=>el.hidden=el.id!==key);
  document.querySelectorAll('[data-tab]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.tab===key));
  window.scrollTo(0,0);
}
function stop(k,j) {
  let n=N[k],early=n.track===0;
  return `<button class="stop" data-stop="${k}" title="${n.year}　${n.h}" aria-label="${n.year} ${n.name} ${n.kpi}" style="grid-column:${j+1}">${early?`<span class="yr">${n.year}</span>`:`<i></i><span class="mobile">${n.year}</span>`}<b>${n.name}</b><small>${n.kpi}</small></button>`;
}
T.forEach(([name,color,list],i)=>{
  let first=list.findIndex(x=>x!==null),last=list.findLastIndex(x=>x!==null);
  let line=`<div id="row${i}" class="${i?'track':'orig'}" style="--c:${color};--start:${(first+.5)*100/11}%;--end:${(10.5-last)*100/11}%"><button class="lab" data-route="${i}" title="只看${name}">${name}</button><div class="stops">${list.map((k,j)=>k===null?'':stop(k,j)).join('')}</div></div>`;
  if(!i)$('early').innerHTML=line;
  else {
    if(i===1)$('network').innerHTML='<div class="axis"><span>技术分支</span><div>'+[2021,2022,2023,2024,2025,2026].map(y=>`<b>${y}</b>`).join('')+'</div></div>';
    $('network').insertAdjacentHTML('beforeend',line);
  }
});
function choose(k,scroll=false){
  replay.pause();
  current=k;
  const n=N[k],r=R[n.pick];
  if(n.track!==route)route=-1;
  const path=route<0?core.map((_,j)=>j):T[route][2].filter(x=>x!==null);
  const ix=path.indexOf(k);
  T.forEach((_,i)=>{$('row'+i).classList.toggle('muted',route>=0&&route!==i);$('row'+i).querySelector('.lab').setAttribute('aria-pressed',i===route)});
  document.querySelectorAll('.stop').forEach(b=>{b.classList.toggle('on',+b.dataset.stop===k);b.setAttribute('aria-pressed',+b.dataset.stop===k)});
  $('reset').textContent=route<0?'选择分支名可聚焦':'显示全部分支';
  $('reset').disabled=route<0;
  const chart=r?`<h3>${label(r)}（${unit(r)}）</h3><div class="big">${percent(r.pct)}</div>${bars([[n.comparison.base,r.before],[n.comparison.variant,r.after]])}<p>${esc(n.comparison.context)}</p><div class="meta">原文定位　${esc(r.source_locator)}</div><details><summary>查看台账原始口径</summary><p class="meta">${esc(r.baseline)}<br>${esc(r.conditions)}</p></details>`:`<div class="tag">${n.kind}</div><div class="big">${n.kpi}</div>${k===2?bars([['1 位权重',16],['16 位权重',5]])+'<p>同为 128 个位置，数值表示并行输出路数。</p>':''}<p>原文未提供可分离的同条件优化前后值。保留原型数据、应用模型或结构推导。</p>`;
  $('details').innerHTML=`<div class="actions"><div><select aria-label="选择技术节点" id="picker">${path.map(j=>opt(j,N[j].year+'　'+N[j].name)).join('')}</select><span class="meta">${ix+1} / ${path.length}</span></div><div><button data-step="-1" ${ix===0?'disabled':''}>上一个</button><button data-step="1" ${ix===path.length-1?'disabled':''}>下一个</button><button data-top>回到路线图 ↑</button></div></div>
  <article class="lesson">
    <div class="tag">${esc(T[n.track][0])}　/　${esc(n.kind)}</div>
    <h2>${esc(n.h)}</h2>
    <p class="question">${esc(n.lesson.question)}</p>
    ${comparisonView(n)}
    <div class="explain">
      <div class="steps">
        <ol>${n.lesson.steps.map(([head,body])=>`<li><h3>${esc(head)}</h3><p>${esc(body)}</p></li>`).join('')}</ol>
      </div>
      <figure class="example">
        <figcaption>${esc(n.lesson.caption)}</figcaption>
        <table><thead><tr>${n.lesson.table[0].map(col=>`<th scope="col">${esc(col)}</th>`).join('')}</tr></thead>
        <tbody>${n.lesson.table.slice(1).map(row=>`<tr><th scope="row">${esc(row[0])}</th><td>${esc(row[1])}</td><td>${esc(row[2])}</td></tr>`).join('')}</tbody></table>
        <p>${esc(n.lesson.reading)}</p>
      </figure>
    </div>
    <div class="evidence">
      <div><h3>${n.pick<0?'原型与适用范围':'收益与限制'}</h3>
        <p>${esc(n.how)}</p>
        <p class="warn">${esc(n.cost)}</p>
        <div class="sources">${pdf(n)}${source(n)}<button class="link" data-record="${k}">查看 ${n.rows.length} 条记录</button>${cases.some(x=>x.k===k)?`<button class="link" data-case="${cases.findIndex(x=>x.k===k)}">切换工况</button>`:''}</div>
      </div>
      <div class="figure">${chart}</div>
    </div>
    <div class="actions trailing"><div><button data-top>回到路线图 ↑</button></div><div>${ix>0?'<button data-step="-1">上一个</button>':''}${ix+1<path.length?'<button data-step="1">下一个　'+esc(N[path[ix+1]].name)+' →</button>':''}</div></div>
  </article>`;
  $('picker').value=k;$('picker').onchange=e=>choose(+e.target.value,true);
  replay.mount(n);
  $('details').querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>enlargeDiagram(n,+b.dataset.zoom));
  $('details').querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>choose(path[ix+Number(b.dataset.step)],true));
  if(scroll){
    $('details').scrollIntoView({block:'start'});
    $('picker').focus({preventScroll:true});
  }
}
const cases=[
{k:17,name:'输出利用率',title:'脉动模式什么时候更省电？',head:'有效输出',a:'广播',b:'脉动',metric:'宏能效',unit:'TOPS/W',rows:[['1 路',120],['4 路',119],['满载',122]],notes:['一条向量只能用到少数列。逐列传入不同向量后，原本闲置的列也能做有效乘加，能效达到广播的 5.76 倍。','广播本身能利用更多列，脉动模式可回收的空闲算力减少，优势缩小到 48.85%。','所有列都有有效工作。额外的寄存和跨列传输仍耗能，广播更合适。'],env:'同一 S2D-CIM 芯片，0.6 V，8 位输入与 8 位权重，21 位输出，输入翻转率 12.5%，权重零值占 50%。'},
{k:30,name:'换权重频率',title:'两路 MAC 共享权重，总会提高能效吗？',head:'运行方式',a:'单路 A',b:'双路 B',metric:'宏能效',unit:'TOPS/W',rows:[['仅乘加',180],['每拍换行',181]],notes:['只算乘加时，双路实现的能效下降。等量工作消耗的能量上升 7.66%。','每拍都要切换权重行，读出的权重被复用，双路实现的能效略高。'],env:'2 nm，0.5 V，INT8，64 输入、8 输出、18 行。B 的算力密度另有 21.86% 的提升，容量和计算资源也改变。'},
{k:9,name:'输入并行度',title:'预加查表能缩小整宏面积吗？',head:'输入',a:'不查表',b:'查表',metric:'宏面积估算',unit:'各自基线为 1',rows:[['1 位',65],['4 位',64]],notes:['只服务一个输入位时，新增表项和选择器的面积超过省下的首级加法器。','多个输入位共享同一组权重和预加结果，节省的重复电路足以抵消查表成本。'],env:'12 nm 设计估算。每一行都对照相同输入位宽且无查表的宏，不能把两行当作绝对面积比较。'},
{k:26,name:'集成范围',title:'算术逻辑缩小近七成，整宏能省多少？',head:'统计范围',a:'精确',b:'AC4-4',metric:'面积',unit:'μm²',rows:[['逻辑',159],['集成',160]],notes:['只看算术逻辑，面积减少 4,323 μm²，占逻辑原面积的 68.97%。','SRAM 保持 48,642 μm²。相同的 4,323 μm² 仅占集成前总面积的 7.87%。关键路径仍由 SRAM 限制，延迟保持 5.24 ns。'],env:'OpenACM 预印本，64×32，FreePDK45 与 OpenROAD 布线后评估，100 MHz，输出负载 0.5 pF。'},
{k:22,name:'累计收益',title:'三个优化步骤的收益如何相加？',head:'已加入',a:'初始',b:'累计',metric:'能效',unit:'初始基线为 1',rows:[['查表',142],['再共享指数',143],['再加门控',144]],notes:['FIC-LUT 同时服务普通值和异常值，减少重复计算。','第二步相对第一步的增幅为 3.08 / 2.25 − 1，约 36.89%。','最后一步包含 DOWE 和门控，相对上一步再提高 25%。三个数字都以最初的方案为基线，最终结果直接取 3.85 倍。'],env:'OA-CIM 在 OPT 上的设计分解。以同一混合精度基 4 方案为基线。异常值占四个 INT4 槽，需同时检查被置零的三个值。'}];
function story(i,j=0){
  caseNo=i;point=j; const c=cases[i],n=N[c.k],r=R[c.rows[j][1]];
  $('choices').innerHTML=cases.map((v,l)=>`<button data-case="${l}" aria-pressed="${l===i}">${v.name}</button>`).join('');
  const grid=[[c.head,c.a,c.b,'变化'],...c.rows.map(([z,k])=>[z,num(R[k].before),num(R[k].after),percent(R[k].pct)])];
  $('story').innerHTML=`<div class="tag">${n.year}　${n.name}　/　${n.kind}</div><h2>${c.title}</h2><div class="casegrid"><div class="figure"><h3>${c.metric}（${c.unit}）</h3><div class="switch">${c.rows.map(([name],l)=>`<button data-point="${l}" aria-pressed="${j===l}">${name}</button>`).join('')}</div><div class="big">${percent(r.pct)}</div>${bars([[c.a,r.before],[c.b,r.after]],Math.max(...c.rows.flatMap(([,k])=>[+R[k].before,+R[k].after])))}${grid.map((a,l)=>`<div class="gridrow ${l===j+1?'chosen':''}">${a.map(t=>'<span>'+t+'</span>').join('')}</div>`).join('')}</div>
  <div class="storybody"><h3>${c.rows[j][0]}时的变化</h3><p class="warn">${c.notes[j]}</p><h3>电路如何工作</h3><p>${n.how}</p><p class="meta">${c.env}<br>原文定位　${esc(r.source_locator)}</p><div class="sources">${pdf(n)}${source(n)}<button class="link" data-goto="${c.k}">返回技术节点</button></div></div></div>`;
}
function group(r){
  const key=r.metric;
  if(/能效|能量|energy|TOPS_per_W/i.test(key))return '能效与能量';
  if(/power|功率|功耗/i.test(key))return '功率';
  if(/area|density|面积|器件|轨数|transistor|tracks|密度/i.test(key))return '面积与密度';
  if(/吞吐|延迟|周期|带宽|速度|性能|frequency|period|steps|rate|delay|latency|cycles|throughput|performance|utiliz/i.test(key))return '速度与利用率';
  return '其他';
}
function dtype(r){return r.pct!=null?'前后对照':r.value?'原文数值':'未报告或非数值'}
const fields=['search','lane','year','metric','dtype'];
let matches=[];
function ledger(){
  let [query,lane,year,metric,type]=fields.map(k=>$(k).value.trim().toLowerCase());
  matches=[];
  const found=R.map((r,j)=>{
    const i=idOf[j],n=N[i];
    if((lane&&lane!==String(n.track??'edge'))||(year&&year!=n.year)||(metric&&metric!==group(r))||(type&&type!==dtype(r)))return '';
    if(query&&![n.id,n.name,n.title,n.url,n.h,n.how,JSON.stringify(n.lesson),JSON.stringify(n.comparison),label(r),...Object.values(r)].join(' ').toLowerCase().includes(query))return '';
    matches.push(j);
    let val= r.before?num(r.before)+' → '+num(r.after):esc(r.value||'NR');
    return `<details class="rec"><summary><b>${n.year}　${n.name}</b><span>${label(r)}</span><span class="val">${val} <small>${unit(r)}</small></span><em>${r.pct!=null?percent(r.pct):r.value?'原文数值':'未独立报告'}</em></summary><div class="more"><b>${esc(n.title)}</b><p>${esc(r.metric)}　${val} ${esc(r.unit)}</p><p><b>基线　</b>${esc(r.baseline||'无独立前后对照')}</p><p><b>范围　</b>${esc(r.scope||'见原文')}　${esc(r.evidencekind)}</p><p><b>条件　</b>${esc(r.conditions)}</p><p><b>定位　</b>${esc(r.source_locator)}</p><div class="sources">${i<34?`<button class="link" data-goto="${i}">查看节点</button>`+pdf(n):'边界或待核'}${source(n)}</div></div></details>`;
  }).join('');
  $('count').textContent=`${matches.length} 条记录，${matches.filter(j=>R[j].pct!=null).length} 组前后对照`;
  $('csv').disabled=matches.length===0;
  $('results').innerHTML=found||'<p>没有匹配的记录，请调整或清空筛选。</p>';
}
$('csv').onclick=()=>{
  const keys=['metric','baseline','before','after','value','unit','ratio','pct','scope','conditions','evidencekind','source_locator'];
  const a=[['node','year','name',...keys,'source_url'],...matches.map(j=>{const n=N[idOf[j]];return [n.id,n.year,n.name,...keys.map(k=>R[j][k]),n.url]})];
  const csv=a.map(row=>row.map(x=>'"'+String(x??'').replaceAll('"','""')+'"').join(',')).join('\r\n');
  const link=document.createElement('a');link.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));link.download='SRAM_DCIM_PPA.csv';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000);
};
$('lane').innerHTML=opt('','全部路线')+T.map(([name],i)=>opt(i,name)).join('')+opt('edge','边界与待核');
$('year').innerHTML=opt('','全部年份')+[...new Set(N.map(n=>n.year))].sort().map(y=>opt(y,y)).join('');
$('edges').querySelector('div').innerHTML=N.slice(34).map(n=>`<p>${n.year}　${n.name}　${source(n)}</p>`).join('')+'<p>这七项不参与主线定量结论。台账保留其中有数值记录的条目。</p>';
fields.forEach(k=>$(k).oninput=ledger);
function reset(){fields.forEach(k=>$(k).value='')}
$('clear').onclick=()=>{reset();ledger()};
$('reset').onclick=()=>{route=-1;choose(current)};
document.addEventListener('click',event=>{
  let b=event.target.closest('button');if(!b)return;
  const d=b.dataset;
  if('tab'in d)show(d.tab);
  if('stop'in d)choose(+d.stop,true);
  if('route'in d){route=route===+d.route?-1:+d.route;choose(route<0?current:T[route][2].find(v=>v!==null))}
  if('case'in d){story(+d.case);show('cases')}
  if('point'in d)story(caseNo,+d.point);
  if('top'in d)show('map');
  if('goto'in d){route=-1;show('map');choose(+d.goto,true)}
  if('record'in d){reset();$('search').value=N[+d.record].id;ledger();show('ledger')}
});
story(0);ledger();choose(current);show('map');
