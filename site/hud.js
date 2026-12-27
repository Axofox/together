const layouts = [
  ['rail','Brass Rail','Keep everything on brass bars'],
  ['compass','Pocket Compass','Open a wheel of actions'],
  ['tabs','Workshop Tabs','Keep shortcuts along the edge'],
  ['belt','Tool Belt','Keep tools close to your thumbs'],
  ['quiet','Quiet Mode','Show only the next thing to do'],
  ['classic','Original','Use the familiar island controls']
];
const paths = {
  axe:'<path stroke="#935635" stroke-width="3" d="M15 4L5 21"/><path fill="#91aca7" d="M10 3l6 3 6 1-4 8-5-5-6-2z"/>',
  flower:'<path d="M12 21V10M12 19Q4 19 4 14Q10 14 12 19M12 17Q21 17 20 12Q14 12 12 17"/><path fill="#de866b" d="M12 3C16 0 19 4 17 7C22 11 16 15 12 11C8 15 2 11 7 7C5 4 8 0 12 3Z"/><circle fill="#ffca63" cx="12" cy="7" r="2"/>',
  fish:'<path fill="#80bcb8" d="M6 12Q14 1 23 12Q14 23 6 12L2 17V7Z"/><path d="M16 7q-4 5 0 10M18 11h.5"/>',
  camera:'<rect x="2" y="6" width="14" height="12" rx="3"/><path d="M16 10l6-4v12l-6-4"/>',
  placesBtn:'<path d="M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3zM9 2v17m6-14v17"/>',
  bagBtn:'<path d="M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2M4 10Q4 6 8 6h8q4 0 4 4v11H4zM4 11q8 6 16 0M10 13h4v4h-4z"/>',
  buildBtn:'<path d="M13 3l8 8-4 4-8-8zM11 9l-9 10 3 3 10-10M9 7L6 4l4-2 3 1"/>',
  actBtn:'<path d="M6 13V6a1.5 1.5 0 013 0v5-8a1.5 1.5 0 013 0v8-7a1.5 1.5 0 013 0v7-5a1.5 1.5 0 013 0v8q0 8-7 8-4 0-7-6l-2-4q1-3 4 1zM20 3l2 4"/>',
  compass:'<circle cx="12" cy="12" r="10"/><path fill="currentColor" d="M17 5l-3 9-7 5 3-9z"/>',
  chat:'<path d="M4 5h16a1.5 1.5 0 011.5 1.5v8A1.5 1.5 0 0120 16h-9l-5 4.5V16H4a1.5 1.5 0 01-1.5-1.5v-8A1.5 1.5 0 014 5zM8 10.5h.01M12 10.5h.01M16 10.5h.01"/>',
  fold:'<path d="M6 9l6 6 6-6"/>',
  menu:'<path d="M4 6h16M4 12h16M4 18h16"/>',
  settings:'<path d="M3 7h8m4 0h6M3 17h3m4 0h11"/><circle cx="13" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
  coin:'<g stroke="none"><circle cx="12" cy="12.9" r="10" fill="#8f4f0e"/><circle cx="12" cy="11.6" r="10" fill="#f2b233"/><path fill="#ffe08a" d="M2 11.6a10 10 0 0 1 20 0 10 9 0 0 0-20 0z"/><circle cx="12" cy="11.8" r="7.6" fill="#c97a17"/><circle cx="12" cy="12.4" r="7.2" fill="#e59b25"/><path fill="#a65f10" d="M12 6.8l1.7 4 4 1.7-4 1.7-1.7 4-1.7-4-4-1.7 4-1.7z"/><path fill="#fff0b0" d="M12 5.8l1.7 4 4 1.7-4 1.7-1.7 4-1.7-4-4-1.7 4-1.7z"/><path fill="#ffd566" d="M12 5.8l1.7 4 4 1.7h-5.7zM12 11.5v5.7l-1.7-4-4-1.7z"/></g>',
  bolt:'<path fill="currentColor" stroke-width="1.4" d="M13.4 5.6L7.6 13h3.7l-1 5.6 6.1-7.7h-3.8z"/>',
  tree:'<path stroke="#935635" stroke-width="3" d="M12 22v-6"/><path fill="#6fa257" stroke="#2c5a37" d="M12 1.5l5 6h-2.5l4 5H16l4 5H4l4-5H5.5l4-5H7z"/>',
  stone:'<path fill="#cbb795" stroke="#7b6650" d="M3 19l1.5-9L11 5l8 2 2.5 7-2 5z"/><path stroke="#8d785f" d="M4.5 10l7 2.5L19 7m-7.5 5.5L11 19"/>',
  log:'<path fill="#ad5b2c" stroke="#f4b670" d="M4 10l10-6c6-3 12 7 6 11l-10 6z"/><ellipse cx="7" cy="15.5" rx="5" ry="6" fill="#ffcd88" stroke="#97451d"/><path stroke="#b86932" d="M6 14l2 3"/>'
};
export function icon(key){
  return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+paths[key]+'</svg>';
}
// The part of the screen (in px) that the HUD leaves free. Friend arrows stay inside it.
let clear={left:8,top:120,right:0,bottom:0};
export const hudClear=()=>clear;
const calm=matchMedia('(prefers-reduced-motion:reduce)');
// Count a number up or down to its new value.
function countTo(el,value){
  if(el.goal===value)return;
  const from=el.goal===undefined||calm.matches?value:+el.textContent,start=performance.now();
  el.goal=value;
  const step=now=>{
    if(el.goal!==value)return;
    const t=from===value?1:Math.min(1,Math.max(0,(now-start)/450));
    el.textContent=Math.round(from+(value-from)*(1-(1-t)**3));
    if(t<1)requestAnimationFrame(step);
  };
  step(start);
  if(from!==value)el.animate([{scale:1},{scale:1.25},{scale:1}],{duration:300,easing:'ease-out'});
}
export function installHud({context,clearPanels,fitView}){
  const $=id=>document.getElementById(id);
  const key='together.hud.v1';
  const actions={placesBtn:'Places',bagBtn:'Bag',buildBtn:'Build',actBtn:'Actions'};
  const root=document.createElement('div');
  root.id='islandHud';
  root.innerHTML=`
    <div id="hudBar">
      <button id="resources" aria-label="Resources and friends"><span id="counts">${icon('coin')}<span id="goldCount"></span>${icon('log')}<span id="logCount"></span><i id="stonePart" hidden>${icon('stone')}<span id="stoneCount"></span></i><i id="treePart" hidden>${icon('tree')}<span id="treeCount"></span></i></span><span id="staminaBar" hidden>${icon('bolt')}<span>Stamina</span><b></b></span></button>
      <nav id="shortcuts" aria-label="Island shortcuts">
        ${Object.entries(actions).map(([id,label])=>`<button data-action="${id}" title="${label}" aria-label="${label}">${icon(id)}<span>${label}</span></button>`).join('')}
      </nav>
    </div>
    <button id="hudWheel" aria-label="Quick actions" aria-expanded="false" aria-controls="shortcuts">${icon('compass')}</button>
    <button id="chatShow" aria-label="Open the chat" title="Open the chat">${icon('chat')}<span id="chatNew"></span></button>
    <div id="notices"></div>
    <i id="hudEdges"></i>
    <button id="hudMenu" title="Menu and layout" aria-label="Menu and layout" aria-haspopup="dialog">${icon('menu')}</button>
    <dialog id="hudDialog" aria-labelledby="hudTitle">
      <header><h2 id="hudTitle">Island menu</h2><button aria-label="Close menu" id="hudClose">×</button></header>
      <section id="hudTools">
        <button id="chooseHud">${icon('settings')} Menu style <strong id="layoutName"></strong> ›</button>
        <div id="menuItems"></div>
      </section>
      <section id="layoutCards" hidden></section>
    </dialog>`;
  document.body.append(root);
  // One column for notices, so they never lie on top of each other. The toast comes last:
  // it can come and go without moving the bars you tap.
  $('notices').append($('stillHere'),$('watchBar'),$('lookBar'),$('toast'));
  const near=document.createElement('button');
  near.id='nearAction';near.type='button';near.hidden=true;
  $('bagBtn').innerHTML=icon('bagBtn')+' Bag';
  $('viewBtn').innerHTML=icon('camera');
  for(const sheet of document.querySelectorAll('.sheet')){
    const head=document.createElement('header');
    const title=sheet.querySelector(':scope > b')||document.createElement('b');
    if(!title.textContent)title.textContent=sheet.id==='viewSheet'?'Camera':'Actions';
    title.removeAttribute('style');
    const close=sheet.querySelector('#bagClose,#shopClose')||document.createElement('button');
    close.className='panelClose';
    close.setAttribute('aria-label','Close panel');
    close.textContent='×';
    if(!close.id)close.onclick=clearPanels;
    head.append(title,close);
    sheet.prepend(head);
    sheet.setAttribute('role','region');
    title.id ||= sheet.id+'Title';
    sheet.setAttribute('aria-labelledby',title.id);
  }
  // The chat is a round button that counts what you missed. New messages show for a moment, then fade (.fresh).
  // Open, it holds the history and takes the place of the tools: one row, never a stack.
  const fold=document.createElement('button');
  fold.id='chatHide';fold.type='button';fold.title='Hide the chat';fold.setAttribute('aria-label','Hide the chat');
  fold.innerHTML=icon('fold');
  $('sayForm').prepend(fold);
  let missed=0,fading;
  const showMissed=()=>{
    $('chatNew').textContent=missed?(missed>9?'9+':missed):'';
    $('chatShow').setAttribute('aria-label',missed?`Open the chat, ${missed} new`:'Open the chat');
  };
  const settle=slow=>{
    $('chat').classList.remove('fresh');
    $('chat').classList.toggle('faded',slow===true);
    for(const row of $('chat').children)row.seen=true;
  };
  function setChat(open){
    document.body.dataset.chat=open?'open':'closed';
    clearTimeout(fading);settle();
    if(open){missed=0;showMissed();$('chat').scrollTop=$('chat').scrollHeight}
    badge();placeOpen();measure();
  }
  fold.onclick=()=>{setChat(false);$('chatShow').focus({preventScroll:true})};
  // On a phone the keyboard would cover the history: only open it when you tap the message field.
  const openChat=()=>{setChat(true);(matchMedia('(hover:hover)').matches?$('sayIn'):fold).focus({preventScroll:true})};
  $('chatShow').onclick=openChat;
  $('chat').onclick=()=>{if(document.body.dataset.chat==='closed')openChat()};
  // Back to the island: a tap on it gives the tools their place again, unless you were writing.
  document.addEventListener('pointerdown',e=>{
    if(e.target.tagName==='CANVAS'&&document.body.dataset.chat==='open'&&!$('sayIn').value.trim())setChat(false);
  });
  new MutationObserver(list=>{
    if(document.body.dataset.chat!=='closed')return;
    const rows=list.flatMap(m=>[...m.addedNodes]).filter(n=>n.nodeType===1&&!n.seen&&!n.classList.contains('past'));
    if(!rows.length)return;
    for(const row of $('chat').children)row.classList.toggle('old',!!row.seen||row.classList.contains('past'));
    missed+=rows.filter(n=>!n.classList.contains('mine')).length;
    showMissed();
    $('chat').classList.add('fresh');
    clearTimeout(fading);fading=setTimeout(settle,8000,true);
  }).observe($('chat'),{childList:true});
  // Enter starts a message (main.js): unfold the chat first.
  window.addEventListener('keydown',e=>{
    if(e.key==='Enter'&&e.target===document.body&&document.body.dataset.chat==='closed'&&!document.querySelector('.join:not([hidden])'))setChat(true);
  },true);
  const dialog=$('hudDialog'),wheel=$('hudWheel'),cards=$('layoutCards'),menu=$('menuItems');
  let menuFrom=$('hudMenu');
  const wheelOpen=on=>{
    wheel.setAttribute('aria-expanded',String(on));
    root.classList.toggle('wheelOpen',on);
  };
  function choose(id){
    const layout=layouts.find(([k])=>k===id)||layouts[0];
    document.body.dataset.layout=layout[0];
    $('layoutName').textContent=layout[1];
    // the task stands beside the coins, wherever this style shows them
    if(layout[0]==='classic')$('coins').after(near);else $('hudBar').append(near);
    wheelOpen(false);
    update();
    badge();
    measure();
  }
  // Panels open next to the button that opened them.
  const openers={bagSheet:'bagBtn',actSheet:'actBtn',placeSheet:'placesBtn',friendSheet:'online',viewSheet:'viewBtn'};
  const seen=el=>el&&el.getClientRects().length>0;
  function openerOf(id){
    const own=openers[id];
    if(!own)return $('hudMenu');
    const inHud=root.querySelector(`#shortcuts [data-action="${own}"]`);
    return [$(own),inHud,inHud&&wheel,own==='online'&&$('resources')].find(seen)||$('hudMenu');
  }
  function place(box,button){
    const a=button.getBoundingClientRect(),w=box.offsetWidth,edges=$('hudEdges').getBoundingClientRect();
    const min=edges.left,max=edges.right-w;
    const mid=a.left+a.width/2,midY=a.top+a.height/2,short=innerHeight<=500;
    const beside=a.left<=min&&midY>innerHeight*.25&&midY<innerHeight*.75;
    box.dataset.side=beside?'beside':midY>innerHeight/2?'bottom':'top';
    let x=beside?a.right+10:mid-w/2;
    if(short&&!beside)x=mid<innerWidth/2?min:max;      // low screens: keep one half free
    x=Math.max(min,Math.min(x,max));
    box.style.setProperty('--x',x+'px');
    box.style.setProperty('--origin',Math.max(0,Math.min(w,mid-x))+'px');
    // on low screens notices use the free half beside the panel
    const before=x-min,after=max-x;
    document.body.style.setProperty('--free-left',(before>after?min:x+w+8)+'px');
    document.body.style.setProperty('--free-right',(before>after?innerWidth-x+8:innerWidth-max-w)+'px');
  }
  function placeOpen(){
    for(const s of document.querySelectorAll('.sheet:not([hidden])'))place(s,openerOf(s.id));
    if(dialog.open&&!dialog.classList.contains('picker'))place(dialog,menuFrom);
  }
  function measure(){
    const bar=$('hudBar').getBoundingClientRect(),menuX=$('hudMenu').getBoundingClientRect().left;
    if(bar.width)document.body.style.setProperty('--task',Math.max(90,Math.min(260,(bar.left>innerWidth/2?bar.left-12:menuX-bar.right)-16))+'px');
    const bars=[$('hudBar'),$('hudMenu'),...document.querySelectorAll('.hud,.status')].filter(seen).map(e=>e.getBoundingClientRect());
    const side=$('shortcuts').getBoundingClientRect(),dock=document.querySelector('.dock').getBoundingClientRect();
    const tall=side.height>side.width&&side.left<=1&&document.body.dataset.layout==='tabs';
    const tops=[dock.height&&dock.top,seen($('chatShow'))&&$('chatShow').getBoundingClientRect().top,!tall&&side.top>innerHeight/2&&side.top].filter(Boolean);
    clear={left:(tall?side.right:0)+8,right:innerWidth-8,
      top:Math.max(0,...bars.map(r=>r.bottom))+24,bottom:Math.min(innerHeight,...tops)-24};
  }
  function update(){
    countTo($('goldCount'),parseInt($('coins').textContent,10)||0);
    countTo($('logCount'),+($('wood').textContent.match(/\d+/)?.[0]||0));
    const stone=+($('wood').textContent.match(/quarry (\d+)/)?.[1]||0);      // from the first stone on
    $('stonePart').hidden=!stone;
    if(stone)countTo($('stoneCount'),stone);
    // the bar under the coins fills with your stamina; low, it turns red and beats
    const bar=$('staminaBar'),energy=$('stamina').textContent,full=energy.match(/\d+/)?.[0]||'';
    bar.hidden=!energy;
    bar.lastElementChild.textContent=full;
    bar.style.setProperty('--full',full||0);
    bar.classList.toggle('low',$('stamina').classList.contains('low'));
    const trees=$('trees').textContent.match(/\d+/)?.[0];
    $('treePart').hidden=!trees;
    if(trees)countTo($('treeCount'),+trees);
    $('resources').title=[$('coins'),$('stamina'),$('wood'),$('trees'),$('carry'),$('online')].filter(e=>e.textContent).map(e=>e.textContent).join(' · ');
    root.querySelector('[data-action="buildBtn"]').disabled=$('buildBtn').hidden;
    for(const b of root.querySelectorAll('#shortcuts button')){
      b.classList.toggle('current',$(b.dataset.action).getAttribute('aria-expanded')==='true');
    }
    const next=context(),was=near.dataset.task||'',now=next?[next.text,next.coins].join():'';
    if(now!==was){
      near.dataset.task=now;
      near.hidden=!next;
      if(next)near.innerHTML=(next.icon?icon(next.icon):'')+`<span>${next.text}</span>`+(next.coins?`<b>${icon('coin')}${next.coins}</b>`:'');
      if(next?.icon&&!calm.matches)near.animate([{opacity:0,scale:.7},{opacity:1,scale:1.12},{scale:1}],{duration:300,easing:'ease-out'});   // a new task, not just something nearby
    }
  }
  const obs=new MutationObserver(update);
  obs.observe(document.querySelector('.status'),{childList:true,subtree:true});
  for(const id of Object.keys(actions))obs.observe($(id),{attributes:true,attributeFilter:['hidden','aria-expanded']});
  // Netlify puts its own button (an iframe) over the bottom of the page: lift the bottom row above it when they would meet.
  // Opened, its card covers more: keep the room of the closed button then.
  const frames=new ResizeObserver(badge);
  function badge(){
    let lift=0;
    const row=[document.querySelector('.dock'),$('sayForm'),$('chatShow'),$('hudWheel'),$('shortcuts'),$('buildbar'),$('actBtn'),$('buildBtn')].filter(seen).map(e=>e.getBoundingClientRect())
      .filter(r=>r.top>innerHeight/2&&innerHeight-r.bottom-(parseFloat(document.body.style.getPropertyValue('--badge'))||0)<48);   // only what stands on the bottom edge
    for(const f of document.querySelectorAll('iframe')){
      const r=f.getBoundingClientRect();
      if(!r.width||getComputedStyle(f).visibility==='hidden'||r.bottom<innerHeight-60||r.top>=innerHeight)continue;
      if(r.height>110)return;
      if(row.some(p=>p.right>r.left-6&&p.left<r.right+6))lift=Math.max(lift,innerHeight-r.top);
    }
    const px=Math.round(lift)+'px';
    if(document.body.style.getPropertyValue('--badge')===px)return;
    document.body.style.setProperty('--badge',px);
    placeOpen();measure();
  }
  new MutationObserver(badge).observe($('buildbar'),{attributes:true,attributeFilter:['hidden']});
  const watchFrames=()=>{for(const f of document.querySelectorAll('iframe'))frames.observe(f);badge()};
  new MutationObserver(watchFrames).observe(document.documentElement,{childList:true});
  new MutationObserver(watchFrames).observe(document.body,{childList:true});
  const opened=new MutationObserver(list=>{if(list.some(m=>!m.target.hidden))placeOpen()});
  for(const s of document.querySelectorAll('.sheet'))opened.observe(s,{attributes:true,attributeFilter:['hidden']});
  window.addEventListener('resize',()=>{badge();placeOpen();measure()});
  const sizes=new ResizeObserver(measure);
  for(const e of [$('hudBar'),document.querySelector('.dock')])sizes.observe(e);
  // A phone keyboard either covers the bottom of the page (Safari) or makes the page lower (Chrome on iPhone).
  // While you type: the chat sits on the keyboard, the picture slides up (fitView), your villager stays in the free part.
  const view=window.visualViewport;
  let fullHeight=innerHeight,fullWidth=innerWidth;
  function keyboard(){
    if(innerWidth!==fullWidth){fullWidth=innerWidth;fullHeight=0}
    fullHeight=Math.max(fullHeight,innerHeight);
    const covered=view.scale>1.01?0:Math.max(0,innerHeight-view.height-view.offsetTop);
    const typing=document.activeElement===$('sayIn')&&(covered>80||fullHeight-innerHeight>150);
    const was=document.body.classList.contains('typing');
    document.body.classList.toggle('typing',typing);
    if(typing){
      document.body.style.setProperty('--keyboard',covered+'px');
      badge();
      const canvas=document.querySelector('body > canvas'),chatTop=document.querySelector('.dock').getBoundingClientRect().top;
      fitView({hidden:Math.max(0,Math.round(canvas.clientHeight-chatTop-view.offsetTop))});
    }else{
      fitView();
      if(was)badge();
    }
    if(scrollX||scrollY)scrollTo(0,0);          // iPhones scroll the page to the field and leave it there
  }
  if(view){
    for(const e of ['resize','scroll'])view.addEventListener(e,keyboard);
    for(const e of ['focus','blur'])$('sayIn').addEventListener(e,keyboard);
    for(const e of ['resize','scroll'])window.addEventListener(e,keyboard);
    new ResizeObserver(keyboard).observe(document.querySelector('.dock'));
  }
  document.addEventListener('touchstart',()=>{},{passive:true});   // iPhones only show the press effect with a touch listener
  let saved;
  try{saved=localStorage.getItem(key)}catch{}
  document.body.dataset.chat='closed';
  choose(saved);
  watchFrames();
  setInterval(badge,1000);          // it can slide in, or be hidden by its own menu
  setInterval(update,300);
  $('nearAction').onclick=()=>context()?.run();
  wheel.onclick=()=>{clearPanels();wheelOpen(!root.classList.contains('wheelOpen'))};
  function showMenu(picker=false){
    wheelOpen(false);
    clearPanels();
    $('hudTools').hidden=picker;
    cards.hidden=!picker;
    dialog.classList.toggle('picker',picker);
    $('hudTitle').textContent=picker?'Choose your menu':'Island menu';
    if(picker){
      cards.replaceChildren(...layouts.map(([id,name,desc])=>{
        const b=document.createElement('button');
        b.dataset.layoutId=id;
        b.setAttribute('aria-pressed',String(document.body.dataset.layout===id));
        b.innerHTML=(id==='classic'?'<div class="original">Together</div>':`<div class="art"><img alt="" src="./hud-${id}.webp"></div>`)+`<b>${name}</b><small>${desc}</small>`;
        return b;
      }));
    }else{
      const summary=document.createElement('small');
      summary.textContent=$('resources').title;
      menu.replaceChildren(summary);
      const groups=[
        ['Gameplay',actions],
        ['Social',{online:'Players & invite',meBtn:'My profile'}],
        ['Camera',{viewBtn:'Camera views',reset:'Find my villager',island:'Whole island',zoomPick:'Zoom · '+$('zoomPick').textContent,zoomIn:'Zoom in',zoomOut:'Zoom out'}],
        ['Preferences',{mood:'Light · '+$('mood').textContent,season:'Season · '+$('season').textContent,helpBtn:'How to play'}]
      ];
      for(const [name,items] of groups){
        const group=document.createElement('details'),heading=document.createElement('summary');
        group.open=name==='Gameplay';
        heading.textContent=name;
        const grid=document.createElement('div');
        for(const [id,label] of Object.entries(items)){
          const b=document.createElement('button');
          b.dataset.action=id;
          if(paths[id])b.innerHTML=icon(id);
          b.append(label);
          b.disabled=$(id).hidden;
          grid.append(b);
        }
        group.append(heading,grid);
        menu.append(group);
      }
        }
    dialog.scrollTop=0;
    if(!dialog.open)dialog.showModal();
    placeOpen();
    if(picker)cards.querySelector('[aria-pressed="true"]').focus({preventScroll:true});
  }
  for(const id of ['hudMenu','resources'])$(id).onclick=()=>{menuFrom=$(id);showMenu()};
  $('chooseHud').onclick=()=>showMenu(true);
  $('hudClose').onclick=()=>dialog.close();
  dialog.addEventListener('click',e=>{
    if(e.target!==dialog)return;
    const r=dialog.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
  });
  root.addEventListener('click',e=>{
    const b=e.target.closest('button');
    if(!b)return;
    const {action,layoutId}=b.dataset;
    if(layoutId){
      choose(layoutId);
      try{localStorage.setItem(key,layoutId)}catch{}
      dialog.close();
    }
    if(action){
      const target=$(action),wasOpen=target.getAttribute('aria-expanded')==='true';
      dialog.close();wheelOpen(false);clearPanels();
      if(!wasOpen)target.click();
    }
  });
  document.addEventListener('pointerdown',e=>{if(!root.contains(e.target))wheelOpen(false)},true);
  window.addEventListener('keydown',e=>{
    if(!dialog.open && e.key==='Escape' && document.querySelector('.sheet:not([hidden])')){clearPanels();return}
    if(dialog.open){e.stopImmediatePropagation();return}
    if(e.key==='Escape'&&document.body.dataset.chat==='open'&&document.querySelector('.dock').contains(e.target)){setChat(false);$('chatShow').focus({preventScroll:true});e.stopImmediatePropagation();return}
    if(e.key==='Escape'&&root.classList.contains('wheelOpen')){wheelOpen(false);e.stopImmediatePropagation()}
  },true);
}
