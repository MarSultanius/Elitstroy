const q=s=>document.querySelector(s)
function menu(open){q('nav').classList.toggle('open',open);q('#menu').setAttribute('aria-expanded',open)}
q('#menu').onclick=()=>menu(!q('nav').classList.contains('open'))
q('nav').onclick=()=>menu(false)
