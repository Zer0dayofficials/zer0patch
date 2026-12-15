'use strict';
const q=document.querySelector('#query');
const cards=[...document.querySelectorAll('.game')];
const buttons=[...document.querySelectorAll('[data-filter]')];
const clear=document.querySelector('#clear');
const reset=document.querySelector('#reset');
const results=document.querySelector('#results');
const empty=document.querySelector('#empty');
const normalize=s=>s.toLocaleLowerCase('en').normalize('NFD').replace(/\p{Diacritic}/gu,'').trim();
const searchIndex=cards.map(card=>normalize(card.dataset.search));
let mode='all';
function writeParams(){
  if(!['http:','https:'].includes(location.protocol)) return;
  const url=new URL(location.href);
  if(q.value.trim()) url.searchParams.set('q',q.value.trim()); else url.searchParams.delete('q');
  if(mode==='all') url.searchParams.delete('type'); else url.searchParams.set('type',mode);
  if(url.href!==location.href) history.replaceState(null,'',url);
}
function render(){
  const terms=normalize(q.value).split(/\s+/).filter(Boolean);
  let count=0;
  cards.forEach((card,i)=>{
    const show=(mode==='all'||mode===card.dataset.kind)&&terms.every(w=>searchIndex[i].includes(w));
    card.hidden=!show; if(show) count++;
  });
  empty.hidden=count!==0;
  clear.hidden=q.value.length===0;
  results.textContent=count===1?'1 game':count+' games';
  for(const button of buttons)button.setAttribute('aria-pressed',String(button.dataset.filter===mode));
}
function sync(){
  const params=new URLSearchParams(location.search);
  q.value=params.get('q')||'';
  mode=['multi','single'].includes(params.get('type'))?params.get('type'):'all';
  render();
}
function update(){render();writeParams();}
sync();
q.addEventListener('input',update);
for(const button of buttons)button.addEventListener('click',()=>{mode=button.dataset.filter;update();});
clear.addEventListener('click',()=>{q.value='';update();q.focus();});
reset.addEventListener('click',()=>{q.value='';mode='all';update();q.focus();});
window.addEventListener('popstate',sync);
document.addEventListener('keydown',event=>{
  if(event.defaultPrevented||event.ctrlKey||event.metaKey||event.altKey||event.repeat)return;
  if(event.key==='/'&&!event.target.closest('input,textarea,select,[contenteditable="true"]')){
    event.preventDefault();q.focus();
  } else if(event.key==='Escape'&&document.activeElement===q&&q.value){
    event.preventDefault();q.value='';update();
  }
});

const spotlight=document.querySelector('.spotlight');
if(spotlight){
  spotlight.hidden=false;
  const carousel=spotlight.closest('.carousel-bar');
  carousel.hidden=false;
  const slots=[...spotlight.querySelectorAll('.slot')];
  const hero=document.querySelector('.hero');
  const art=document.querySelector('.hero-art .art');
  const open=document.querySelector('.feature-link');
  let active=0,revision=0;
  function select(index){
    if(index===active) return;
    active=index;
    document.querySelector('#slide-current').textContent=String(index+1).padStart(2,'0');
    const slot=slots[index], current=++revision;
    const {featureTitle,featureId,featureImage,featureSlug,featureAccent}=slot.dataset;
    hero.style.setProperty('--game',featureAccent);
    art.style.setProperty('--game',featureAccent);
    document.querySelector('#feature-title').textContent=featureTitle;
    document.querySelector('#feature-id').textContent=featureId;
    open.href='./giochi/'+encodeURIComponent(featureSlug)+'/index.html';
    const fan=hero.querySelector('.fan');
    fan.replaceChildren(...[1,2].slice(0,slots.length-1).map(offset=>{
      const tile=slots[(index+offset)%slots.length];
      const holder=document.createElement('div');
      holder.className='art';holder.style.setProperty('--game',tile.dataset.featureAccent);
      const thumb=tile.querySelector('img');
      if(thumb)holder.append(thumb.cloneNode());
      return holder;
    }));
    open.classList.remove('updated');
    void open.offsetWidth;
    open.classList.add('updated');
    for(const s of slots)s.setAttribute('aria-pressed',String(s===slot));
    const previous=art.querySelector('img');
    if(!featureImage){if(previous)previous.remove();return;}
    const img=new Image();
    img.alt='';img.decoding='async';img.referrerPolicy='no-referrer';img.className='feature-in';
    img.addEventListener('load',()=>{
      if(current!==revision)return;
      if(previous&&previous.parentNode===art)previous.remove();
      art.append(img);
    },{once:true});
    img.addEventListener('error',()=>{if(current===revision&&previous)previous.remove();},{once:true});
    img.src=featureImage;
  }
  const step=(by)=>select((active+by+slots.length)%slots.length);
  for(const arrow of carousel.querySelectorAll('[data-step]')) arrow.addEventListener('click',()=>step(Number(arrow.dataset.step)));
  let start=null,suppressClick=false;
  open.addEventListener('click',event=>{
    if(suppressClick&&event.detail!==0)event.preventDefault();
  });
  open.addEventListener('pointerdown',()=>{suppressClick=false;});
  hero.addEventListener('pointerdown',event=>{
    if(event.pointerType!=='touch'||event.target.closest('button,.explore'))return;
    start={id:event.pointerId,x:event.clientX,y:event.clientY};
  });
  hero.addEventListener('pointercancel',()=>{start=null;});
  hero.addEventListener('pointerup',event=>{
    if(!start||start.id!==event.pointerId)return;
    const dx=event.clientX-start.x,dy=event.clientY-start.y;
    start=null;
    if(Math.abs(dx)>=42&&Math.abs(dx)>Math.abs(dy)*1.5){suppressClick=true;step(dx<0?1:-1);}
  });
  slots.forEach((s,i)=>s.addEventListener('click',()=>select(i)));
  spotlight.addEventListener('keydown',event=>{
    if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(event.key))return;
    if(!slots.includes(event.target))return;
    event.preventDefault();
    const step=['ArrowLeft','ArrowUp'].includes(event.key)?-1:1;
    const index=event.key==='Home'?0:event.key==='End'?slots.length-1:(active+step+slots.length)%slots.length;
    slots[index].focus();select(index);
  });
}


const motion=matchMedia('(prefers-reduced-motion: no-preference)');
const deck=document.querySelector('.deck');
if(deck){
  deck.addEventListener('pointermove',event=>{
    if(event.pointerType!=='mouse'||!motion.matches)return;
    const rect=deck.getBoundingClientRect();
    deck.style.setProperty('--rx',((.5-(event.clientY-rect.top)/rect.height)*12)+'deg');
    deck.style.setProperty('--ry',(((event.clientX-rect.left)/rect.width-.5)*16)+'deg');
  });
  deck.addEventListener('pointerleave',()=>{
    deck.style.removeProperty('--rx');deck.style.removeProperty('--ry');
  });
}
for(const control of document.querySelectorAll('.btn,.arrow,.filters button,.slot')){
  control.addEventListener('click',()=>{
    if(!motion.matches||!control.animate)return;
    control.animate([{scale:'0.91'},{scale:'1.055',offset:0.58},{scale:'1'}],
      {duration:280,easing:'ease-out'});
  });
}
