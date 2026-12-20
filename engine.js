const cdn = 'https://cdn.jsdelivr.net/pyodide/v0.29.3/full/';
const project = new URL(self.location).searchParams.get('project');
const asset = async file => {
 const response=await fetch(file, {cache:'no-cache'});
 if(!response.ok) throw new Error('Failed to load '+file);
 return response.text();
};
async function prepare(){
 postMessage({status:'Loading Python…'});
 importScripts(cdn+'pyodide.js');
 const runtime=await loadPyodide({indexURL:cdn});
 postMessage({status:project==='orders'?'Loading FastAPI and SQLite…':'Loading FastAPI and scikit-learn…'});
 await runtime.loadPackage(['fastapi',project==='orders'?'sqlite3':'scikit-learn']);
 const file={routing:'examples.csv',assistant:'shop.txt'}[project];
 if(file) runtime.FS.writeFile('/home/pyodide/'+file,await asset(file));
 const source=await asset(project+'.py');
 runtime.FS.writeFile('/home/pyodide/service.py',source);
 postMessage({status:'Preparing the API…'});
 await runtime.runPythonAsync(`
import json
from service import app
import httpx
async def invoke(path, payload):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://lab") as client:
        result = await client.post(path, json=json.loads(payload))
        return json.dumps([result.status_code, result.json()])
`);
 const invoke=runtime.globals.get('invoke');
 self.onmessage=async ({data})=>{
  try{
   const [code,body]=JSON.parse(await invoke(data.path,data.payload));
   postMessage({id:data.id,code,body});
  }catch(e){postMessage({id:data.id,error:String(e)})}
 };
 postMessage({ready:true});
}
prepare().catch(e=>postMessage({error:String(e)}));
