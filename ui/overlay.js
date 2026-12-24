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
  first.node=full;first.group=false;animate(first);loadGif(first);
 }
}
function add(m,born=performance.now(),fresh=true){
 if(muted(m,s))return;
 const prev=items.at(-1);
 const same=prev&&m.id!=null&&prev.m.id===m.id&&prev.m.channel===m.channel&&born-prev.born<20000;
 if(fresh&&!m.gif&&s.collapse&&same&&m.text===prev.m.text&&!m.reply&&!m.image&&!prev.m.reply&&!prev.m.image&&born-prev.born<5000){
  m.count=(prev.m.count||1)+1;items.pop().node.remove();
 }
 const group=!!(s.group&&same&&items.at(-1)===prev&&!m.reply&&!m.ping);
 const item={m,born,group,node:row(m,s,group)};
 items.push(item);feed.append(item.node);loadGif(item);
 if(items.length>(s.eco?16:40))items.shift().node.remove();
 animate(item);
 return item;
}
function clear(){clearTimeout(expiry);feed.replaceChildren();items=[]}
async function init(){
 await listen('control',({payload:p})=>{
  if(p.clear){previews.clear();clear()}
  if(p.gifUpdate&&s){
   const d=p.gifUpdate,item=items.find(i=>i.m.mid===d.mid&&i.m.channel===d.channel);
   if(item&&item.m.gif!==d.gif&&!item.m.text.includes('||')){
    item.m.gif=d.gif;item.node.querySelector('.gifPreview')?.remove();
    item.node.querySelector('.body').hidden=false;loadGif(item);
   }
  }
  if(p.near!==undefined)feed.style.visibility=p.near?'hidden':'';
  if(p.settings){
    if(p.settings.eco||s?.discordGIFs!==p.settings.discordGIFs||s?.externalGIFs!==p.settings.externalGIFs)previews.clear();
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


// Coalesce redraws and late Discord embeds. Keep only four recent previews in memory.
const previews=new Map();
function allowedGIF(src){
 const discord=/^https:\/\/(?:cdn\.discordapp\.com|(?:media|images-ext-[0-9]+)\.discordapp\.net)\//i.test(src);
 return !s.eco&&(discord?s.discordGIFs:s.externalGIFs);
}
function loadGif(item){
 const {m,node}=item,src=m.gif;
 if(!src||!allowedGIF(src)||m.text?.includes('||')||muted(m,s)||!node.isConnected)return;
 const current=()=>item.node===node&&node.isConnected&&src===m.gif&&allowedGIF(src);
 let pending=previews.get(src);
 if(!pending){
   pending=window.__TAURI__.core.invoke('gif_preview',{source:src,allowDiscord:!!s.discordGIFs,allowExternal:!!s.externalGIFs}).catch(()=>null);
   if(previews.size>=4)previews.delete(previews.keys().next().value);
   previews.set(src,pending);
 }
 pending.then(data=>{
   if(!data&&previews.get(src)===pending)previews.delete(src);
   if(!current()||!data)return;
   const video=data.startsWith('data:video/mp4;');
   const el=document.createElement(video?'video':'img');
   if(video){el.muted=true;el.loop=true;el.playsInline=true;el.autoplay=true}
   el.className='attachment gifPreview';el.style.maxHeight=s.thumb+'px';
   const fallback=()=>{el.remove();if(previews.get(src)===pending)previews.delete(src);if(current())node.querySelector('.body').hidden=false};
   el.onerror=fallback;
   el[video?'onplaying':'onload']=()=>{
     if(!current()){el.remove();return}
     if(/^https:\/\/\S+$/.test(m.text)||m.text==='[media]')node.querySelector('.body').hidden=true;
   };
   node.append(el);el.src=data;
   if(video)el.play().catch(fallback);
 });
}
init();
