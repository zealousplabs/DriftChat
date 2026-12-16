'use strict';
const {invoke}=window.__TAURI__.core;
const {listen,emitTo}=window.__TAURI__.event;
const defaults={lang:0,dark:true,tint:0,size:19,opacity:0,life:18,font:0,color:0,
 names:true,initials:false,outline:true,shadow:true,motion:true,auto:true,remember:true};
const s={...defaults,...JSON.parse(localStorage.getItem('settings')||'{}'),locked:true};
let state='Offline', visible=false, active=false, demo=null, generation=0, retry=null,
 attempts=0,account='',restore=null,global=false,keepHidden=false,queue=[],flush=null;
const t=key=>T(key,s.lang);
const choices=['Orange','Mint','Violet','Blue','Rose'];
const samples=['Did you see that?!','One more round?','That was close!','Great game','Replay please','We did it!'];
const sample=i=>({name:['Nova','Salem','Pixel','Rook','Juno','Mochi'][i],text:t(samples[i]),id:i});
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
 $('toggle').textContent=t(visible?'Hide overlay':'Show overlay');
 $('global').textContent=t(global?'Global shortcuts':'In-app shortcuts only');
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
 document.documentElement.lang=['en','ar','es','fr'][s.lang];
 document.documentElement.dir=s.lang===1?'rtl':'ltr';
 document.documentElement.classList.toggle('light',!s.dark);
 document.documentElement.style.setProperty('--accent',accents[s.tint]);
 document.documentElement.style.setProperty('--ink',s.dark?accents[s.tint]:['#b63f00','#007356','#6634bd','#075eab','#b12259'][s.tint]);
 document.querySelectorAll('[data-t]').forEach(n=>n.textContent=t(n.dataset.t));
 $('status').textContent=t(state);buttons();hints();
 [...$('colors').children].forEach((b,n)=>{
   b.title=t(choices[n]);b.setAttribute('aria-label',b.title);
   b.setAttribute('aria-pressed',n===s.tint);b.textContent=n===s.tint?'✓':'';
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
 if(!visible)return;
 if(queue.length===60)queue.shift();
 queue.push(m);
 if(!flush)flush=setTimeout(()=>{flush=null;control({batch:queue.splice(-40)});queue=[]},35);
}
function display(show,reset=false){
 visible=show;
 if(!show)wipe();
 buttons();control({settings:s});
 invoke('overlay',{visible,locked:s.locked,restore:reset}).catch(e=>status('Connection error',String(e)));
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
 retry=null;active=false;account='';restore=null;empty(guild);empty(room);wipe();
 invoke('session',{enabled:false,generation:++generation});
 if(s.auto&&attempts<5&&(reason==='lost'||(attempts&&reason==='missing'))){
   keepHidden=!visible;retry=setTimeout(()=>begin(true),Math.min(30000,1000*2**(++attempts)));
   status('Reconnecting…');return;
 }
 display(false);status(reason?'Connection error':'Offline',reason==='missing'?t('Open Discord desktop and try again.'):reason);
}
function chooseGuild(){
 wipe();empty(room);
 invoke('subscribe',{guild:guild.value,channel:''});
 status(guild.value?'Loading text channels…':'Connected');
}
function chooseRoom(){
 wipe();invoke('subscribe',{guild:guild.value,channel:room.value});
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
   if(restore&&restore[0]===d.guild&&d.items.some(x=>x[0]===restore[1])){room.value=restore[1];chooseRoom()}
   restore=null;break;
 case 'live':
   if(room.value===d.channel){attempts=0;status('Listening');remember()}break;
 case 'message':if(d.channel===room.value)enqueue(d);break;
 case 'error':end(d.reason);break;
 }
}
function shortcut(k){
 if(k===0)display(!visible);
 if(k===1)$('locked').click();
 if(k===2||k===3){s.opacity=Math.min(100,Math.max(0,s.opacity+(k===2?5:-5)));render()}
}
for(const [k,title,min,max] of [['size','Text size',12,42],['opacity','Background',0,100],['life','Fade after',0,90]]){
 const div=document.createElement('div');
 div.innerHTML='<label for="'+k+'"><span data-t="'+title+'"></span><output id="'+k+'Val"></output></label><input type="range" id="'+k+'" min="'+min+'" max="'+max+'">';
 $('sliders').append(div);$(k).oninput=()=>{s[k]=+$(k).value;render()};
}
for(const [k,title] of Object.entries({auto:'Auto reconnect',remember:'Remember channel',names:'Color usernames',initials:'Message initials',outline:'Text outline',shadow:'Shadow',motion:'Smooth scrolling'})){
 const l=document.createElement('label');
 l.innerHTML='<span data-t="'+title+'"></span><input type="checkbox" id="'+k+'">';
 $(['auto','remember'].includes(k)?'connection':'style').append(l);
}
for(const input of document.querySelectorAll('[type=checkbox]')){
 const k=input.id;input.checked=s[k];
 input.onchange=()=>{
  s[k]=input.checked;
  if(k==='remember'){
   if(!s.remember){restore=null;Object.keys(localStorage).filter(k=>k.startsWith('room:')).forEach(k=>localStorage.removeItem(k))}
   else remember();
  }
  if(k==='auto'&&!s.auto&&retry)end();
  if(k==='locked')display(visible);
  render();
 };
}
for(const k of ['language','font','color']){
 const key=k==='language'?'lang':k;$(k).selectedIndex=s[key];
 $(k).onchange=()=>{s[key]=$(k).selectedIndex;render()};
}
accents.forEach((color,i)=>{
 const b=document.createElement('button');b.style.background=color;b.onclick=()=>{s.tint=i;render()};$('colors').append(b);
});
$('settings').onclick=()=>{$('home').hidden=!$('home').hidden;$('prefs').hidden=!$('home').hidden;buttons()};
$('demo').onclick=test;
$('reset').onclick=()=>display(visible,true);
$('toggle').onclick=()=>display(!visible);
$('connect').onclick=()=>active||retry?end():begin();
guild.onchange=()=>{restore=null;keepHidden=false;chooseGuild()};
room.onchange=()=>{keepHidden=false;chooseRoom()};
document.onkeydown=e=>{
 if(global||!e.ctrlKey||!e.altKey||e.repeat)return;
 const k=['KeyO','KeyL','ArrowUp','ArrowDown'].indexOf(e.code);
 if(k>=0){e.preventDefault();shortcut(k)}
};
async function init(){
 empty(guild);empty(room);
 await listen('ready',()=>control({settings:s}));
 await listen('hotkey',e=>shortcut(e.payload));
 await listen('rpc',rpcEvent);
 global=await invoke('global_keys');
 render();
}
init();
