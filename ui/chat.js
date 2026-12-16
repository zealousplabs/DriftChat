const $=id=>document.getElementById(id);
const accents=['#ff782e','#51deb1','#b595ff','#63b3ff','#ff87ac'];
const names=['#52f5cf','#ffaf89','#c4a2ff','#ffe17e','#80ceff','#ff91c7'];
const T=(key,lang)=>words[key]?.[lang]||key;
function paint(el,s){
 const f=['system-ui','Arial','Verdana','Tahoma','Georgia','monospace'][s.font];
 Object.assign(el.style,{fontFamily:f,fontSize:s.size+'px',backgroundColor:'rgba(6,6,9,'+s.opacity/100+')',
 color:['white','#ffebce','#bdffef'][s.color],textShadow:[s.shadow?'1px 2px 3px #000':'',
 s.outline?'-1px 0 #000,1px 0 #000,0 -1px #000,0 1px #000':''].filter(Boolean).join(',')||'none'});
}
function row(m,s){
 const div=document.createElement('div');div.className='msg';div.dir='auto';
 const label=document.createElement('strong');label.textContent=m.name;label.dir='auto';
 label.style.color=s.names?names[(Number(String(m.id).slice(-6))||0)%6]:accents[s.tint];
 if(s.avatars||s.initials){
 const b=document.createElement('span');b.className='badge';b.style.backgroundColor=label.style.color;
 b.textContent=Array.from(m.name)[0]||'';div.append(b);
 if(s.avatars && /^[0-9]{1,20}$/.test(m.id) && /^(a_)?[a-f0-9]{32}$/i.test(m.avatar)){
   const img=new Image();
   img.alt='';img.referrerPolicy='no-referrer';img.decoding='async';
   img.onload=()=>b.replaceChildren(img);
   img.src='https://cdn.discordapp.com/avatars/'+m.id+'/'+m.avatar+'.png?size=64';
 }
 }
 const body=document.createElement('bdi');body.textContent=m.text;div.append(label,body);return div;
}
