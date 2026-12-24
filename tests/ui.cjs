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
 createElement:()=>new Element(),querySelectorAll:q=>q==='[type=checkbox]'?['autoWidth','discordGIFs','externalGIFs','closeTray'].map(id=>Object.assign(document.getElementById(id),{id})):[]};
 const ctx=vm.createContext({document,clearTimeout,setInterval:()=>{},Option:Element,Image:class extends Element{
 constructor(){super();images.push(this);this.complete=true;this.naturalWidth=256}
 },localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
 window:{__TAURI__:{event:{listen:async()=>{},emitTo(){}},core:{invoke:async(k,v)=>{
 calls.push([k,v]);
 if(k==='layout')return [-600,30,400,500];
 if(k==='startup')return !!v.enabled;
 if(k==='check_updates')return '0.10.0';
 return [true,false,true,true]
 }}}}});
 for(const f of ['i18n','chat','studio','features','app'])vm.runInContext(fs.readFileSync('ui/'+f+'.js','utf8'),ctx);
 return code=>vm.runInContext(code,ctx);
}
const tick=()=>new Promise(resolve=>setImmediate(resolve));
(async()=>{
 storage.set('settings',JSON.stringify({wide:true,linkGIFs:true})); // Prior development build
 let run=load();await tick();
 assert.equal(run('s.autoWidth'),false);
 assert.ok(!calls.some(([k])=>k==='fit_width'));
 assert.equal(run('s.closeTray && s.discordGIFs && !s.externalGIFs'),true);
 assert.ok(calls.some(([k,v])=>k==='close_mode'&&v.enabled));
 run("$('closeTray').checked=false;$('closeTray').onchange()");
 assert.ok(calls.some(([k,v])=>k==='close_mode'&&!v.enabled));
 run=load();await tick();
 assert.equal(run('s.closeTray'),false);
 const before=calls.length;
 run("$('size').value=32;$('size').oninput()");
 assert.equal(run('s.size'),32);
 assert.ok(!calls.slice(before).some(([k])=>['fit_width','layout','overlay'].includes(k)));
 run("$('autoWidth').checked=true;$('autoWidth').onchange()");
 assert.ok(calls.some(([k,v])=>k==='fit_width'&&v.size===32));
 run=load();await tick();
 assert.equal(run('s.autoWidth'),true);
 run("$('autoWidth').checked=false;$('autoWidth').onchange()");
 const fitCount=calls.filter(([k])=>k==='fit_width').length;
 run("$('size').value=19;$('size').oninput()");
 assert.equal(calls.filter(([k])=>k==='fit_width').length,fitCount);
 console.log('Passed tray preferences, GIF opt-in and independent text sizing.');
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
 assert.equal(run("latest"),'0.10.0');assert.equal(run("$('updateBanner').hidden"),false);
 const checks=calls.length;
 run("$('daily').checked=true;dailyCheck()");assert.equal(calls.length,checks);
 console.log('Passed profiles, favorites, position, tray, startup and daily update control tests.');
 run("state='Listening';room.value='555';$('pin').click()");
 assert.equal(calls.at(-1)[1].extra.join(),'555');
 run("room.value='666';$('pin').click();room.value='777';$('pin').click();room.value='888';$('pin').click()");
 assert.equal(run('pins.size'),3);
 run("visible=true;shortcut(4)");
 assert.equal(run('visible'),false);assert.equal(run('keepHidden'),true);
 assert.equal(run('bindings.length'),8);
 run("s.keywords='hidden, test';s.users='foo,123';s.noBots=true");
 for(const m of [{text:'HIDDEN'},{name:'FOO'},{id:'123'},{bot:true}]){
  assert.ok(run('muted('+JSON.stringify(m)+',s)'));
 }
 assert.equal(run("muted({name:'Other',text:'hello'},s)"),false);
 const json=run('JSON.stringify(themeData())');
 assert.ok(!/keywords|users|detect|avatars|media|555|hidden/.test(json));
 run("applyTheme(JSON.stringify({size:30,custom:'#12abcd'}))");
 assert.equal(run('accent(s)'),'#12abcd');
 for(const data of [{size:9999},{custom:'red'},{family:'url(foo)'},{detect:true},{size:12,keywords:'hi'}]){
  assert.throws(()=>run('applyTheme(JSON.stringify('+JSON.stringify(data)+'))'));
 }
 assert.equal(run('s.size'),30);
 const image='https://cdn.discordapp.com/attachments/1/2/file.gif';
 const start=images.length;
 run("row({text:'hi',name:'A',imageGif:true,image:'"+image+"'},s)");
 assert.equal(images.length,start+1);
 run("$('discordGIFs').checked=false;$('discordGIFs').onchange()");
 run("row({text:'hi',name:'A',imageGif:true,image:'"+image+"'},s)");
 assert.equal(images.length,start+1);
 run("$('externalGIFs').checked=true;$('externalGIFs').onchange()");
 run=load();await tick();
 assert.equal(run('s.externalGIFs&&!s.discordGIFs'),true);
 const prior=images.length;
 run("row({text:'<a:yay:123> <@1>',self:'1',name:'A'},s)");
 assert.equal(images.at(-1).src,'https://cdn.discordapp.com/emojis/123.gif?size=48');
 run("s.media=true;row({text:'hi',name:'A',image:'https://outside.invalid/x'},s)");
 assert.equal(images.length,prior+1);
 run("s.eco=true;row({text:'<a:yay:123>',name:'A'},s)");
 assert.equal(images.length,prior+1);
 assert.equal(run("row({text:'Hi',name:'A',ping:true},s).className.includes('ping')"),true);
 assert.equal(run("row({text:'Hi',name:'A',reply:{name:'foo',text:'secret'}},s).children.some(e=>e.className==='quote')"),false);
 console.log('Passed pin limit, privacy hide, user and keyword filters, theme isolation, emoji and media, performance and highlights.');
})().catch(e=>{console.error(e);process.exitCode=1});

