const state=document.querySelector('#status');
const panel=document.querySelector('#payload');
const base=location.pathname.split('/').pop().split('.')[0];
const pending=new Map();
let nextId=0;
function ready(message){
 state.textContent=message;
 document.querySelector("#submit").disabled=false;
 state.dataset.ready='yes';
}
function fail(reason){
 console.error(reason);
 delete state.dataset.ready; document.querySelector("#submit").disabled=true; state.dataset.failed="yes";
 state.textContent='Unable to load. Check your connection and reload the page.';
 for(const pair of pending.values()) pair.reject(Error('Reload and try again.'));
 pending.clear();
}
let worker;
if(document.body.dataset.engine==='server'){
 ready('Ready · Python server');
}else{
 const rev = new URL(document.currentScript.src).searchParams.get('v');
 worker=new Worker('engine.js?v='+encodeURIComponent(rev)+'&project='+base);
 worker.onerror=fail;
 worker.onmessage=({data})=>{
  if(data.ready)return ready('Ready · Python in this tab');
  if(data.status){state.textContent=data.status;return}
  if(!data.id)return fail(data.error);
  const item=pending.get(data.id);
  pending.delete(data.id);
  if(data.error){console.error(data.error);item.reject(Error('Request failed. Please reload.'))}
  else item.resolve(new Response(JSON.stringify(data.body),{status:data.code}));
 };
}
async function requestAPI(path,options){
 const response=worker?await new Promise((resolve,reject)=>{
  const id=++nextId;
  pending.set(id,{resolve,reject});
  worker.postMessage({id,path,payload:options.body});
 }):await fetch(path,options);
 const value=await response.clone().json();
 panel.textContent='POST '+path+'  ·  HTTP '+response.status+'\n\n'+JSON.stringify(JSON.parse(options.body),null,2)+'\n\n'+JSON.stringify(value,null,2);
 return response;
}
