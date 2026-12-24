'use strict';
const studioDefaults={clock:0,emoji:true,highlight:true,replies:true,group:true,collapse:true,noBots:false,
 media:false,discordGIFs:true,externalGIFs:false,autoWidth:false,closeTray:true,role:false,users:'',keywords:'',alpha:100,avatarScale:100,gap:5,thumb:92,speed:170,
 family:'',custom:'',bubbles:false,eco:false,near:false,detect:false};
const themeKeys=['alpha','avatarScale','gap','thumb','speed','family','custom','bubbles','clock','role'];
const limits={alpha:[15,100],avatarScale:[70,160],gap:[0,24],thumb:[48,240],speed:[50,600],size:[12,42],opacity:[0,100],life:[0,90],tint:[0,4],clock:[0,2],color:[0,2],font:[0,5]};
const pins=new Map();
let paused=false,near=false,lastGame='',checkingGame=false,checkingPointer=false;
let rules=[];
function page(id){
 for(const section of ['home','prefs','more','gaming','legal'])$(section).hidden=id!==section;
 $('tabs').hidden=id==='home';
 for(const [tab,target] of Object.entries({basicTab:'prefs',moreTab:'more',gameTab:'gaming',legalTab:'legal'})){
  $(tab).setAttribute('aria-pressed',target===id);
 }
 if(id==='legal')showDocument(false);
 if(id==='gaming')gamingUI();
 buttons();window.scrollTo(0,0);
}
function subscribeRooms(channel){
 invoke('subscribe',{guild:guild.value,channel,extra:[...pins.keys()]}).catch(()=>report('Channel unavailable'));
}
function roomTitle(){return (guild.selectedOptions[0]?.text||'')+' · '+(room.selectedOptions[0]?.text||'')}
function renderPins(){
 $('pin').disabled=!room.value||state!=='Listening'||pins.has(room.value)||pins.size>=3;
 caption('pin','Pin channel');
 $('pins').hidden=!pins.size;
 $('pins').replaceChildren(...[...pins].map(([id,title])=>{
  const b=document.createElement('button');b.textContent=title+' ×';b.title=t('Unpin')+' · '+title;
  b.onclick=()=>{pins.delete(id);wipe();subscribeRooms(room.value);renderPins()};return b;
 }));
}
function createStudioControls(){
 for(const [id,key,area] of [
 ['emoji','Custom emoji','reading'],['replies','Reply previews','reading'],['highlight','Highlight mentions','reading'],
 ['role','Role colors','reading'],['group','Group messages','reading'],['media','Media previews','reading'],['discordGIFs','Discord GIFs','reading'],['externalGIFs','Link GIFs','reading'],
 ['collapse','Collapse repeats','filtering'],['noBots','Hide bots','filtering'],['bubbles','Bubbles','customize'],
 ['eco','Performance mode','play'],['near','Proximity','play']]){
  const label=document.createElement('label');
  label.innerHTML='<span data-t="'+key+'"></span><input type="checkbox" id="'+id+'">';
  $(area).append(label);
  if(id==='externalGIFs'){const hint=document.createElement('small');hint.dataset.t='Link warning';$(area).append(hint)}
 }
 for(const [id,key] of Object.entries({alpha:'Text opacity',avatarScale:'Avatar size',gap:'Spacing',thumb:'Media size',speed:'Motion duration'})){
  const [a,b]=limits[id],label=document.createElement('label');
  label.innerHTML='<span data-t="'+key+'"></span><output id="'+id+'Out"></output><input id="'+id+'" type="range" min="'+a+'" max="'+b+'">';
  $('customize').append(label);
  $(id).oninput=()=>{s[id]=+$(id).value;render()};
 }
}
function studioRender(){
 for(const id of ['alpha','avatarScale','gap','thumb','speed']){
  $(id).value=s[id];$(id+'Out').textContent=s[id]+(id==='speed'?' ms':['alpha','avatarScale'].includes(id)?'%':' px');
 }
 $('clock').selectedIndex=s.clock;
 for(const id of ['users','keywords','family'])$(id).value=s[id];
 $('custom').value=$('hex').value=accent(s);
 if(!s.near||!s.locked||s.eco)showNear(false);
 if(!$('gaming').hidden)gamingUI();
}
function themeData(){
 return Object.fromEntries(appearance.filter(k=>k!=='avatars').map(k=>[k,s[k]]));
}
function applyTheme(text){
 if(text.length>4096)throw Error();
 const data=JSON.parse(text),safe={};
 if(!data||typeof data!=='object'||Array.isArray(data))throw Error();
 for(const [k,v] of Object.entries(data)){
  if(!Object.hasOwn(themeData(),k)||typeof v!==typeof defaults[k])throw Error();
  if(typeof v==='number'&&(!Number.isInteger(v)||v<limits[k][0]||v>limits[k][1]))throw Error();
  if(k==='family'&&!/^[\p{L}\p{N} _-]{0,48}$/u.test(v))throw Error();
  if(k==='custom'&&v!==''&&!/^#[a-f0-9]{6}$/i.test(v))throw Error();
  safe[k]=v;
 }
 if(!Object.keys(safe).length)throw Error();
 Object.assign(s,safe);
 if(safe.size!==undefined)widen();
 for(const [k,v] of Object.entries(safe))if(typeof v==='boolean')$(k).checked=v;
 $('font').selectedIndex=s.font;$('color').selectedIndex=s.color;render();
}
function gamingUI(){
 const current=$('matchProfile').value;
 $('matchProfile').replaceChildren(new Option(t('Load profile'),''),...profiles.map(p=>new Option(p.name,p.name)));
 $('matchProfile').value=current||selected;
 $('matchProfile').setAttribute('aria-label',t('Profiles'));
 $('deck').replaceChildren(...actions.map((key,i)=>{
  const line=document.createElement('div');line.className='line';
  segment(line,'span',t(key),'');segment(line,'kbd',keyButtons[i].textContent,'');return line;
 }));
 $('rules').replaceChildren(...rules.map(([game,name])=>{
  const line=document.createElement('div');line.className='line';
  segment(line,'span',game+' → '+name,'');
  const b=segment(line,'button','×','');b.title=t('Delete');
  b.onclick=()=>{rules=rules.filter(([g])=>g!==game);persistRules()};return line;
 }));
}
function persistRules(){
 lastGame='';localStorage.setItem('rules',JSON.stringify(rules));gamingUI();
}
function removeProfileRules(name){rules=rules.filter(([,profile])=>profile!==name);persistRules()}
async function checkGame(){
 if(!s.detect||!rules.length||checkingGame)return;
 checkingGame=true;
 try{
  const name=(await invoke('game_name')||'').toLowerCase();
  if(!s.detect||lastGame===name)return;
  lastGame=name;
  const match=rules.find(([g])=>g===name);
  if(match)await loadProfile(match[1]);
 }catch{lastGame=''}finally{checkingGame=false}
}
function showNear(value){
 if(near!==value){near=value;control({near})}
}
async function checkPointer(){
 if(checkingPointer)return;
 if(!visible||!s.near||!s.locked||s.eco){showNear(false);return}
 checkingPointer=true;
 try{const close=await invoke('cursor_near');showNear(visible&&s.near&&s.locked&&!s.eco&&close)}
 catch{showNear(false)}finally{checkingPointer=false}
}
async function showDocument(terms){
 $('document').textContent=await invoke('documents',{terms});
 $('document').scrollTop=0;
}
function initStudio(){
 rules=readList('rules');
 for(const [id,target] of Object.entries({basicTab:'prefs',moreTab:'more',gameTab:'gaming',legalTab:'legal'}))$(id).onclick=()=>page(target);
 $('pin').onclick=()=>{
  if(!room.value||state!=='Listening'||pins.size>=3)return;
  pins.set(room.value,roomTitle());renderPins();wipe();subscribeRooms(room.value);
 };
 $('privacy').onclick=()=>showDocument(false);$('terms').onclick=()=>showDocument(true);
 $('erase').onclick=()=>{
  if(!$('erase').dataset.confirm){$('erase').dataset.confirm='yes';$('erase').textContent=t('Confirm erase');return}
  if(demo)test();end();localStorage.clear();window.location.reload();
 };
 $('erase').onblur=()=>{delete $('erase').dataset.confirm;$('erase').textContent=t('Erase')};
 $('hex').onchange=()=>{
  const value=$('hex').value.trim();
  if(/^#[a-f0-9]{6}$/i.test(value)){s.custom=value;render()}else $('hex').value=accent(s);
 };
 $('clock').onchange=()=>{s.clock=$('clock').selectedIndex;render()};
 for(const key of ['keywords','users','family','custom'])$(key).onchange=()=>{
   s[key]=$(key).value.trim();if(key==='family'&&!/^[\p{L}\p{N} _-]{0,48}$/u.test(s.family))s.family='';
   render();
 };
 $('export').onclick=()=>{$('theme').value=JSON.stringify(themeData());$('theme').select()};
 $('import').onclick=()=>{
  try{applyTheme($('theme').value);$('themeInfo').textContent=t('Applied')}
  catch{$('themeInfo').textContent=t('Invalid theme')}
 };
 $('bindGame').onclick=()=>{
  const game=$('game').value.trim().toLowerCase(),name=$('matchProfile').value;
  if(!game||!name){report('Game help');return}
  rules=rules.filter(([g])=>g!==game).concat([[game,name]]);persistRules();$('game').value='';
 };
 async function refresh(){
  const old=$('screen').value;
  const screens=await invoke('monitors').catch(()=>[]);
  $('screen').replaceChildren(new Option(t('Current screen'),''),...screens.map((n,i)=>new Option(n,String(i+1))));
  $('screen').setAttribute('aria-label',t('Position'));
  if(old&&Number(old)<=screens.length)$('screen').value=old;
 }
 refresh();$('screen').onchange=()=>layout(2).catch(()=>report('Layout error'));
 $('language').addEventListener?.('change',refresh);
 setInterval(checkGame,2500);setInterval(checkPointer,180);
}