async function testOverlay(){
 const nodes={},requests=[];
 class Node extends Element{
  constructor(tag){super();this.tag=tag;this.isConnected=true}
  querySelector(sel){return this.children.find(x=>x.className?.split(' ').includes(sel.slice(1)))}
  append(...children){super.append(...children);for(const c of children)if(c instanceof Node)c.parent=this}
  remove(){this.isConnected=false;this.parent.children=this.parent.children.filter(c=>c!==this)}
  set src(value){this.onload?.()}
 }
 let send,lang=0;
 const ctx=vm.createContext({clearTimeout,performance,localStorage:{getItem:()=>JSON.stringify({lang})},
  document:{documentElement:new Node(),body:new Node(),createElement:t=>new Node(t),getElementById:id=>nodes[id]??=new Node()},
  window:{addEventListener(){},__TAURI__:{window:{getCurrentWindow:()=>({})},
   event:{listen:async(k,f)=>{send=payload=>f({payload})},emitTo(){}},
   core:{invoke:async(k,{source})=>{requests.push(source);return source.includes('fail')?null:source.includes('.avif')?'data:image/avif;base64,AA==':'data:image/gif;base64,AA=='}}}}});
 for(const f of ['i18n','chat','overlay','notice'])vm.runInContext(fs.readFileSync('ui/'+f+'.js','utf8'),ctx);
 const notices=new Set();
 for(lang=0;lang<4;lang++){
  vm.runInContext('translateNotice()',ctx);
  assert.equal(ctx.document.documentElement.dir,lang===1?'rtl':'ltr');
  notices.add(nodes.noticeText.textContent);
 }
 assert.equal(notices.size,4);
 const settings={lang:0,alpha:100,size:19,discordGIFs:true,externalGIFs:false},m={mid:'1',channel:'2',text:'https://tenor.com/view/cat',name:'A'};
 const gifUpdate={...m,gif:'https://example.com/cat.gif'};
 send({settings,batch:[m]});send({gifUpdate});
 assert.equal(requests.length,0);
 const proxy='https://images-ext-1.discordapp.net/external/test/cat.gif';
 send({gifUpdate:{...m,gif:proxy}});await tick();
 assert.deepEqual(requests,[proxy]);
 send({settings:{...settings,discordGIFs:false}});
 assert.equal(nodes.feed.children[0].querySelector('.gifPreview'),undefined);
 requests.length=0;
 settings.externalGIFs=true;
 send({clear:true,settings,batch:[{...m,gif:null}]});
 send({settings,gifUpdate:{...gifUpdate,channel:'3'}});
 assert.equal(requests.length,0);
 send({gifUpdate});await tick();
 const row=nodes.feed.children[0];
 assert.equal(row.querySelector('.body').hidden,true);
 assert.equal(row.querySelector('.gifPreview').tag,'img');
 send({gifUpdate:{...gifUpdate,gif:'https://example.com/fail.gif'}});await tick();
 assert.equal(row.querySelector('.body').hidden,false);
 assert.equal(row.querySelector('.gifPreview'),undefined);
 send({settings:{...settings,eco:true},batch:[gifUpdate]});
 assert.equal(requests.length,2);
 const url='https://gifconvert.vxtwitter.com/tweet_video/HaFDnomXkAAFsGG.avif?name=orig';
 send({clear:true,settings,batch:[{...m,text:url,gif:url}]});await tick();
 assert.equal(requests.at(-1),url);
 assert.equal(nodes.feed.children[0].querySelector('.gifPreview').tag,'img');
 assert.equal(nodes.feed.children[0].querySelector('.body').hidden,true);
 console.log('Passed localized tray notices, delayed GIF matching, fallback and performance mode.');
}
testOverlay().catch(e=>{console.error(e);process.exitCode=1});
