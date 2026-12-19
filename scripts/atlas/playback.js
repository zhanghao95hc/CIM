// One playhead drives the main pair and the enlarged view. Frame 0 is the
// original static comparison. A manual step always lands on a stable state.
const replay=(()=>{
  let node, trace, tick=0, phase=1, playing=false, speed=1;
  let request=0, lastTime=0, zoomSide=null, tracks=[], bars=[];
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const interval=3000;
  const controls=n=>{
    const {count,unit}=n.replay;
    const btn=(cmd,text,title=text)=>`<button type="button" data-cmd="${cmd}" title="${title}">${text}</button>`;
    return `<div class="replayBar" role="group" aria-label="同步演示控制" data-unit="${unit}">
      <div class="transport">
        ${btn('play','播放')}${btn('back','上一步','回到上一个状态（←）')}${btn('next','下一步','前进一个状态（→）')}${btn('reset','复位','恢复完整静态图')}
      </div>
      <div class="seekArea">
        <span class="tickLabel"></span>
        <div class="ticks">${Array.from({length:count},(_,i)=>`<button type="button" data-seek="${i+1}" aria-label="跳至第 ${i+1} ${unit}" title="第 ${i+1} ${unit}"><span>${i+1}</span></button>`).join('')}</div>
        <select aria-label="播放速度">${[.5,1,1.5,2].map(x=>opt(x,x+'×')).join('')}</select>
      </div>
    </div>`;
  };
  function sync(){
    for(const bar of bars){
      const play=bar.querySelector('[data-cmd="play"]');
      const ended=tick===trace.count&&phase===1;
      play.textContent=playing?'暂停':ended?'重播':tick?'继续':'播放';
      play.title=play.textContent+'同步演示';
      play.dataset.mode=playing?'pause':ended?'again':'play';
      bar.querySelector('[data-cmd="back"]').disabled=!tick;
      bar.querySelector('[data-cmd="reset"]').disabled=!tick;
      bar.querySelector('[data-cmd="next"]').disabled=tick===trace.count;
      bar.querySelector('.tickLabel').textContent=tick?`第 ${tick} / ${trace.count} ${trace.unit}`:`共 ${trace.count} ${trace.unit}`;
      bar.querySelector('select').value=String(speed);
      bar.querySelectorAll('[data-seek]').forEach(b=>{
        b.setAttribute('aria-current',+b.dataset.seek===tick?'step':'false');
        b.classList.toggle('past',+b.dataset.seek<tick);
      });
    }
  }
  function draw(side,container,readout,large){
    const panel=node.diagram.panels[side], frames=trace.sides[side];
    const held=tick>frames.length, frame=frames[Math.min(tick,frames.length)-1];
    const svg=flowChart(panel,side,large?'large':'reader',frame,held);
    if(large)container.innerHTML=svg;
    else container.querySelector('svg').outerHTML=svg;
    const view=container.querySelector('svg');
    readout.hidden=!frame;
    if(!frame){readout.replaceChildren();return}
    const stage=held?'已完成':`第 ${tick} ${trace.unit}`;
    readout.dataset.tone=side;
    const detail=held?`保留最后一次结果，本${trace.unit}没有新增计算。`:frame.note;
    readout.innerHTML=`<div><span>${stage}</span><strong>${esc(frame.value)}</strong></div><p>${esc(detail)}</p>`;
    if(held)return;
    const depth=+view.dataset.depth;
    const dots=Array.from(view.querySelectorAll('circle[data-wire]'),dot=>{
      const path=view.querySelector('[data-edge="'+dot.dataset.wire+'"]');
      return {dot,path,len:path.getTotalLength(),stage:+dot.dataset.stage};
    });
    const previous=frames[tick-2]?.labels || {};
    const blocks=Array.from(view.querySelectorAll('g.live'),el=>{
      const k=+el.dataset.block, stage=+el.dataset.stage;
      const text=Array.from(el.querySelectorAll('text'));
      const ready=text.map(t=>t.textContent);
      let waiting;
      if(stage && frame.labels[k] && previous[k]!==frame.labels[k]){
        // Leave the old register contents visible until its last input arrives.
        const prior=previous[k]?.split('/');
        waiting=prior?.length===ready.length ? prior : ready.map((s,i)=>i===ready.length-1?'…':s);
      }
      return {el,stage,text,ready,waiting,arrived:true};
    });
    tracks.push({depth,dots,blocks,readout});
  }
  function render(){
    tracks=[];
    document.querySelectorAll('.diagramSide').forEach((side,i)=>{
      draw(i,side,side.querySelector('.traceReadout'),false);
      side.querySelector('.diagramCaption').hidden=!!tick;
    });
    if(zoomSide!==null){
      draw(zoomSide,$('largeDiagram'),$('zoomTrace'),true);
      $('diagramCaption').hidden=!!tick;
    }
    bars=Array.from(document.querySelectorAll('.replayBar'));
    sync();
    move();
  }
  function move(){
    const p=reduced.matches?1:phase;
    for(const bar of bars)bar.style.setProperty('--beat',Math.round(phase*100)+'%');
    for(const {depth,dots,blocks,readout} of tracks){
      // Travel the actual orthogonal routes, passing through successive stages
      // in order. Reserve the last third of a tick to read the settled value.
      const progress=Math.min(1,p/.65)*depth;
      for(const {dot,path,len,stage} of dots){
        const part=progress-stage;
        const on=part>0&&part<1;
        dot.setAttribute('visibility',on?'visible':'hidden');
        if(on){
          const point=path.getPointAtLength(part*len);
          dot.setAttribute('cx',point.x);
          dot.setAttribute('cy',point.y);
        }
      }
      for(const block of blocks){
        const arrived=progress>=block.stage;
        if(arrived!==block.arrived){
          block.el.style.opacity=arrived?'1':'.64';
          if(block.waiting){
            const lines=arrived?block.ready:block.waiting;
            block.text.forEach((label,k)=>label.textContent=lines[k]);
          }
          block.arrived=arrived;
        }
      }
      readout.classList.toggle('settled',progress>=depth);
    }
  }
  function pause(){
    if(!playing)return;
    playing=false;
    cancelAnimationFrame(request);
    sync();
  }
  function animate(now){
    if(!playing)return;
    phase=Math.min(1,phase+(now-lastTime)*speed/interval);
    lastTime=now;
    if(phase<1)move();
    else if(tick<trace.count){tick++;phase=0;render()}
    else{move();pause();return}
    request=requestAnimationFrame(animate);
  }
  function toggle(){
    if(playing){pause();return}
    playing=true;
    if(phase===1){
      tick=tick===trace.count?1:tick+1;
      phase=0;
      render();
    }else sync();
    lastTime=performance.now();
    request=requestAnimationFrame(animate);
  }
  function seek(target){
    pause();
    tick=Math.max(0,Math.min(trace.count,target));
    phase=1;
    render();
  }
  function fitComparison(){
    const box=document.querySelector('.comparison');
    const bottom=box.querySelector('.comparePair').getBoundingClientRect().bottom;
    const room=box.querySelector('.replayBar').getBoundingClientRect().top;
    if(bottom>innerHeight && room>0){
      window.scrollBy(0,Math.min(room, bottom-innerHeight+16));
    }
  }
  document.addEventListener('click',event=>{
    const b=event.target.closest('.replayBar button');
    if(!b)return;
    const start=tick===0&&zoomSide===null;
    if(b.dataset.seek)seek(+b.dataset.seek);
    else switch(b.dataset.cmd){
      case 'play':toggle();break;
      case 'back':seek(tick-1);break;
      case 'next':seek(tick+1);break;
      case 'reset':seek(0);break;
    }
    if(start&&tick)fitComparison();
  });
  document.addEventListener('change',e=>{
    if(e.target.matches('.replayBar select')){speed=+e.target.value;sync()}
  });
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey||!e.target.closest('.comparison,#diagramZoom')||e.target.matches('select'))return;
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      if(e.target.id==='largeDiagram'&&e.target.scrollWidth>e.target.clientWidth)return;
      e.preventDefault();
      seek(tick+(e.key==='ArrowLeft'?-1:1));
    }
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
  window.addEventListener('pagehide',pause);
  return {
    controls,pause,
    mount(n){
      pause();node=n;trace=n.replay;tick=0;phase=1;tracks=[];zoomSide=null;
      bars=[$('details').querySelector('.replayBar')];
      sync();
    },
    zoom(side){zoomSide=side;render()},
    closeZoom(){
      if($('diagramZoom').open)return;
      pause();zoomSide=null;
      $('zoomPlayer').replaceChildren();$('largeDiagram').replaceChildren();
      $('zoomTrace').replaceChildren();render();
    }
  };
})();
