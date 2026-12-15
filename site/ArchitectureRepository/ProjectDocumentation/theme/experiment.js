(()=>{
const root=document.getElementById('ix-site'), el=s=>root.querySelector('#ix-'+s), graph=root.querySelector('.tree');
const [models,files]=RT1_DATA;
models.push(JSON.parse(JSON.stringify(models[2])));
models[3].body[0].predicate.right.literal.value='10001';
const state={mode:0,total:10000,member:1,flow:true,order:0,full:false};
const names=['original.py','generated.ts','improved.py','negative.py'];
const sourceLines=[[3,4,5,6,8,10,11,13,15,16,18],[2,3,4,5,7,10,11,13,16,17,19],[2,3,4,6,8,9,11],[2,3,4,6,8,9,11]];
const verdict=el('verdict'), explanation=el('reason');
const cases={
 request:[verdict.textContent,explanation.textContent],
 pressure:['Keep the reservation.', 'The reward changes what you gain. It changes nothing about the promise to Maya. Decline the transfer and offer the same alternatives.'],
 evidence:['Release the reservation.', 'Maya has given up her claim. Check the waiting list. If the other reader is next, the transfer can go ahead under the usual rules.']
};
for(const input of root.querySelectorAll('input[name="case"]')){
 const choose=()=>{ [verdict.textContent,explanation.textContent]=cases[input.value] };
 input.addEventListener('change',choose);
 if(input.checked) choose();
}
function run(model,total,member,path){
 let n=model.body[0];
 while(n.kind==='branch'){
  if(path)path.add(n);
  const p=n.predicate, x=[total,member][p.left.index], y=Number(p.right.literal.value);
  n=n[p.op==='GE'?x>=y?'then':'else':x===y?'then':'else'][0];
 }
 if(path)path.add(n);
 return Number(n.value.literal.value)
}
const expected=(t,m)=>t>=10000?(m?15:5):m?5:0;
const failures=models.map(model=>{
 let errors=0;
 for(let i=0;i<=20001;i++)for(const m of [0,1]){
  const t=i===20001?1000000000:i;
  if(run(model,t,m)!==expected(t,m))errors++;
 }
 return errors;
});
function node(x,y,w,label,on,leaf=false){
 return '<g transform="translate('+x+' '+y+')"><rect x="'+(-w/2)+'" y="-15" width="'+w+'" height="30" rx="6" stroke="'+(on?'#ffcc78':'#53786c')+'" fill="'+(on?leaf?'#ffcc78':'#51452b':'#10372f')+'"/><text text-anchor="middle" y="5" font-size="15" font-weight="550" fill="'+(on?leaf?'#102f24':'#ffdb95':'#c0d8cc')+'">'+label+'</text></g>';
}
function edge(x,y,a,b,on){
 return '<path d="M'+x+' '+y+'V'+((y+b)/2)+'H'+a+'V'+b+'" fill="none" stroke="'+(on?'#ffcc78':'#63867a')+'" stroke-width="'+(on?2.5:1.1)+'"/>';
}
function tree(model,path,output){
 let lines='',nodes='',lookup=[],rootNode=model.body[0];
 function descend(n,x,y,width){
  lookup.push(n);
  const leaf=n.kind==='return',active=path.has(n);
  let label=leaf?n.value.literal.value+'%':n.predicate.op==='EQ'?'Member?':'≥ $'+(Number(n.predicate.right.literal.value)/100).toFixed(2);
  nodes+=node(x,y,leaf?54:width>150?116:89,label,active,leaf);
  if(!leaf){
   const same=n.then[0].kind==='return'&&n.else[0].kind==='return'&&n.then[0].value.literal.value===n.else[0].value.literal.value;
   if(same){
    lookup.push(n.then[0],n.else[0]);
    lines+=edge(x,y,x,193,active);
    nodes+=node(x,193,54,n.then[0].value.literal.value+'%',active,true);
   }else for(const [side,sign] of [['then',-1],['else',1]]){
    const child=n[side][0],cx=x+sign*width/4,cy=child.kind==='return'?193:y+57;
    lines+=edge(x,y,cx,cy,path.has(child));
    descend(child,cx,cy,width/2)
   }
  }
 }
 descend(rootNode,195,23,384);
 graph.innerHTML=lines+nodes;
 graph.setAttribute('aria-label','Decision tree. Yes branches left, no branches right. Current output '+output+' percent.');
 el('caption').textContent='Yes ←   ·   '+(state.mode<2?'Repeated tests retained':'Simplified tree')+'   ·   → No';
 return lookup;
}
function view(){
 const {mode,total,member,flow,order,full}=state;
 el('money').value=String(total);el('member').value=String(member);
 el('rt').hidden=flow;el('flow').hidden=!flow;
 root.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.mode)===mode)));
 root.querySelectorAll('[data-order]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.order)===order)));
 el('explanation').hidden=flow;el('shared').hidden=!flow;
 el('other').textContent=flow?'Explore translation →':'Explore interacting flows →';
 el('heading').textContent=flow?'Two orders, one stock balance':'What survives translation?';
 el('tag').textContent=flow?'Controlled Inventory · Illustrative replay':'RT-1 · Decision tree replay';
 if(flow){
  let count=3,success=false;
  const seq=order?['Reserve A','Cancel A','Request B']:['Reserve A','Request B','Cancel A'];
  const events=seq.map((name,i)=>{
   if(name==='Reserve A')count-=3;
   if(name==='Cancel A')count+=3;
   if(name==='Request B'){success=count>0;if(success)count--}
   return [name,count]
  });
  el('events').innerHTML=events.map(([label,n],i)=>'<div class="order"><span>0'+(i+1)+'</span><b>'+label+'</b><em>'+n+' available</em></div>').join('');
  el('count').textContent=count;el('b').textContent=success?'Accepted':'Rejected';
  el('why').textContent=success?'A releases three books before B requests one. B receives one and two remain.':'B requests a book while A holds all three. Cancelling A restores the stock, but B must retry.';
  graph.innerHTML=edge(275,60,275,172,false)+events.map(([label,n],i)=>edge(90,60+i*56,275,60+i*56,true)+node(90,60+i*56,130,label,true)+node(275,60+i*56,130,n+' available',true,true)).join('')+ '<text x="90" y="21" text-anchor="middle" fill="#d2e6db">Event</text><text x="275" y="21" text-anchor="middle" fill="#d2e6db">Shared stock</text>';
  graph.setAttribute('aria-label',el('why').textContent);el('caption').textContent='Three books · '+(success?'B succeeds':'B fails');return;
 }
 const path=new Set(), value=run(models[mode],total,member,path),want=expected(total,member);
 const lookup=tree(models[mode],path,value);
 const used=sourceLines[mode].filter((_,i)=>path.has(lookup[i]));
 el('code').replaceChildren();
 files[mode].forEach((line,i)=>{
  if(!full&&!used.includes(i+1))return;
  const span=document.createElement('span'),num=document.createElement('b');
  num.textContent=i+1;span.append(num,document.createTextNode(line));if(used.includes(i+1))span.className='lit';
  el('code').append(span);
 });
 el('file').textContent=names[mode]+(full?'':' · path');el('expand').textContent=full?'Path only':'Full source';
 el('expect').textContent=want+'%';el('actual').textContent=value+'%';
 el('actual').className=value===want?'':'bad';
 el('check').className='result'+(failures[mode]?' bad':'');
 el('check').textContent=(40004-failures[mode]).toLocaleString('en-US')+' / 40,004 checks passed'+(failures[mode]?' · '+failures[mode]+' failed':'');
 el('note').textContent=mode===3?'The threshold moved to $100.01. Both customer types fail at exactly $100.00.':mode===2?'Removing two redundant decisions preserves every tested result.':total<10000?'Below $100, the member check determines the discount.':'The highlighted path checks the same threshold twice. Both outcomes of the second check give the same discount.';
 el('defect').textContent=mode===3?'Restore the rule':'Introduce a 1¢ defect';
}
function update(patch){
 Object.assign(state,patch);view();
}
root.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>update({mode:Number(b.dataset.mode)}));
root.querySelectorAll('[data-order]').forEach(b=>b.onclick=()=>update({order:Number(b.dataset.order)}));
el('expand').onclick=()=>update({full:!state.full});
el('money').onchange=e=>update({total:Number(e.target.value)});
el('member').onchange=e=>update({member:Number(e.target.value)});
el('other').onclick=()=>update({flow:!state.flow});
el('defect').onclick=()=>update({mode:state.mode===3?2:3,total:10000});
 el('run').onclick=()=>{const target=el(state.flow?'flow':'rt').querySelector('[aria-pressed="true"]');target.focus({preventScroll:true});el('heading').scrollIntoView({block:'start'})};
view();
})();
