'use strict';
const {invoke}=window.__TAURI__.core;
const {listen,emitTo}=window.__TAURI__.event;
const widen=()=>{if(s.autoWidth)invoke('fit_width',{size:s.size}).catch(()=>report('Layout error'))};
const defaults={...studioDefaults,lang:0,dark:true,tint:0,size:19,opacity:0,life:18,font:0,color:0,
 names:true,avatars:true,initials:false,outline:true,shadow:true,motion:true,auto:true,remember:false};
const s={...defaults,...JSON.parse(localStorage.getItem('settings')||'{}'),locked:true};
let state='Offline', visible=false, active=false, demo=null, generation=0, retry=null,
 attempts=0,account='',restore=null,keepHidden=false,queue=[],flush=null;
const t=key=>T(key,s.lang);
const choices=['Orange','Mint','Violet','Blue','Rose'];
const samples=['Did you see that?!','One more round?','That was close!','Great game','Replay please','We did it!'];
const sample=i=>({name:['Nova','Salem','Pixel','Rook','Juno','Mochi'][i],text:t(samples[i]),id:i,ping:i===1,reply:i===2?{name:'Nova',text:t(samples[0])}:null});
const guild=$('guild'),room=$('room');
const control=payload=>emitTo('overlay','control',payload);
function status(key,reason=''){
 state=key;$('status').textContent=t(key);
 $('error').hidden=!reason;$('error').textContent=reason;
 buttons();
}
function buttons(){
 $('settings').textContent=($('home').hidden?'‹ ':'⚙ ')+t($('home').hidden?'Back':'Settings');
 $('connect').textContent=t(active||retry?'Disconnect':'Connect to Discord');
 $('demo').textContent=(demo?'■ ':'▷ ')+t(demo?'Stop demo':'Try demo');
 $('demo').disabled=active||!!retry;
 $('status').textContent=paused?t('Paused'):t(state);
 $('toggle').textContent=t(visible?'Hide overlay':'Show overlay');
 renderKeys();renderFavorites();renderPins();
}
function empty(el,items=[]){
 el.replaceChildren(new Option('', ''),...items.map(([id,name])=>new Option((el===room?'# ':'')+name,id)));
 el.selectedIndex=0;el.disabled=!items.length;
 hints();
}
function hints(){
 for(const el of [guild,room]){
 const hint=t(el===guild?'Choose a server':'Choose a channel');
 if(el.options.length)el.options[0].text=hint;
 el.setAttribute('aria-label',hint);
 }
}
function render(){
 drawLogo();renderExtras();studioRender();
 document.documentElement.lang=['en','ar','es','fr'][s.lang];
 document.documentElement.dir=s.lang===1?'rtl':'ltr';
 document.documentElement.classList.toggle('light',!s.dark);
 document.documentElement.style.setProperty('--accent',accent(s));
 document.documentElement.style.setProperty('--ink',s.dark?accent(s):['#b63f00','#007356','#6634bd','#075eab','#b12259'][s.tint]);
 document.querySelectorAll('[data-t]').forEach(n=>n.textContent=t(n.dataset.t));
 $('status').textContent=t(state);buttons();hints();
 [...$('colors').children].forEach((b,n)=>{
   b.title=t(choices[n]);b.setAttribute('aria-label',b.title);
   b.setAttribute('aria-pressed',!s.custom&&n===s.tint);b.textContent=!s.custom&&n===s.tint?'✓':'';
 });
 for(const el of document.querySelectorAll('.chat')){
   paint(el,s);el.replaceChildren(...[0,1,2].map(i=>row(sample(i),s)));
 }
 for(const [k,u] of [['size','px'],['opacity','%'],['life','s']]){
   $(k).value=s[k];$(k+'Val').textContent=k==='life'&&!s[k]?t('Never'):s[k]+' '+t(u);
 }
 control({settings:s});
 localStorage.setItem('settings',JSON.stringify(s));
}
function wipe(){
 clearTimeout(flush);flush=null;queue=[];control({clear:true});
}
function enqueue(m){
 if(!visible||paused||muted(m,s))return;
 m.at=Date.now();
 if(queue.length===60)queue.shift();
 queue.push(m);
 if(!flush)flush=setTimeout(()=>{flush=null;control({batch:queue.splice(-40)});queue=[]},35);
}
function display(show,reset=false){
 visible=show;
 if(!show)paused=false;
 if(!show)wipe();
 buttons();control({settings:s});
 invoke('overlay',{visible,locked:s.locked,restore:reset}).then(()=>{if(show||reset)widen()}).catch(e=>status('Connection error',String(e)));
}
function test(){
 if(demo){clearInterval(demo);demo=null;display(false);status('Offline');return}
 wipe();display(true);let i=0;const send=()=>enqueue(sample(i++%samples.length));
 send();demo=setInterval(send,1350);status('Demo');
}
function begin(again=false){
 if(demo)test();
 if(!again){attempts=0;keepHidden=false}
 retry=null;active=true;status('Connecting…');
 invoke('session',{enabled:true,generation:++generation}).catch(e=>end(String(e)));
}
function end(reason=''){
 if(retry)clearTimeout(retry);
 pins.clear();paused=false;retry=null;active=false;account='';restore=null;empty(guild);empty(room);wipe();
 invoke('session',{enabled:false,generation:++generation});
 if(s.auto&&attempts<5&&(reason==='lost'||(attempts&&reason==='missing'))){
   keepHidden=!visible;retry=setTimeout(()=>begin(true),Math.min(30000,1000*2**(++attempts)));
   status('Reconnecting…');return;
 }
 display(false);status(reason?'Connection error':'Offline',reason==='missing'?t('Open Discord desktop and try again.'):reason);
}
function chooseGuild(){
 wipe();empty(room);
 subscribeRooms('');
 status(guild.value?'Loading text channels…':'Connected');
}
function chooseRoom(){
 wipe();subscribeRooms(room.value);
 if(room.value){status('Subscribing to channel…');if(!keepHidden)display(true)}
 else status('Connected');
 keepHidden=false;
}
function remember(){
 if(account&&s.remember&&room.value&&state==='Listening')
 localStorage.setItem('room:'+account,JSON.stringify([guild.value,room.value]));
}
function rpcEvent({payload:p}){
 if(p.generation!==generation||!active)return;
 const d=p.data;
 switch(d.kind){
 case 'consent':status('Waiting for approval in Discord…');break;
 case 'verifying':status('Verifying access…');break;
 case 'servers':
   account=d.account||'';empty(guild,d.items);status(d.items.length?'Connected':'No servers found');
   restore=account&&s.remember&&JSON.parse(localStorage.getItem('room:'+account)||'null');
   if(restore&&d.items.some(x=>x[0]===restore[0])){guild.value=restore[0];chooseGuild()}break;
 case 'rooms':
   if(d.guild!==guild.value)return;
   empty(room,d.items);status(d.items.length?'Connected':'No channels found');
   if(restore&&restore[0]===d.guild){
     if(d.items.some(x=>x[0]===restore[1])){room.value=restore[1];chooseRoom()}
     else status('Connected',t('Channel unavailable'));
   }
   restore=null;break;
 case 'live':
   if(room.value===d.channel){attempts=0;status('Listening');remember()}break;
 case 'gifUpdate':{
   if(!visible||paused||!s.linkGIFs||s.eco||!d.mid||!(d.channel===room.value||pins.has(d.channel)))break;
   const pending=queue.find(x=>x.mid===d.mid&&x.channel===d.channel);
   if(pending){if(!pending.text.includes('||'))pending.gif=d.gif}else control({gifUpdate:d});
   break;
 }
 case 'message':
   if(d.channel===room.value||pins.has(d.channel)){
     d.self=account;d.ping=!!account&&(d.mentions?.includes(account)||d.text.includes('<@'+account+'>')||d.text.includes('<@!'+account+'>'));
     if(pins.size)d.label=pins.get(d.channel)||roomTitle();
     enqueue(d);
   }
   break;
 case 'error':end(d.reason);break;
 }
}
function shortcut(k){
 if(k===4){keepHidden=true;display(false);return}
 if(k===5){if(visible){paused=!paused;buttons()}return}
 if(k===6){wipe();return}
 if(k===7){if(profiles.length)loadProfile(profiles[(profiles.findIndex(p=>p.name===selected)+1)%profiles.length].name);return}
 if(k===0){keepHidden=visible;display(!visible)}
 if(k===1)$('locked').click();
 if(k===2||k===3){s.opacity=Math.min(100,Math.max(0,s.opacity+(k===2?5:-5)));render()}
}
for(const [k,title,min,max] of [['size','Text size',12,42],['opacity','Background',0,100],['life','Fade after',0,90]]){
 const div=document.createElement('div');
 div.innerHTML='<label for="'+k+'"><span data-t="'+title+'"></span><output id="'+k+'Val"></output></label><input type="range" id="'+k+'" min="'+min+'" max="'+max+'">';
 $('sliders').append(div);$(k).oninput=()=>{s[k]=+$(k).value;if(k==='size')widen();render()};
}
for(const [k,title] of Object.entries({auto:'Auto reconnect',remember:'Remember channel',names:'Color usernames',avatars:'Profile pictures',initials:'Message initials',outline:'Text outline',shadow:'Shadow',motion:'Smooth scrolling'})){
 const l=document.createElement('label');
 l.innerHTML='<span data-t="'+title+'"></span><input type="checkbox" id="'+k+'">';
 $(['auto','remember'].includes(k)?'connection':'style').append(l);
}
createStudioControls();
for(const input of document.querySelectorAll('[type=checkbox]')){
 const k=input.id;if(['startup','daily','privateFeed'].includes(k))continue;input.checked=s[k];
 input.onchange=()=>{
  s[k]=input.checked;
  if(k==='autoWidth')widen();
  if(k==='closeTray')invoke('close_mode',{enabled:s.closeTray});
  if(k==='avatars')$('initials').disabled=s.avatars;
  if(k==='remember'){
   if(!s.remember){restore=null;Object.keys(localStorage).filter(k=>k.startsWith('room:')).forEach(k=>localStorage.removeItem(k))}
   else remember();
  }
  if(k==='auto'&&!s.auto&&retry)end();
  if(k==='detect')lastGame='';
  if(k==='locked')display(visible);
  render();
 };
}
for(const k of ['language','font','color']){
 const key=k==='language'?'lang':k;$(k).selectedIndex=s[key];
 $(k).onchange=()=>{s[key]=$(k).selectedIndex;render()};
}
accents.forEach((color,i)=>{
 const b=document.createElement('button');b.style.background=color;b.onclick=()=>{s.custom="";s.tint=i;render()};$('colors').append(b);
});
$('settings').onclick=()=>page($('home').hidden?'home':'prefs');
$('demo').onclick=test;
$('reset').onclick=()=>display(visible,true);
$('toggle').onclick=()=>display(!visible);
$('connect').onclick=()=>active||retry?end():begin();
guild.onchange=()=>{restore=null;keepHidden=false;chooseGuild()};
room.onchange=()=>{keepHidden=false;chooseRoom()};
for(const destination of ['website','support','releases']){
 $(destination).onclick=()=>invoke('open_link',{destination}).catch(()=>{
   $('error').hidden=false;$('error').textContent=t('Link error');
 });
}
const logo=new Image(),canvas=$('brand'),ctx=canvas.getContext('2d');
let drawn=-1;
function drawLogo(){
 if(!logo.complete||!logo.naturalWidth||drawn===accent(s))return;
 ctx.drawImage(logo,0,0,256,256);
 drawn=accent(s);
 if(!s.tint&&!s.custom)return;
 const pixels=ctx.getImageData(0,0,256,256),data=pixels.data;
 const rgb=accent(s).slice(1).match(/../g).map(x=>parseInt(x,16));
 for(let i=0;i<data.length;i+=4){
   const a=Math.min(1,Math.max(0,(data[i]-data[i+2])/222));
   if(a>0)for(let c=0;c<3;c++)data[i+c]=8+(rgb[c]-8)*a;
 }
 ctx.putImageData(pixels,0,0);
}
logo.onload=drawLogo;logo.src='logo.png';

