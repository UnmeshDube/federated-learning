import {StudyOptions,options,Pairs} from './StudyOptions'
import {Report,Research} from './reports'
import {useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Activity, ArrowUpRight, ShieldCheck, Moon, LogOut, Building2, Network} from 'lucide-react'
import './style.css'

type Data = Record<string,any>
function metrics(values:Data={}){
 return <div className="stats">{Object.entries(values).map(([key,value])=>
 <div key={key}><small>{key}</small><strong>{typeof value==='number'?+value.toFixed(4):value}</strong></div>)}</div>
}
function App(){
 const [info,I]=useState<Data>(),[data,D]=useState<Data>(),[error,E]=useState('')
 const [model,M]=useState('Readmission'),[busy,B]=useState(false),[result,R]=useState('')
 const [audit,A]=useState<Data[]>([])
 const [source,S]=useState(''),[roster,L]=useState([1,2,3,4,5])
 const [tab,T]=useState('Overview'),[dark,H]=useState(false)
 async function api(action:string,body:Data={}){
   const res=await fetch('/api/'+action,{method:'POST',headers:{'Content-Type':'application/json',
    Authorization:'Bearer '+sessionStorage.token},body:JSON.stringify(body)})
   if(res.status===401){sessionStorage.removeItem('token');D(undefined)}
   if(!res.ok)throw Error(res.status===401?'Check your credentials or sign in again.':'Request failed. Check the settings and model availability.')
   return res.json()
 }
 async function refresh(){
   if(sessionStorage.token)D(await api('status',{model}))
 }
 async function act(action:string,body:Data={}){
   B(true); E('')
   try{
    const r=await api(action,action==='login'?body:{model,...body})
    if(action==='audit')A(r)
    if(action==='login')sessionStorage.token=r.token
    if(action==='logout'||action==='rotate'){sessionStorage.clear();A([]);D(undefined);T('Overview');R('')}
    if(action==='predict')R(model.startsWith('Stay')?r.value.toFixed(2)+' days':(100*r.value).toFixed(1)+'% readmission risk')
    if(action==='create')T('Studies')
    await refresh()
   }catch(e){E(String(e))}finally{B(false)}
 }
 useEffect(()=>{fetch('/api/info').then(r=>r.json()).then(I).catch(()=>E('Service unavailable'))},[])
 useEffect(()=>{const tick=()=>refresh().catch(e=>E(String(e)));tick()
  const timer=setInterval(tick,2500);return()=>clearInterval(timer)},[model])
 if(!info)return <main>{error||'Connecting to Meridian...'}</main>
 const hospital=!!info.site, admin=data?.role==='admin'
 const brand=<h2><Activity/> Meridian</h2>
 const picker=<label>Prediction model<select value={model} onChange={e=>{M(e.target.value);R('');S('')}}>
 {info.models.map((m:string)=><option key={m}>{m}</option>)}</select></label>
 const nav=hospital?['Overview','Training','Studies','Prediction','Privacy']:['Overview','Studies','Research','Security']
 nav.push('Health')
 if(admin||hospital)nav.push('Audit')
 const links=(data?.names??info.names).map((n:string,i:number)=><a key={i} href={'http://127.0.0.1:'+(9210+i)} target="_blank" rel="noreferrer">
 {n}<ArrowUpRight size={15}/></a>)
 if(!data)return <section className="landing"><article>{brand}<small>Federated healthcare research</small>
 <h1>Shared learning.<br/>Local records.</h1><p>Train across connected hospitals and measure how collaboration changes outcomes for each site.</p>
 <div className="links">{links}</div></article>
 <form onSubmit={e=>{e.preventDefault();act('login',Object.fromEntries(new FormData(e.currentTarget)))}}>
 <Building2/><h2>{info.name}</h2><label>Account<select name="role">{(hospital?['hospital']:['admin','researcher','viewer']).map(r=><option key={r}>{r}</option>)}</select></label>
 <label>Local access key<input type="password" name="password" required autoComplete="current-password"/></label>
 <button disabled={busy}>Sign in</button><p role="alert">{error}</p><small>Synthetic data only</small></form></section>
 const runs:Data[]=data.runs, last=runs[0],history:Data[]=data.history||[]
 return <section className={dark?'shell dark':'shell'}><aside>{brand}<small>{data.role} workspace</small>
 {nav.map(n=><button key={n} className={tab===n?'active':''} onClick={()=>{T(n);if(n==='Audit')act('audit')}}>{n}</button>)}
 <footer><ShieldCheck/> Synthetic research<br/>No clinical use</footer></aside>
 <main><header><span>{info.name}</span><button title="Toggle theme" onClick={()=>H(!dark)}><Moon size={17}/></button>
 <button onClick={()=>act('logout')}><LogOut size={16}/> Sign out</button></header>
 <small>Workspace / {tab}</small><h1>{tab==='Overview'?(hospital?'Hospital overview':'Federation overview'):tab}</h1>
 {error&&<p role="alert">{error}</p>}{busy&&<p>Processing request...</p>}
 {tab==='Health'&&data.resources&&<article><h2>Service health</h2>
 <p>Measurements for this service process, including requests outside training.</p>
 {(admin||hospital)&&<details><summary>Rotate my access key</summary>
 <p>All sessions for this role will expire. Read the replacement from .local/{info.site}/{data.role} on this machine.</p>
 <form onSubmit={e=>{e.preventDefault()
 if(window.confirm('Replace this key and sign out all sessions for this role?'))
 act('rotate',{current:new FormData(e.currentTarget).get('current')})}}>
 <label>Current key<input name="current" type="password" autoComplete="current-password" required/></label>
 <button disabled={busy}>Replace key and sign out</button></form></details>}
 {metrics({'Resident MiB':data.resources.rss_mib,'CPU seconds':data.resources.cpu_seconds,
 'Uptime seconds':data.resources.uptime_seconds})}
 {!hospital&&runs.map(r=><div className="event" key={r.id}>
 <b>{r.plan.model} / {r.id}</b>
 {r.events.map((v:Data)=><p key={v.attempt}>Round {v.attempt} / {v.decision} / {v.seconds.toFixed(2)} s
 {v.upload!==undefined&&' / '+v.upload+' B up / '+v.download+' B down / '+v.cpu_seconds.toFixed(2)+' CPU s / '+v.rss_mib+' MiB'}</p>)}</div>)}
 </article>}
 {tab==='Audit'&&(admin||hospital)&&<article><h2>Recent service activity</h2>
 <button onClick={()=>act('audit')}>Refresh log</button>
 <a download="audit.json" href={'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(audit,null,2))}>Download audit</a>
 {audit.map((item,i)=><div className="node" key={i}>
 <small>{new Date(item.time*1000).toLocaleString()}</small>{item.role}<b>{item.event}</b></div>)}
 </article>}
 {tab==='Overview'&&<>{metrics(hospital?{'Training patients':data.train,'Test patients':data.test,'Local models':history.length,'Connection':data.online?'Online':'Offline'}:
 {'Online hospitals':data.nodes.filter(Boolean).length+' / '+data.nodes.length,'Studies':runs.length,'Latest version':last?.version??'-','Latest payload bytes':last?.bytes??0})}
 {hospital?<article><h2>Local dataset</h2>{picker}<p>Scaled means for the training split. One synthetic episode per patient.</p>
 {metrics(Object.fromEntries((model.startsWith('Stay')?['Age','Admissions','Conditions','Emergency']:['Age','Admissions','Stay','Conditions']).map((k,i)=>[k,data.means[i]])))}
 <button onClick={()=>act('toggle')}>{data.online?'Disconnect':'Reconnect'}</button> <button onClick={()=>T('Training')}>Local training</button></article>:
 <article><h2><Network/> Hospital network</h2><p>Open a hospital in a separate tab to review invitations and local outcomes.</p>
 {data.nodes.map((on:boolean,i:number)=><div className="node" key={i}><Building2/>{links[i+1]}<span>{data.counts?.[i]} patients</span><b>{on?'Online':'Offline'}</b></div>)}</article>}</>}
 {hospital&&tab==='Privacy'&&<article>{metrics({'Cumulative epsilon':data.epsilon,'Limit':data.budget??8,'Delta':'0.000001','Max clip norm':1})}
 <form onSubmit={e=>{e.preventDefault();act('budget',{budget:Number(new FormData(e.currentTarget).get('limit'))})}}>
 <label>Site ceiling for future private updates (0 to 8)
 <input name="limit" type="number" step="0.01" min="0" max="8" defaultValue={data.budget??8} required/></label>
 <button disabled={busy}>Save ceiling</button></form>
 <h3>Reserved mechanisms</h3>
 {data.mechanisms?.map(([noise,q,steps]:number[],index:number)=>
 <p key={index}>{steps} steps / sampling {q*100}% / noise multiplier {noise}</p>)}
 <p>Opacus RDP accounting covers private model updates only. The coordinator sees individual updates. Local diagnostics and ordinary training are outside this accounting.</p></article>}
 {hospital&&tab==='Training'&&<><article>{picker}<button disabled={busy} onClick={()=>act('train',{steps:100})}>Train locally</button> 100 steps / non-private</article>
 {history.map((r,i)=><article key={i}><h2>{r.model}</h2><p>{r.steps} steps {r.seconds&&'/ '+r.seconds.toFixed(2)+' s'}</p>{metrics(r.metrics)}</article>)}</>}
 {hospital&&tab==='Prediction'&&<article>{picker}<form onSubmit={e=>{e.preventDefault();act('predict',{run:source,inputs:Array.from(new FormData(e.currentTarget).values()).map(Number)})}}>
 <label>Model source<select value={source} onChange={e=>{S(e.target.value);R('')}}>
 <option value="">Latest standalone model</option>
 {runs.filter(r=>r.plan.model===model&&r.version>0).map(r=><option key={r.id} value={r.id}>
 {r.plan.noise?'Private':'Ordinary'} global v{r.version} / {r.id}</option>)}</select></label>
 <p>Enter normalized synthetic inputs between 0 and 1. Predictions stay on this site.</p>
 {(model.startsWith('Stay')?['Age','Admissions','Conditions','Emergency']:['Age','Admissions','Stay','Conditions']).map(s=>
 <label key={s}>{s}<input name={s} type="number" min="0" max="1" step="0.01" defaultValue="0.25" required/></label>)}
 <button>Predict</button><h2>{result}</h2></form></article>}
 {admin&&tab==='Overview'&&data.nodes.length<10&&<article><details>
 <summary>Register another simulated hospital</summary>
 <p>Creates a permanent site slot, credentials and a new local process. Use fictional names.
 The key will be in .local/{data.nodes.length+1}/hospital. Allow time for startup.</p>
 <form onSubmit={e=>{e.preventDefault();const f=new FormData(e.currentTarget)
 act('register',{name:f.get('name'),patients:Number(f.get('patients'))})}}>
 <label>Hospital name<input name="name" required minLength={2} maxLength={60}/></label>
 <label>Patients<input type="number" name="patients" defaultValue="1000" min="500" max="2000" step="125" required/></label>
 <button disabled={busy}>Register hospital</button></form></details></article>}
 {tab==='Research'&&<><Pairs runs={runs}/><Research runs={runs}/></>}
 {admin&&['Overview','Security','Research'].includes(tab)&&<article><h2>New federation study</h2>
 <form onSubmit={e=>{e.preventDefault();const f=new FormData(e.currentTarget);act('create',{...options(f),roster,steps:Number(f.get('steps')),rounds:Number(f.get('rounds')),pretrain:f.get('noise')==='pre',noise:f.get('noise')==='pre'?1.5:Number(f.get('noise')),fault:f.get('fault')||'',target:Number(f.get('target')||1)})}}>
 <div className="grid">{picker}<label>Rounds<input name="rounds" type="number" min="1" max="20" defaultValue="3"/></label>
 <label>Local steps<input name="steps" type="number" min="1" max="200" defaultValue="10"/></label>
 <label>Training<select name="noise"><option value="0">Ordinary FedAvg</option><option value="1.5">Private / noise 1.5</option><option value="2">Private / noise 2</option><option value="pre">Pretrained DP / noise 1.5</option></select></label>
 {tab==='Security'&&<><label>Simulation<select name="fault">{data.faults.map((s:string)=><option key={s}>{s}</option>)}</select></label>
 <label>Site number<input name="target" type="number" min="1" max={data.nodes.length} defaultValue="1"/></label></>}</div>
 <StudyOptions/>
 <details><summary>Participants / {roster.length} selected</summary>
 {(data.names??info.names).slice(1).map((name:string,i:number)=><label key={name} style={{display:'flex'}}>
 <input style={{width:18}} type="checkbox" checked={roster.includes(i+1)} onChange={e=>L(e.target.checked?[...roster,i+1]:roster.filter(n=>n!==i+1))}/>{name}</label>)}</details>
 <br/><button disabled={busy||roster.length<2}>{roster.length===5?'Invite five hospitals':'Invite selected hospitals'}</button></form></article>}
 {['Studies','Research','Security'].includes(tab)&&!runs.length&&<article>No studies yet. Create an invitation from the federation office.</article>}
 {['Studies','Research','Security'].includes(tab)&&runs.map(r=><article key={r.id}>
 <small>{r.id} / {r.status}</small><h2>{r.plan.model} {r.plan.pretrain?' / pretrained ':''} {r.plan.fault}</h2>
 <p>{r.plan.rounds} rounds &middot; {r.plan.steps} steps &middot; {r.plan.noise?'DP noise '+r.plan.noise:'Non-private'} &middot; quorum {Math.floor((r.plan.roster?.length??5)/2)+1} of {r.plan.roster?.length??5}</p>
 <p>{r.plan.iid?'IID':'Site-specific'} / seed {r.plan.seed??42} / rate {r.plan.rate??.1} {r.plan.noise>0&&(' / clip '+(r.plan.clip??1))}</p>
 {hospital?<><p>Participating sends model changes and training privacy expenditure to the coordinator.</p>
 <button onClick={()=>act('accept',{run:r.id})}>Accept</button> <button onClick={()=>act('decline',{run:r.id})}>Decline</button>
 {r.metrics&&<><h3>Global v{r.version}</h3>{metrics(r.metrics)}<h3>Local baseline / {r.baseline_steps??0} steps</h3>{r.local_metrics?metrics(r.local_metrics):<p>No paired baseline available</p>}</>}</>:
 <>{admin&&<button disabled={busy||r.status==='Running'} onClick={()=>act('start',{run:r.id})}>{r.status==='Paused'?'Resume':'Start rounds'}</button>}
 {admin&&r.status!=='Running'&& <button onClick={()=>act('refresh',{run:r.id})}>Refresh invitations</button>}
 {r.status==='Running'&&<p>Current site {r.active_site??'pending'} {admin&&<>
 <button onClick={()=>act('pause',{run:r.id})}>Pause after round</button>
 <button onClick={()=>act('stop',{run:r.id})}>Stop after round</button></>}</p>}
 {r.answers&&<p>Last invitation check / {Object.entries(r.answers).map(([k,v])=>k+' '+v).join(' / ')}</p>}
 <a download={'study-'+r.id+'.json'} href={'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(r,null,2))}>Download JSON</a>
 <Report run={r}/><p>Version {r.version} / {r.bytes} payload bytes</p>
 {r.events.map((v:Data)=><div className="event" key={v.attempt}><b>Round {v.attempt} / {v.decision}</b>
 <p>Validation {v.validation.toFixed(4)} &middot; {v.seconds.toFixed(2)} s</p>
 <div className="bar">{Object.entries(v.shares).map(([k,n])=><span key={k} style={{width:Number(n)*100+'%'}}>{k} / {Math.round(Number(n)*100)}%</span>)}</div>
 <p>{v.rejected.join(', ')} {Object.entries(v.errors).map(([k,s])=>k+' '+s).join(', ')}</p>
 {r.plan.noise>0&&metrics(v.epsilon)}{admin&&v.version!==r.version&&<button onClick={()=>act('rollback',{run:r.id,version:v.version})}>Restore v{v.version}</button>}</div>)}</>}
 </article>)}</main></section>
}
createRoot(document.getElementById('root')!).render(<App/>)
