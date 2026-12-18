type Row = Record<string,any>

export function Report({run}:{run:Row}) {
 const events:Row[]=run.events
 if(!events.length)return null
 const metric=run.plan.model.startsWith('Stay')?'MAE in days':'Cross-entropy'
 const values=events.map(e=>e.validation)
 const low=Math.min(...values), high=Math.max(...values)
 const points=values.map((v,i)=>[12+i*536/Math.max(values.length-1,1),
    100-80*(v-low)/(high-low||1)])
 const csv=[['attempt','version','decision',metric,'seconds','sites','cpu_seconds','rss_mib','upload_bytes','download_bytes','max_cumulative_epsilon'],
   ...events.map(e=>[e.attempt,e.version,e.decision,e.validation,e.seconds,
    Object.keys(e.shares).length,e.cpu_seconds,e.rss_mib,e.upload,e.download,run.plan.noise?Math.max(0,...Object.values<number>(e.epsilon)):''])]
 const card=['Meridian synthetic model card',run.plan.model,'Global version '+run.version,
   'FedAvg with registered training counts and site norm cap 1.',
   'Independent validation on 1000 synthetic cases. '+metric+'.',
   'Validation belongs to each recorded attempt. Rollbacks can change the active version.',
   run.plan.noise?'Private training only. Delta 1e-6. Noise multiplier '+run.plan.noise:'Ordinary training. No DP.',
   'Individual updates visible to coordinator. No clinical validation.'].join('\n')
 return <section>
  <h3>Validation by attempt</h3>
  <small>{metric} / lower is better / best {low.toFixed(4)}</small>
  <svg viewBox="0 0 560 130" style={{display:'block',maxWidth:650,width:'100%'}} aria-label="Validation history">
   {[20,60,100].map(y=><path key={y} d={'M12 '+y+'H548'} stroke="currentColor" opacity=".12"/>)}
   <polyline fill="none" stroke="#16a899" strokeWidth="3" points={points.map(p=>p.join(',')).join(' ')}/>
   {points.map(([x,y],i)=><g key={i}><circle cx={x} cy={y} r="5" fill={events[i].decision==='accepted'?'#079585':'#db6546'}>
     <title>Attempt {i+1} / {values[i].toFixed(5)}</title></circle>
     <text x={x} y="124" textAnchor="middle" fontSize="11" fill="currentColor">{i+1}</text></g>)}
  </svg>
  <a download={run.id+'.csv'} href={'data:text/csv;charset=utf-8,'+encodeURIComponent(csv.map(r=>r.join(',')).join('\n'))}>Metrics CSV</a>
  <a download={run.id+'.txt'} href={'data:text/plain;charset=utf-8,'+encodeURIComponent(card)}>Model card</a>
  <button onClick={()=>window.print()}>Print / PDF</button>
 </section>
}

export function Research({runs}:{runs:Row[]}) {
 return <article style={{overflowX:'auto'}}><h2>Privacy and validation</h2>
 <p>Compare within a task. Validation scores use independent synthetic cases.
 Epsilon is the highest cumulative site expenditure reported in that study at delta 0.000001.
 Local test performance stays at each hospital.</p>
 <table style={{width:'100%',textAlign:'left',borderSpacing:12}}><thead><tr>
 {['Study','Model','Training','Attempts','Validation','Epsilon','Bytes'].map(s=><th key={s}>{s}</th>)}
 </tr></thead><tbody>{runs.filter(r=>r.events.length).map(r=>{
  const e=r.events.at(-1)
  const costs=r.events.flatMap((event:Row)=>Object.values<number>(event.epsilon))
  return <tr key={r.id}><td>{r.id.slice(0,6)}</td><td>{r.plan.model}</td>
  <td>{r.plan.pretrain?'Pretrained DP':r.plan.noise?'DP':'Ordinary'}</td>
  <td>{r.events.length}</td><td>{e.validation.toFixed(4)} {r.plan.model.startsWith('Stay')?'days':'loss'}</td>
  <td>{r.plan.noise&&costs.length?Math.max(...costs).toFixed(3):'N/A'}</td><td>{r.bytes}</td></tr>
 })}</tbody></table></article>
}