const standard=['Ctrl+Alt+KeyO','Ctrl+Alt+KeyL','Ctrl+Alt+ArrowUp','Ctrl+Alt+ArrowDown','Ctrl+Alt+KeyH','Ctrl+Alt+KeyP','Ctrl+Alt+KeyC','Ctrl+Alt+KeyN'];
const actions=['Toggle overlay','Toggle click through','Increase opacity','Decrease opacity','Privacy hide','Pause chat','Clear chat','Next profile'];
const supported=/^(Key[A-Z]|Digit[0-9]|Arrow(Up|Down|Left|Right)|F([1-9]|1[0-9]|2[0-4])|Space|Home|End|PageUp|PageDown|Insert)$/;
let bindings=standard.slice(),registered=[],recording=-1,updating=false,notice='';
try{
 const saved=JSON.parse(localStorage.getItem('shortcuts'));
 if(Array.isArray(saved)&&[4,8].includes(saved.length)&&saved.every(x=>typeof x==='string'&&x.length<=48&&(!x||supported.test(x.split('+').pop()))))bindings=saved.concat(standard.slice(saved.length).map(k=>saved.includes(k)?'':k));
}catch{}
const keyButtons=actions.map((action,i)=>{
 const line=document.createElement('div'),label=document.createElement('span'),btn=document.createElement('button');
 line.className='line';label.dataset.t=action;
 btn.onclick=()=>{if(!updating){recording=recording===i?-1:i;notice='';renderKeys()}};
 btn.onblur=()=>{if(recording===i){recording=-1;notice='';renderKeys()}};
 line.append(label,btn);$('bindings').append(line);return btn;
});
function renderKeys(){
 const local=[];
 keyButtons.forEach((btn,i)=>{
  const fallback=!!bindings[i]&&!registered[i];
  if(fallback)local.push(t(actions[i]));
  btn.disabled=updating;
  btn.setAttribute('aria-pressed',recording===i);
  btn.classList.toggle('local',fallback);
  btn.textContent=recording===i?t('Press keys…'):bindings[i].replace(/Key(?=[A-Z])|Digit/g,'').replace('ArrowUp','↑').replace('ArrowDown','↓').replaceAll('+',' + ')||t('Off');
  btn.setAttribute('aria-label',t(actions[i])+' · '+btn.textContent);
 });
 $('restoreKeys').disabled=updating;
 $('global').textContent=notice?t(notice):recording>=0?t('Recording help'):local.length?t('In-app shortcuts only')+' · '+local.join(', '):t('Shortcut help');
}
async function registerKeys(){
 updating=true;recording=-1;notice='';renderKeys();
 try{registered=await invoke('global_keys',{bindings})}
 catch{registered=[]}
 updating=false;localStorage.setItem('shortcuts',JSON.stringify(bindings));renderKeys();
}
$('restoreKeys').onclick=()=>{bindings=standard.slice();registerKeys()};
document.onkeydown=e=>{
 if(updating)return;
 const combo=[e.ctrlKey&&'Ctrl',e.altKey&&'Alt',e.shiftKey&&'Shift',e.code].filter(Boolean).join('+');
 if(recording>=0){
  e.preventDefault();
  if(e.repeat||/^(Control|Shift|Alt|Meta)/.test(e.code))return;
  if(e.code==='Escape'){recording=-1;notice='';renderKeys();return}
  const clear=['Delete','Backspace'].includes(e.code);
  if(!clear&&(e.metaKey||!supported.test(e.code)||!(e.ctrlKey||e.altKey||/^F\d+$/.test(e.code)))){
   notice='Recording help';renderKeys();return;
  }
  if(!clear&&bindings.some((key,i)=>i!==recording&&key===combo)){
   notice='Already assigned';renderKeys();return;
  }
  bindings[recording]=clear?'':combo;registerKeys();return;
 }
 if(e.metaKey||e.repeat)return;
 const index=bindings.indexOf(combo);
 if(index>=0){e.preventDefault();if(!registered[index])shortcut(index)}
};
async function init(){
 initExtras();initStudio();
 invoke('close_mode',{enabled:s.closeTray});widen();
 empty(guild);empty(room);
 await listen('ready',()=>control({settings:s}));
 await listen('hotkey',e=>{if(recording<0&&!updating)shortcut(e.payload)});
 await listen('rpc',rpcEvent);
 $('initials').disabled=s.avatars;
 await registerKeys();
 render();
}
init();
