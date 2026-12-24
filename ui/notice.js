function translateNotice(){
 const lang=JSON.parse(localStorage.getItem('settings')||'{}').lang||0;
 document.documentElement.dir=lang===1?'rtl':'ltr';
 document.getElementById('noticeText').textContent=words['Tray notice'][lang];
}
window.addEventListener('storage',translateNotice);
translateNotice();
