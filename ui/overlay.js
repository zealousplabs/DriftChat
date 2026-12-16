const {listen,emitTo}=window.__TAURI__.event;
const win=window.__TAURI__.window.getCurrentWindow();
const feed=$('feed');
let s,items=[],expiry;
$('move').onmousedown=e=>{if(!e.button)win.startDragging()};
$('resize').onmousedown=e=>{if(!e.button)win.startResizeDragging('SouthEast')};
function prune(){
 clearTimeout(expiry);
 if(!s.life)return;
 const now=performance.now();
 while(items.length&&now-items[0].born>=s.life*1000)items.shift().node.remove();
 ensureHeader();
 if(items.length)expiry=setTimeout(prune,Math.max(10,items[0].born+s.life*1000-now));
}
function animate(item){
 if(!s.life||s.eco)return;
 const fade=Math.min(800,s.life*500);
 item.node.animate([{opacity:s.alpha/100},{opacity:0}],{duration:fade,
 delay:item.born+s.life*1000-performance.now()-fade,fill:'forwards'});
}
function ensureHeader(){
 const first=items[0];
 if(first?.group){
  const full=row(first.m,s);first.node.replaceWith(full);
  first.node=full;first.group=false;animate(first);
 }
}
function add(m,born=performance.now(),fresh=true){
 if(muted(m,s))return;
 const prev=items.at(-1);
 const same=prev&&m.id!=null&&prev.m.id===m.id&&prev.m.channel===m.channel&&born-prev.born<20000;
 if(fresh&&s.collapse&&same&&m.text===prev.m.text&&!m.reply&&!m.image&&!prev.m.reply&&!prev.m.image&&born-prev.born<5000){
  m.count=(prev.m.count||1)+1;items.pop().node.remove();
 }
 const group=!!(s.group&&same&&items.at(-1)===prev&&!m.reply&&!m.ping);
 const item={m,born,group,node:row(m,s,group)};
 items.push(item);feed.append(item.node);
 if(items.length>(s.eco?16:40))items.shift().node.remove();
 animate(item);
 return item;
}
function clear(){clearTimeout(expiry);feed.replaceChildren();items=[]}
async function init(){
 await listen('control',({payload:p})=>{
  if(p.clear)clear();
  if(p.near!==undefined)feed.style.visibility=p.near?'hidden':'';
  if(p.settings){
    s=p.settings;
    document.documentElement.style.setProperty('--accent',accent(s));
    document.body.classList.toggle('editing',!s.locked);
    $('move').hidden=$('resize').hidden=s.locked;
    $('move').textContent=T('Drag to move',s.lang);
    $('resize').textContent=T('Resize',s.lang)+' ◢';
    paint(feed,s);
    const old=items;clear();for(const item of old)add(item.m,item.born,false);prune();
  }
  if(p.batch&&s){
   const added=p.batch.map(m=>add(m)).filter(x=>x&&x.node.isConnected);
   ensureHeader();
   if(added.length&&s.motion&&!s.eco){
    const offset=added.reduce((n,x)=>n+x.node.offsetHeight+s.gap,0);
    for(const item of items){
      item.node.getAnimations().filter(a=>a.id==='rise').forEach(a=>a.cancel());
      item.node.animate([{transform:'translateY('+Math.min(offset,160)+'px)'},{transform:'translateY(0)'}],
      {duration:added.length>1?s.speed/2:s.speed,easing:'ease-out',id:'rise'});
    }
   }
   prune();
  }
 });
 await emitTo('main','ready',true);
}
init();
