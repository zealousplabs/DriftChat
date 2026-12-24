'use strict';
function readList(key){
 try{const items=JSON.parse(localStorage.getItem(key));return Array.isArray(items)?items:[]}
 catch{return []}
}
function caption(id,key){
 const el=$(id);el.title=t(key);el.setAttribute('aria-label',el.title);
}
function report(key){
 $('error').textContent=t(key);$('error').hidden=false;
}
function roomKey(){return 'favorites:'+account}
function entries(){return account?readList(roomKey()):[]}
function favoriteId(){return guild.value+'/'+room.value}
function renderFavorites(){
 const list=entries(),star=$('star'),saved=$('favorites');
 const exists=list.some(f=>f.id===favoriteId());
 star.disabled=!account||!room.value||state!=='Listening';
 star.textContent=exists?'★':'☆';star.setAttribute('aria-pressed',exists);
 caption('star',exists?'Remove favorite':'Add favorite');
 caption('favorites','Favorites');caption('unstar','Remove favorite');
 $('savedRooms').hidden=!list.length;
 saved.replaceChildren(new Option('★ '+t('Favorites'),''),...list.map(f=>new Option(f.title,f.id)));
 saved.value=exists?favoriteId():'';
 $('unstar').disabled=!saved.value;
}
function removeFavorite(id){
 localStorage.setItem(roomKey(),JSON.stringify(entries().filter(f=>f.id!==id)));renderFavorites();
}
function selectFavorite(id){
 const item=entries().find(f=>f.id===id);
 if(!item)return;
 $('unstar').disabled=false;
 const [server,channel]=id.split('/');
 if(![...guild.options].some(o=>o.value===server)){report('Channel unavailable');return}
 keepHidden=false;restore=null;
 if(guild.value===server){
  if([...room.options].some(o=>o.value===channel)){room.value=channel;chooseRoom()}
  else if(state==='Loading text channels…')restore=[server,channel];
  else report('Channel unavailable');
 }else{
  restore=[server,channel];guild.value=server;chooseGuild();
 }
}
const appearance=[...themeKeys,'tint','size','opacity','life','font','color','names','avatars','initials','outline','shadow','motion'];
let profiles=readList('profiles'),selected='',confirmDelete=false,profileNotice='Profile hint';
function profileUI(msg=profileNotice){
 profileNotice=msg;
 $('profileMsg').textContent=t(msg);
 $('profileList').hidden=!profiles.length;
 $('profile').replaceChildren(new Option(t('Load profile'),''),...profiles.map(p=>new Option(p.name,p.name)));
 $('profile').value=selected;
 $('replaceProfile').disabled=$('deleteProfile').disabled=!selected;
 $('deleteProfile').textContent=confirmDelete?t('Delete'):'×';
 caption('deleteProfile','Delete');caption('profile','Load profile');caption('profileName','Profile name');
 caption('cancelProfile','Cancel');$('profileName').placeholder=t('Profile name');
}
async function layout(preset=null,saved=null){
 return invoke('layout',{preset,saved,screen:$('screen').value?Number($('screen').value)-1:null});
}
async function saveProfile(name,replace){
 if(!name||(!replace&&profiles.some(p=>p.name.toLowerCase()===name.toLowerCase()))){profileUI('Unique name');return}
 try{
  const geometry=await layout();
  const style=Object.fromEntries(appearance.map(k=>[k,s[k]]));
  const next=profiles.filter(p=>p.name!==name).concat({name,geometry,style});
  localStorage.setItem('profiles',JSON.stringify(next));profiles=next;selected=name;
  $('newForm').hidden=true;confirmDelete=false;profileUI('Saved');
 }catch{profileUI('Layout error')}
}
async function loadProfile(name){
 selected=name;confirmDelete=false;
 const p=profiles.find(x=>x.name===name);
 if(!p){profileUI('Profile hint');return}
 try{
  await layout(null,p.geometry);
  if(selected!==name)return;
  for(const k of appearance){
   if(typeof p.style[k]!==typeof defaults[k])continue;
   s[k]=p.style[k];
   if(typeof s[k]==='boolean')$(k).checked=s[k];
  }
  $('font').selectedIndex=s.font;$('color').selectedIndex=s.color;
  $('initials').disabled=s.avatars;
  profileNotice='Profile hint';render();
 }catch{profileUI('Layout error')}
}
let menuLang=-1,updateStatus='Update hint',latest='',checking=false;
function updateUI(){
 $('updateMsg').textContent=t(updateStatus);
 $('updateBanner').hidden=!latest;
 $('available').textContent=t('Update available')+' · v'+latest;
 $('check').disabled=$('privateFeed').disabled=checking;
}
async function checkRelease(){
 if(checking)return;
 checking=true;updateStatus='Checking…';updateUI();
 try{
  latest=await invoke('check_updates',{private:$('privateFeed').checked})||'';
  updateStatus=latest?'Update available':'Up to date';
  localStorage.setItem('releaseCheck',JSON.stringify({time:Date.now(),latest,version:'0.9.0',private:$('privateFeed').checked}));
 }catch(e){updateStatus=String(e)==='private'?'Private help':'Update failed'}
 finally{checking=false;updateUI()}
}
function dailyCheck(){
 if(!$('daily').checked)return;
 let last;
 try{last=JSON.parse(localStorage.getItem('releaseCheck'))}catch{}
 if(last?.version==='0.9.0'&&last.private===$('privateFeed').checked&&Date.now()-last.time<86400000){
  latest=last.latest;updateStatus=latest?'Update available':'Up to date';updateUI();
 }else checkRelease();
}
const positions=['Top left','Top center','Top right','Middle left','Center','Middle right','Bottom left','Bottom center','Bottom right'];
function renderExtras(){
 profileUI();updateUI();
 [...$('positions').children].forEach((b,i)=>caption(b.id,positions[i]));
 if(menuLang!==s.lang){
  menuLang=s.lang;
  invoke('tray_labels',{labels:['Open DriftChat','Toggle overlay','Toggle click through','Quit'].map(t)})
   .catch(()=>false).then(ok=>{
    $('tray').hidden=$('closeTray').disabled=!ok;
    $('trayError').hidden=!!ok;
   });
 }
}
function initExtras(){
 $('star').onclick=()=>{
  if(!account||!room.value||state!=='Listening')return;
  const list=entries(),id=favoriteId();
  if(list.some(f=>f.id===id))return removeFavorite(id);
  const title=guild.selectedOptions[0].text+' · '+room.selectedOptions[0].text;
  localStorage.setItem(roomKey(),JSON.stringify([...list,{id,title}]));renderFavorites();
 };
 $('favorites').onchange=()=>{const id=$('favorites').value;$('unstar').disabled=!id;selectFavorite(id)};
 $('unstar').onclick=()=>removeFavorite($('favorites').value);
 $('newProfile').onclick=()=>{confirmDelete=false;profileUI('Profile hint');$('newForm').hidden=false;$('profileName').value='';$('profileName').focus()};
 $('cancelProfile').onclick=()=>{$('newForm').hidden=true;profileUI('Profile hint')};
 $('newForm').onsubmit=e=>{e.preventDefault();saveProfile($('profileName').value.trim(),false)};
 $('profile').onchange=()=>loadProfile($('profile').value);
 $('replaceProfile').onclick=()=>saveProfile(selected,true);
 $('deleteProfile').onclick=()=>{
  if(!confirmDelete){confirmDelete=true;profileUI('Confirm delete');return}
  removeProfileRules(selected);profiles=profiles.filter(p=>p.name!==selected);localStorage.setItem('profiles',JSON.stringify(profiles));
  selected='';confirmDelete=false;profileUI('Profile hint');
 };
 $('deleteProfile').onblur=()=>{if(confirmDelete){confirmDelete=false;profileUI('Profile hint')}};
 [...'↖↑↗←●→↙↓↘'].forEach((icon,i)=>{
  const b=document.createElement('button');b.id='pos'+i;b.textContent=icon;
  b.onclick=()=>layout(i).catch(()=>report('Layout error'));$('positions').append(b);
 });
 $('tray').onclick=()=>invoke('to_tray').catch(()=>report('Tray unavailable'));
 const start=$('startup');
 async function startup(enabled){
  start.disabled=true;$('startError').hidden=true;
  try{start.checked=await invoke('startup',{enabled})}
  catch{start.checked=enabled===false;$('startError').hidden=false}
  finally{start.disabled=false}
 }
 start.onchange=()=>startup(start.checked);startup(null);
 for(const key of ['daily','privateFeed']){
  $(key).checked=localStorage.getItem(key)==='true';
  $(key).onchange=()=>{localStorage.setItem(key,String($(key).checked));dailyCheck()};
 }
 $('getUpdate').onclick=()=>$('releases').click();
 $('check').onclick=checkRelease;dailyCheck();setInterval(dailyCheck,3600000);
}
