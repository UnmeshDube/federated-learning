export function StudyOptions(){
 return <details>
  <summary>Population and training settings</summary>
  <div className="grid">
   <label>Population<select name="profile"><option value="mixed">Site-specific</option>
    <option value="iid">IID / shared distribution</option></select></label>
   <label>Synthetic seed<input name="seed" type="number" min="0" max="1000000" defaultValue="42" required/></label>
   <label>Readmission log odds shift<input name="imbalance" type="number" min="-1" max="1" step=".1" defaultValue="0" required/></label>
   <label>Round deadline (seconds)<input name="timeout" type="number" min="1" max="60" defaultValue="15" required/></label>
   <label>Learning rate<input name="rate" type="number" min=".001" max=".3" step=".001" defaultValue=".1" required/></label>
   <label>DP clipping norm<select name="clip"><option>1</option><option>0.75</option><option>0.5</option></select></label>
  </div>
  <p>Keep seed, profile, roster and schedule fixed when comparing studies.
  The site ledger accumulates all private runs. A new seed does not reset it.</p>
 </details>
}

export function options(form:FormData){
 return {timeout:Number(form.get('timeout')),seed:Number(form.get('seed')),iid:form.get('profile')==='iid',
  imbalance:Number(form.get('imbalance')),rate:Number(form.get('rate')),clip:Number(form.get('clip'))}
}

type Study = Record<string,any>
function comparable(r:Study){
 const p=r.plan
 if(!p.noise||p.fault||r.status!=='Finished'||r.version!==p.rounds||r.events.length!==p.rounds)return ''
 const sites=[...p.roster].sort().join(',')
 if(r.events.some((e:Study)=>e.decision!=='accepted'||Object.keys(e.shares).sort().join(',')!==sites))return ''
 return JSON.stringify([p.model,p.seed,p.iid,p.imbalance,sites,p.steps,p.rounds,p.rate,p.noise,p.clip])
}

export function Pairs({runs}:{runs:Study[]}){
 const candidates=runs.filter(r=>r.plan.roster&&r.plan.clip&&comparable(r))
 const pairs=candidates.filter(r=>r.plan.pretrain).map(r=>{
  const control=candidates.find(c=>!c.plan.pretrain&&comparable(c)===comparable(r))
  if(!control)return null
  const change=r.events.at(-1).validation-control.events.at(-1).validation
  return <p key={r.id}>{r.plan.model} / {r.id.slice(0,6)} vs {control.id.slice(0,6)}
   <br/>Pretrained minus standard validation {change.toFixed(5)} {r.plan.model.startsWith('Stay')?'days':'loss'}
   <br/>{r.plan.rounds*r.plan.steps} private steps per site at 5% sampling, noise {r.plan.noise}, clip {r.plan.clip}</p>
 }).filter(Boolean)
 return <article><h2>Matched privacy comparisons</h2>
 <p>One run with independent synthetic pretraining versus the latest matching standard run.
 Identical privacy mechanisms per study. Both count toward cumulative spending.
 Negative changes indicate lower validation error.</p>
 {pairs.length?pairs:<p>Run standard DP at noise 1.5 and pretrained DP with identical settings and full participation to see a comparison.</p>}
 </article>
}
