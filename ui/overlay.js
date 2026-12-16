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
 if(items.length)expiry=setTimeout(prune,Math.max(10,items[0].born+s.life*1000-now));
}
function add(m,born=performance.now()){
 const node=row(m,s);
 items.push({m,born,node});feed.append(node);
 if(items.length>40)items.shift().node.remove();
 if(s.life)node.animate([{opacity:1},{opacity:0}],{duration:Math.min(800,s.life*500),
 delay:born+s.life*1000-performance.now()-Math.min(800,s.life*500),fill:'forwards'});
}
function clear(){clearTimeout(expiry);feed.replaceChildren();items=[]}
async function init(){
 await listen('control',({payload:p})=>{
  if(p.clear)clear();
  if(p.settings){
    s=p.settings;
    document.documentElement.style.setProperty('--accent',accents[s.tint]);
    document.body.classList.toggle('editing',!s.locked);
    $('move').hidden=$('resize').hidden=s.locked;
    $('move').textContent=T('Drag to move',s.lang);
    $('resize').textContent=T('Resize',s.lang)+' ◢';
    paint(feed,s);
    const old=items;clear();for(const item of old)add(item.m,item.born);prune();
  }
  if(p.batch&&s){
   for(const m of p.batch)add(m);
   if(s.motion){
    const offset=items.slice(-p.batch.length).reduce((n,x)=>n+x.node.offsetHeight+5,0);
    for(const item of items){
      item.node.getAnimations().filter(a=>a.id==='rise').forEach(a=>a.cancel());
      item.node.animate([{transform:'translateY('+Math.min(offset,160)+'px)'},{transform:'translateY(0)'}],
      {duration:p.batch.length>1?85:170,easing:'ease-out',id:'rise'});
    }
   }
   prune();
  }
 });
 await emitTo('main','ready',true);
}
init();
