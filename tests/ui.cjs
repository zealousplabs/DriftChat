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
 const ctx=vm.createContext({document,Option:Element,Image:class extends Element{
 constructor(){super();images.push(this);this.complete=true;this.naturalWidth=256}
 },localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},
 window:{__TAURI__:{event:{listen:async()=>{},emitTo(){}},core:{invoke:async(k,v)=>{
 calls.push([k,v]);return [true,false,true,true]
 }}}}});
 for(const f of ['i18n','chat','app'])vm.runInContext(fs.readFileSync('ui/'+f+'.js','utf8'),ctx);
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
})().catch(e=>{console.error(e);process.exitCode=1});
