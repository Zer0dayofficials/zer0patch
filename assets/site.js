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
