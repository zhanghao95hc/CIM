// The same blocks and named ports also drive PowerPoint's native connectors.
function flowChart(panel,side,prefix,frame=null,held=false) {
  const id=prefix+'-arrow-'+side, color=side?'#177D70':'#976337';
  const pulse=side?'#007866':'#af530a', depth=panel.nodes.map(()=>0);
  let dots='';
  const paths=panel.edges.map(([i,j],k)=>{
    const a=panel.nodes[i],b=panel.nodes[j], x=a.x+a.w,y=a.y+a.h/2, end=b.y+b.h/2;
    const path=y===end?`M ${x} ${y} H ${b.x}`:`M ${x} ${y} H ${(x+b.x)/2} V ${end} H ${b.x}`;
    const lit=frame?.wires.includes(k)&&!held;
    if(lit){
      depth[j]=Math.max(depth[j],depth[i]+1);
      dots+=`<circle data-wire="${k}" data-stage="${depth[i]}" r="5" fill="${pulse}" stroke="#fff" stroke-width="1.6" visibility="hidden"/>`;
    }
    return `<path data-edge="${k}" d="${path}" stroke="${lit?pulse:color}" opacity="${!frame||lit?1:.26}" stroke-width="${lit?3.5:2.5}" fill="none" marker-end="url(#${id})"/>`;
  }).join('');
  const labels=panel.nodes.map(({x,y,w,h,role,lines,colors:[bg,border,fg]},k)=>{
    const active=frame?.active.includes(k), seen=frame?.seen.includes(k);
    const weight=active||!['plain','idle'].includes(role)?680:500;
    const current=frame?.labels[k]?.split('/') || lines;
    const shade=(!frame||active||role==='label') ? 1 : (seen ? .82 : .56);
    const retained=held && panel.kind!=='时序' && !panel.edges.some(([src])=>src===k);
    const strong=active&&role!=='idle'&&(!held||retained);
    return `<g data-block="${k}" data-stage="${depth[k]}" class="${active?'live':''}" opacity="${shade}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4" fill="${strong?pulse:bg}" stroke="${active?pulse:border}" stroke-width="${active?2:1.4}"/>
      ${current.map((line,j)=>`<text x="${x+w/2}" y="${y+h/2+(j-(current.length-1)/2)*24+6.5}" font-weight="${weight}" fill="${strong?'white':fg}">${esc(line)}</text>`).join('')}</g>`;
  }).join('');
  const describe=frame?frame.value+'。'+frame.note:panel.nodes.map(o=>o.lines.join(' ')).join('，');
  return `<svg class="networkView" data-depth="${Math.max(1,...depth)}" viewBox="-3 -1 556 280" role="img" aria-label="${esc(panel.title+'。'+describe)}" font-size="19" text-anchor="middle">
    <defs><marker id="${id}" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path fill="${color}" d="M0 0 L10 5 L0 10 Z"/></marker></defs>
    ${paths}${labels}${dots}</svg>`;
}
function comparisonView(n){
  const g=n.diagram;
  return `<section class="comparison" aria-label="${g.kind}对照">
    <div class="compareTitle"><h3>${esc(g.headline)}</h3><small>${n.replay.unit==='拍'?'教学周期 · 非实测时延':'原理分步 · 不计时钟周期'}</small></div>
    <p class="replaySample"><strong>算例</strong>${esc(n.replay.sample)}</p>
    ${replay.controls(n)}
    <div class="comparePair">${g.panels.map((p,j)=>`<div class="diagramSide">
      <button type="button" aria-haspopup="dialog" data-zoom="${j}" aria-label="放大查看${esc(p.title)}">
      <span class="diagramHeader"><strong>${j?'B':'A'}　${esc(p.title)}</strong><span>放大 ↗</span></span>
      ${flowChart(p,j,'reader')}</button>
      <div class="traceReadout" hidden></div>
      <p class="diagramCaption">${esc(p.caption)}</p></div>`).join('')}</div>
    <p class="diagramNote">${esc(g.takeaway)}</p>
  </section>`;
}
function enlargeDiagram(n,j){
  const pop=$('diagramZoom'),g=n.diagram;
  replay.pause();
  $('zoomPlayer').innerHTML=replay.controls(n);
  $('diagramName').textContent=n.name+' · '+g.kind+'对照';
  const toggles=pop.querySelectorAll('.zoomTabs button[data-side]');
  function switchTo(index){
    const d=g.panels[index];
    toggles.forEach((b,k)=>{
      b.setAttribute('aria-pressed',k===index);
      b.textContent=(k?'B':'A')+'　'+g.panels[k].title;
      b.onclick=()=>switchTo(k);
    });
    $('diagramCaption').textContent=d.caption;
    replay.zoom(index);
  }
  pop.showModal();
  switchTo(j);
  const fit=$('fitDiagram'), viewport=$('largeDiagram');
  function resize(full) {
    viewport.classList.toggle('fit',full);
    fit.textContent=full?'放大细节':'适应宽度';
    pop.querySelector('.zoomTools span').textContent=full?'已显示全图':'左右滑动查看全图';
  }
  resize(false);
  fit.onclick=()=>resize(!viewport.classList.contains('fit'));
  toggles[j].focus({preventScroll:true});
  $('largeDiagram').scrollLeft=0;
  pop.scrollTop=0;
}
$('diagramZoom').addEventListener('close',()=>replay.closeZoom());
$('diagramZoom').addEventListener('click',e=>{
  if(e.target===e.currentTarget){
    const b=e.target.getBoundingClientRect();
    if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)e.target.close();
  }
});
