// Run with node tests/ui.cjs. Exercise the webview code without an active Discord session.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const storage=new Map(),calls=[],images=[];
class Element {
 constructor(){this.children=[];this.style={setProperty(){}};this.classList={toggle(){}};this.dataset={};this.options=[]}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}
 setAttribute(k,v){this[k]=v}
 click(){this.onclick?.()}
 getContext(){return {drawImage(){},getImageData(){return {data:new Uint8ClampedArray([255,112,33,255])}},putImageData:p=>this.rgb=p.data.join()}}
}
function load(){
 const nodes={};
 const document={documentElement:new Element(),getElementById:id=>nodes[id]??=new Element(),
 createElement:()=>new Element(),querySelectorAll:()=>[]};
 const ctx=vm.createContext({document,clearTimeout,setInterval:()=>{},Option:Element,Image:class extends Element{
 constructor(){super();images.push(this);this.complete=true;this.naturalWidth=256}
 },localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
 window:{__TAURI__:{event:{listen:async()=>{},emitTo(){}},core:{invoke:async(k,v)=>{
 calls.push([k,v]);
 if(k==='layout')return [-600,30,400,500];
 if(k==='startup')return !!v.enabled;
 if(k==='check_updates')return '0.7.0';
 return [true,false,true,true]
 }}}}});
 for(const f of ['i18n','chat','features','app'])vm.runInContext(fs.readFileSync('ui/'+f+'.js','utf8'),ctx);
 return code=>vm.runInContext(code,ctx);
}
const tick=()=>new Promise(resolve=>setImmediate(resolve));
(async()=>{
 let run=load();await tick();
 run("keyButtons[0].click();document.onkeydown({code:'KeyL',ctrlKey:true,altKey:true,preventDefault(){}})");
 assert.equal(run('notice'),'Already assigned');
 run("document.onkeydown({code:'KeyK',ctrlKey:true,shiftKey:true,preventDefault(){}})");
 await tick();
 run("keyButtons[2].click();document.onkeydown({code:'Delete',preventDefault(){}})");
 await tick();
 run=load();await tick();
 assert.equal(run('bindings[0]'),'Ctrl+Shift+KeyK');
 assert.equal(run('bindings[2]'),'');
 assert.match(run("$('global').textContent"),/In-app/);
 run("$('restoreKeys').click()");await tick();
 assert.equal(run('bindings.join()'),run('standard.join()'));
 run("$('website').click();$('support').click()");
 assert.deepEqual(calls.slice(-2).map(x=>x[1].destination),['website','support']);
 const colors=new Set();
 for(let i=1;i<5;i++)colors.add(run('s.tint='+i+';drawLogo();canvas.rgb'));
 assert.equal(colors.size,4);
 const badge=run("row({name:'Sam',id:'4321',avatar:'a'.repeat(32),text:'hi'},s).children[0]");
 assert.equal(badge.textContent,'S');
 const img=images.at(-1);
 assert.equal(img.src,'https://cdn.discordapp.com/avatars/4321/'+'a'.repeat(32)+'.png?size=64');
 img.onload();assert.equal(badge.children[0],img);
 const count=images.length;
 run("row({name:'Sam',id:'../',avatar:'a'.repeat(32)},s);s.avatars=false;row({name:'Sam',id:'4321',avatar:'a'.repeat(32)},s)");
 assert.equal(images.length,count);
 console.log('Passed shortcut conflicts, clearing, persistence, reset, links, tinting and avatars.');
 calls.length=0;
 run("s.size=27;s.tint=3;s.opacity=50");
 await run("saveProfile('Cinema',false)");
 run("s.size=14;s.tint=1;s.opacity=0;s.lang=1");
 await run("loadProfile('Cinema')");
 assert.equal(run('s.size'),27);assert.equal(run('s.tint'),3);assert.equal(run('s.opacity'),50);
 assert.equal(run('s.lang'),1);
 assert.equal(calls.filter(x=>x[0]==='layout').at(-1)[1].saved.join(),'-600,30,400,500');
 await run("saveProfile('cinema',false)");assert.equal(run("profiles.length"),1);
 run("$('deleteProfile').click();$('deleteProfile').click()");
 assert.equal(run('profiles.length'),0);
 run("account='A';state='Listening';guild.value='1';room.value='2';guild.selectedOptions=[{text:'Game'}];room.selectedOptions=[{text:'# chat'}];$('star').click()");
 assert.equal(run("entries()[0].title"),'Game · # chat');
 assert.equal(run("account='B';entries().length"),0);
 run("account='A';guild.options=[{value:'1'}];guild.value='3';selectFavorite('1/2')");
 assert.equal(run("restore.join('/')"),'1/2');
 run("removeFavorite('1/2')");assert.equal(run("entries().length"),0);
 run("$('positions').children[8].click()");assert.equal(calls.at(-1)[1].preset,8);
 run("$('tray').click()");assert.equal(calls.at(-1)[0],'to_tray');
 await run("$('startup').checked=true;$('startup').onchange()");
 assert.equal(calls.at(-1)[1].enabled,true);
 await run("checkRelease()");
 assert.equal(run("latest"),'0.7.0');assert.equal(run("$('updateBanner').hidden"),false);
 const checks=calls.length;
 run("$('daily').checked=true;dailyCheck()");assert.equal(calls.length,checks);
 console.log('Passed profiles, favorites, position, tray, startup and daily update control tests.');
})().catch(e=>{console.error(e);process.exitCode=1});
