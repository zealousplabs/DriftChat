const $=id=>document.getElementById(id);
const accents=['#ff782e','#51deb1','#b595ff','#63b3ff','#ff87ac'];
const names=['#52f5cf','#ffaf89','#c4a2ff','#ffe17e','#80ceff','#ff91c7'];
const T=(key,lang)=>words[key]?.[lang]||key;
const accent=s=>s.custom||accents[s.tint];
const muted=(m,s)=>{
 const matches=(list,text)=>String(list||'').split(/[,،]/).map(x=>x.trim().toLowerCase()).some(x=>x&&text(x));
 return !!(s.noBots&&m.bot)||matches(s.users,x=>[m.name,m.username,m.id].some(n=>String(n??'').toLowerCase()===x))||
   matches(s.keywords,x=>String(m.text||'').toLowerCase().includes(x));
};
function paint(el,s){
 const f=['system-ui','Arial','Verdana','Tahoma','Georgia','monospace'][s.font];
 const family=s.family&&/^[\p{L}\p{N} _-]{1,48}$/u.test(s.family)?'"'+s.family+'",'+f:f;
 Object.assign(el.style,{fontFamily:family,fontSize:s.size+'px',backgroundColor:'rgba(6,6,9,'+s.opacity/100+')',
 gap:(s.gap??5)+'px',color:['white','#ffebce','#bdffef'][s.color],textShadow:[s.shadow&&!s.eco?'1px 2px 3px #000':'',
 s.outline?'-1px 0 #000,1px 0 #000,0 -1px #000,0 1px #000':''].filter(Boolean).join(',')||'none'});
}
function segment(parent,tag,value,cls){
 const el=document.createElement(tag);el.className=cls;el.textContent=value;el.dir='auto';parent.append(el);return el;
}
function picture(url,alt,cls){
 const img=new Image();img.alt=alt;img.className=cls;img.referrerPolicy='no-referrer';img.decoding='async';
 img.onerror=()=>img.replaceWith(alt);img.src=url;return img;
}
function format(body,m,s){
 const re=/<(a?):([a-zA-Z0-9_]{1,32}):(\d{1,20})>|<@!?(\d{1,20})>/g;
 let last=0,count=0;
 for(const hit of (m.text||'').matchAll(re)){
  body.append(m.text.slice(last,hit.index));last=hit.index+hit[0].length;
  if(hit[4])body.append(hit[4]===m.self?'@'+T('You',s.lang):'@'+hit[4]);
  else {
   const alt=':'+hit[2]+':';
   if(!s.emoji||s.eco||++count>8)body.append(alt);
   else body.append(picture('https://cdn.discordapp.com/emojis/'+hit[3]+(hit[1]?'.gif':'.png')+'?size=48',alt,'emote'));
  }
 }
 body.append((m.text||'').slice(last));
}
function row(m,s,group=false){
 const div=document.createElement('div');div.className='msg';div.dir='auto';
 div.style.opacity=String((s.alpha??100)/100);
 if(s.bubbles)div.className+=' bubble';
 if(s.highlight&&m.ping)div.className+=' ping';
 if(m.label&&!group){
  const tag=segment(div,'span',m.label,'channel');
  tag.style.backgroundColor=names[(Number(m.channel.slice(-6))||0)%names.length];
 }
 if(s.replies&&m.reply&&!muted(m.reply,s)){
  segment(div,'div','↪ '+m.reply.name+'  '+m.reply.text.slice(0,100),'quote');
 }
 if(s.clock)segment(div,'time',new Date(m.at||Date.now()).toLocaleTimeString(['en','ar','es','fr'][s.lang],{hour:'2-digit',minute:'2-digit',hour12:s.clock===1}),'stamp');
 const label=document.createElement('strong');label.textContent=m.name;label.dir='auto';
 label.style.color=s.role&&/^#[a-f0-9]{6}$/i.test(m.role)?m.role:s.names?names[(Number(String(m.id).slice(-6))||0)%6]:accent(s);
 if(!group&&(s.avatars||s.initials)){
 const b=document.createElement('span');b.className='badge';b.style.backgroundColor=label.style.color;
 b.style.fontSize=(s.avatarScale||100)+'%';
 b.textContent=Array.from(m.name)[0]||'';div.append(b);
 if(s.avatars&&!s.eco&&/^[0-9]{1,20}$/.test(m.id)&&/^(a_)?[a-f0-9]{32}$/i.test(m.avatar)){
   const img=new Image();
   img.alt='';img.referrerPolicy='no-referrer';img.decoding='async';
   img.onload=()=>b.replaceChildren(img);
   img.src='https://cdn.discordapp.com/avatars/'+m.id+'/'+m.avatar+'.png?size=64';
 }
 }
 if(!group)div.append(label);
 const body=segment(div,'bdi','','body');format(body,m,s);
 if(m.count>1)segment(div,'small',' ×'+m.count,'repeat');
 if((m.imageGif?s.discordGIFs:s.media)&&!s.eco&&/^https:\/\/cdn\.discordapp\.com\/attachments\/\d+\/\d+\//.test(m.image)){
  const img=picture(m.image,'[media]','attachment');img.style.maxHeight=s.thumb+'px';div.append(img);
 }
 return div;
}
