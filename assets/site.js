'use strict';
const q=document.querySelector('#query');
const cards=[...document.querySelectorAll('.game')];
const buttons=[...document.querySelectorAll('[data-filter]')];
const trim=s=>s.toLocaleLowerCase('it').normalize('NFD').replace(/\p{Diacritic}/gu,'').trim();
let mode='all';
function render(){
  const terms=trim(q.value).split(/\s+/).filter(Boolean);
  let count=0;
  for(const card of cards){
    const show=(mode==='all'||mode===card.dataset.kind)&&terms.every(w=>trim(card.dataset.search).includes(w));
    card.hidden=!show; if(show) count++;
  }
  document.querySelector('#empty').hidden=count!==0;
  document.querySelector('#results').textContent=count===1?'1 gioco':count+' giochi';
}
q.addEventListener('input',render);
for(const b of buttons) b.addEventListener('click',()=>{mode=b.dataset.filter;for(const c of buttons)c.setAttribute('aria-pressed',String(c===b));render();});
