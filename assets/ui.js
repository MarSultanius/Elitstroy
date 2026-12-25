const tabs=[...document.querySelectorAll('.tabs button')], rows=[...document.querySelectorAll('details')].sort((a,b)=>b.dataset.year-a.dataset.year)
q('#list').replaceChildren(...rows)
let category='',limit=6
function show(){
 let n=0
 for(const d of rows)d.hidden=!!((category&&d.dataset.cat!==category)||!d.textContent.toLowerCase().includes(q('#search').value.trim().toLowerCase())||++n>limit)
 tabs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.id===category))
 q('#counter').textContent=n?'Показано '+Math.min(limit,n)+' из '+n:'Нет совпадений. Измените запрос.'
 q('#more').hidden=limit>=n
}
tabs.forEach(b=>b.onclick=()=>{category=b.dataset.id;limit=6;show()})
q('#search').oninput=()=>{limit=6;show()}
q('#more').onclick=()=>{limit+=6;show()}
show()
let pos=0
const slides=[['crane','Строительство'],['school','Образование'],['house','Жилые комплексы'],['water','Инженерные сети']]
document.querySelectorAll('[data-kind]').forEach(a=>a.onclick=()=>{q('#search').value='';tabs.find(b=>b.dataset.id===a.dataset.kind).click()})
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const hero=q('.panorama'),controls=q('.switch'),caption=q('.switch span')
const layers=slides.map(([file],i)=>{
 const layer=document.createElement('div')
 layer.className='scene'+(i===0?' visible':'')
 const paint=()=>layer.style.setProperty('--pic','url(/assets/'+file+'.webp)')
 if(i===0)paint();else addEventListener('load',paint)
 hero.prepend(layer)
 return layer
})
let timer,paused=reduced.matches,visible=false
caption.textContent='01 / 04　'+slides[0][1]
const pause=document.createElement('button')
pause.className='pause'
controls.insertBefore(pause,caption)
function schedule(){
 clearTimeout(timer)
 pause.textContent=paused?'▶':'Ⅱ'
 pause.setAttribute('aria-label',paused?'Включить автопоказ':'Приостановить автопоказ')
 if(visible&&!paused&&!document.hidden)timer=setTimeout(()=>advance(1,false),6000)
}
function advance(delta,manual=true){
 layers[pos].classList.remove('visible')
 pos=(pos+delta+slides.length)%slides.length
 layers[pos].classList.add('visible')
 caption.setAttribute('aria-live',manual?'polite':'off')
 caption.textContent='0'+(pos+1)+' / 04　'+slides[pos][1]
 schedule()
}
controls.querySelectorAll('button:not(.pause)').forEach((b,i)=>b.onclick=()=>advance(i?1:-1))
pause.onclick=()=>{paused=!paused;schedule()}
document.addEventListener('visibilitychange',schedule)
reduced.onchange=()=>{paused=reduced.matches;schedule()}
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;schedule()}).observe(hero)
schedule()
const counters=new IntersectionObserver((entries,observer)=>{
 for(const entry of entries){
  if(!entry.isIntersecting)continue
  const el=entry.target
  observer.unobserve(el)
  if(reduced.matches)continue
  const value=parseInt(el.textContent),suffix=el.textContent.replace(/^\d+/,''),start=performance.now()
  function step(t){
   const progress=Math.max(0,Math.min(1,(t-start)/1600))
   el.textContent=Math.round(value*(1-(1-progress)**4))+suffix
   if(progress<1)requestAnimationFrame(step)
  }
  step(start)
 }
},{threshold:.15,rootMargin:'0px 0px -40px 0px'})
document.querySelectorAll('.stats b').forEach(el=>counters.observe(el))

const requestForm=q('#contacts form')
const client=requestForm.elements.client, phone=requestForm.elements.phone
function validateRequest(){
 const value=phone.value.trim()
 const digits=value.replace(/\D/g,'')
 const valid=/^\+?[\d ()-]+$/.test(value) && (value.startsWith('+')?/^[1-9]\d{9,14}$/.test(digits):/^(?:7|8)?\d{10}$/.test(digits))
 phone.setCustomValidity(value&&!valid||phone.value&&!value?'Укажите номер телефона, например +7 700 123 45 67.':'')
 client.setCustomValidity(client.value&&!/\p{L}/u.test(client.value)?'Введите ваше имя.':'')
}
requestForm.addEventListener('input',validateRequest)
requestForm.onsubmit=e=>{
 e.preventDefault()
 validateRequest()
 if(!requestForm.reportValidity())return
 const description=requestForm.querySelector('textarea').value.trim()
 const draft=['Здравствуйте, Айбек Юсуфович!','Меня зовут '+client.value.trim()+'.','Телефон: '+phone.value.trim(),'Вид работ: '+requestForm.querySelector('select').value]
 if(description)draft.push('О проекте: '+description)
 window.open(q('#contacts .btn--whatsapp').href+'?text='+encodeURIComponent(draft.join('\n')),'_blank','noopener,noreferrer')
}
requestForm.onreset=()=>{phone.setCustomValidity('');client.setCustomValidity('')}
