// The same blocks and named ports also drive PowerPoint's native connectors.
function flowChart(panel,side,prefix) {
  const id=prefix+'-arrow-'+side, color=side?'#177D70':'#976337';
  const paths=panel.edges.map(([i,j])=>{
    const a=panel.nodes[i],b=panel.nodes[j], x=a.x+a.w,y=a.y+a.h/2, end=b.y+b.h/2;
    const path=y===end?`M ${x} ${y} H ${b.x}`:`M ${x} ${y} H ${(x+b.x)/2} V ${end} H ${b.x}`;
    return `<path d="${path}" stroke="${color}" stroke-width="2.5" fill="none" marker-end="url(#${id})"/>`;
  }).join('');
  const labels=panel.nodes.map(({x,y,w,h,role,lines,colors:[bg,border,fg]})=>{
    const weight=role==='idle'||role==='plain'?500:680;
    return `<g><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4" fill="${bg}" stroke="${border}" stroke-width="1.4"/>
      ${lines.map((line,j)=>`<text x="${x+w/2}" y="${y+h/2+(j-(lines.length-1)/2)*24+6.5}" font-weight="${weight}" fill="${fg}">${esc(line)}</text>`).join('')}</g>`;
  }).join('');
  const describe=panel.nodes.map(o=>o.lines.join(' ')).join('，');
  return `<svg class="networkView" viewBox="-3 -1 556 280" role="img" aria-label="${esc(panel.title+'。'+describe)}" font-size="19" text-anchor="middle">
    <defs><marker id="${id}" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path fill="${color}" d="M0 0 L10 5 L0 10 Z"/></marker></defs>
    ${paths}${labels}</svg>`;
}
function comparisonView(n){
  const g=n.diagram;
  return `<section class="comparison" aria-label="${g.kind}对照">
    <div class="compareTitle"><h3>${esc(g.headline)}</h3><small>教学示意 · ${g.kind}对照</small></div>
    <div class="comparePair">${g.panels.map((p,j)=>`<div class="diagramSide">
      <button type="button" aria-haspopup="dialog" data-zoom="${j}" aria-label="放大查看${esc(p.title)}">
      <span class="diagramHeader"><strong>${j?'B':'A'}　${esc(p.title)}</strong><span>放大 ↗</span></span>
      ${flowChart(p,j,'reader')}</button>
      <p>${esc(p.caption)}</p></div>`).join('')}</div>
    <p class="diagramNote">${esc(g.takeaway)}</p>
  </section>`;
}
function enlargeDiagram(n,j){
  const pop=$('diagramZoom'),g=n.diagram;
  $('diagramName').textContent=n.name+' · '+g.kind+'对照';
  const toggles=pop.querySelectorAll('[data-side]');
  function switchTo(index){
    const d=g.panels[index];
    toggles.forEach((b,k)=>{
      b.setAttribute('aria-pressed',k===index);
      b.textContent=(k?'B':'A')+'　'+g.panels[k].title;
      b.onclick=()=>switchTo(k);
    });
    $('largeDiagram').innerHTML=flowChart(d,index,'large');
    $('diagramCaption').textContent=d.caption;
  }
  switchTo(j);
  const fit=$('fitDiagram'), viewport=$('largeDiagram');
  function resize(full) {
    viewport.classList.toggle('fit',full);
    fit.textContent=full?'放大细节':'适应宽度';
    pop.querySelector('.zoomTools span').textContent=full?'已显示全图':'左右滑动查看全图';
  }
  resize(false);
  fit.onclick=()=>resize(!viewport.classList.contains('fit'));
  pop.showModal();
  toggles[j].focus({preventScroll:true});
  $('largeDiagram').scrollLeft=0;
  pop.scrollTop=0;
}
$('diagramZoom').addEventListener('click',e=>{
  if(e.target===e.currentTarget){
    const b=e.target.getBoundingClientRect();
    if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)e.target.close();
  }
});
