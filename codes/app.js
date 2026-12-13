'use strict'
const $ = id => document.getElementById(id)
const key = 'zoo-studio-v1'
const db = JSON.parse(localStorage.getItem(key)||'{}')
let ideas, voices, current, slide=0, custom=null, dirty=false, invalid=false
const images={},portraits={}
const logo=new Image()
logo.src='/logo.jpeg'
const button=(label,action,parent,cls='')=>{
  const b=document.createElement('button')
  b.textContent=label
  b.onclick=action
  b.className=cls
  $(parent).append(b)
}
const message=s=>$('msg').textContent=s
const time=d=>new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16)
const fields=['copy','caption','pose','date']
const parts=()=>$('copy').value.split('\n').map(x=>x.trim()).filter(Boolean)
const words=s=>new Set(s.toLowerCase().match(/[a-z0-9]+/g)||[])
function similarity(a,b){
  const A=words(a),B=words(b)
  return [...A].filter(x=>B.has(x)).length / Math.max(1,new Set([...A,...B]).size)
}
function defaults(x){
  const tag={Picture:'',Carousel:'Swipe through →',Reel:''}[x.fmt]
  return {...x,copy:x.parts.join('\n'),caption:x.title+'. '+tag+'\n\n#TheUnfilteredZoo #'+x.cast,date:'',status:'Draft'}
}
function filtered(){
  const q=$('query').value.toLowerCase().trim()
  return ideas.filter(x=>['fmt','cast','mood'].every(k=>!$(k).value||x[k]===$(k).value)
    && [x.id,x.title,x.parts.join(' '),db[x.id]?.copy].join(' ').toLowerCase().includes(q))
}
function list(){
  const hits=filtered()
  $('results').replaceChildren()
  $('total').textContent=hits.length+' ideas'
  for(const x of hits)button(x.id+' · '+x.title+'\n'+x.cast+' / '+x.fmt,()=>openIdea(x),'results',x===current?'selected':'')
}
function openIdea(x){
  if(dirty&&!confirm('Discard unsaved changes?'))return
  current=x
  slide=0
  custom=portraits[x.id]||null
  dirty=false
  for(const k of ['portrait','topic','reply'])$(k).value=''
  const data=db[x.id]||defaults(x)
  for(const k of fields)$(k).value=data[k]
  $('title').textContent=x.title
  $('label').textContent=x.id+' / '+x.cast+' / '+x.mood+' / '+x.fmt
  $('note').textContent=x.fmt==='Reel'?'Script and caption only. Record or edit the video separately.':'1080 × 1350 PNG. Check the portrait against the art direction.'
  message('')
  list()
  refresh()
}
function paint(index){
  const canvas=$('art'),c=canvas.getContext('2d'),x=current
  const shade={Ginger:'#ffc57a',Coco:'#f4bf87',Rocky:'#e3b895',Pablo:'#efad9c',Leo:'#ffd66d',Frankie:'#c7d78a'}[x.cast]
  const g=c.createLinearGradient(0,0,350,1350)
  g.addColorStop(0,'#ffe9ce');g.addColorStop(1,shade)
  c.fillStyle=g;c.fillRect(0,0,1080,1350)
  c.drawImage(logo,340,40,400,98)
  c.fillStyle='#311b12';c.textAlign='center';c.textBaseline='middle'
  let lines=x.fmt==='Picture'?parts():[parts()[index]||'']
  let size=88,rows=[],height=0
  for(;size>=34;size-=2){
    c.font='bold '+size+'px Arial'
    rows=[]
    for(const line of lines){
      let row=''
      for(const word of line.split(/\s+/)){
        if(row&&c.measureText(row+' '+word).width>924){rows.push(row);row=''}
        row+=(row?' ':'')+word
      }
      rows.push(row,'')
    }
    rows.pop()
    height=rows.reduce((s,r)=>s+size*(r?1.15:.34),0)
    if(height<=635&&rows.every(r=>c.measureText(r).width<=924))break
  }
  if(size<34)return false
  let y=490-height/2
  for(const row of rows){
    if(row)c.fillText(row,540,y+size*.58)
    y+=size*(row?1.15:.34)
  }
  const img=custom||images[x.cast]
  const ratio=custom?Math.min(img.width,img.height):img.width*.49
  const cx=custom?img.width/2:img.width*({Rocky:.44,Leo:.45,Coco:.43}[x.cast]||.47)
  const cy=custom?img.height/2:img.height*({Coco:.375,Rocky:.34,Leo:.34}[x.cast]||.345)
  c.save();c.beginPath();c.arc(540,1065,230,0,2*Math.PI)
  c.strokeStyle='#fff2dc';c.lineWidth=22;c.stroke();c.clip()
  c.drawImage(img,cx-ratio/2,cy-ratio/2,ratio,ratio,310,835,460,460)
  c.restore()
  if(x.fmt==='Carousel'){c.font='bold 34px Arial';c.fillText((index+1)+' / '+parts().length,948,1250)}
  return true
}
function refresh(){
  const n=parts().length,fmt=current.fmt
  const count=fmt==='Picture'?1:n
  slide=Math.max(0,Math.min(slide,count-1))
  $('pager').replaceChildren()
  let fits=true
  for(let i=0;i<Math.min(count,8);i++){
    if(!paint(i))fits=false
    if(count>1)button(String(i+1),()=>{slide=i;refresh()},'pager',slide===i?'selected':'')
  }
  paint(slide)
  const issues=[]
  if(!n||n>8||(fmt==='Carousel'&&n<2)||(fmt==='Reel'&&n!==3))issues.push('Use 1–8 lines, at least two for carousels and exactly three for Reels.')
  if(!fits)issues.push('Shorten the text to fit the frame.')
  if(!$('caption').value.trim()||$('caption').value.length>2200)issues.push('Use a caption up to 2,200 characters.')
  const dupe=ideas.find(x=>x!==current&&similarity(parts().join(' '),db[x.id]?.copy||x.parts.join(' '))>.78)
  if(dupe)issues.push('Very similar to '+dupe.id+'. Try a different angle.')
  if(db[current.id]?.custom&&!custom)issues.push('Reattach your custom portrait before exporting.')
  invalid=issues.length>0
  $('checks').textContent=issues.join(' ')
  const status=dirty?'Unsaved':db[current.id]?.status||'Draft'
  $('status').textContent=status
  $('export').disabled=invalid||!['Approved','Posted'].includes(status)
  $('posted').disabled=status!=='Approved'
  $('approve').disabled=invalid||status==='Posted'
  for(const k of [...fields,'portrait','apply','save','ai'])$(k).disabled=status==='Posted'
}
function persist(){
  localStorage.setItem(key,JSON.stringify(db))
  queue()
}
function save(status){
  if(status!=='Draft'&&invalid)return
  db[current.id]={...current,...Object.fromEntries(fields.map(k=>[k,$(k).value])),status,custom:!!custom}
  if(custom)portraits[current.id]=custom
  dirty=false
  persist();refresh()
  message(custom?'Custom art lasts for this session only. Export before switching.':'Saved in this browser.')
}
function queue(){
  $('queue').replaceChildren()
  for(const x of Object.values(db).sort((a,b)=>a.date.localeCompare(b.date))){
    const due=x.status!=='Posted'&&x.date&&x.date<=time(new Date())
    button((due?'Due · ':'')+x.status+' / '+x.id+'\n'+x.title+'\n'+(x.date.replace('T',' ')||'No date'),()=>openIdea(ideas.find(i=>i.id===x.id)),'queue',due?'due':'')
  }
}
function plan(){
  if(dirty)return message('Save and export any custom artwork before planning.')
  const recent=Object.values(db).sort((a,b)=>a.date.localeCompare(b.date)).slice(-6)
  const candidates=filtered().filter(x=>!db[x.id])
  const used=new Set(Object.values(db).map(x=>x.date.slice(0,10)))
  const next=new Date();next.setHours(18,0,0,0)
  if(next<=new Date())next.setDate(next.getDate()+1)
  const batch=[]
  for(let i=0;i<7&&candidates.length;i++){
    while(used.has(time(next).slice(0,10)))next.setDate(next.getDate()+1)
    function score(x){
      let cost=0
      recent.slice(-6).reverse().forEach((r,j)=>{
        cost+=((r.cast===x.cast?5:0)+(r.mood===x.mood?3:0)+(r.fmt===x.fmt?2:0)+4*similarity(r.copy,x.parts.join(' ')))/(j+1)
      })
      return cost
    }
    const best=candidates.map(x=>[x,score(x)]).sort((a,b)=>a[1]-b[1])[0][0]
    candidates.splice(candidates.indexOf(best),1)
    const d={...defaults(best),date:time(next),fresh:true}
    db[d.id]=d;recent.push(d);batch.push(best)
    next.setDate(next.getDate()+1)
  }
  persist()
  if(batch.length)openIdea(batch[0])
  message(batch.length+' drafts planned from current filters. Review before posting.')
}
function promptText(x=current,topic=$('topic').value,old=$('copy').value){
  return ['Write one original English Instagram '+x.fmt+' for The Unfiltered Zoo. Audience roughly 12–32, centered on 22.',
    voices[x.cast], 'Mood: '+x.mood+'. Situation: '+(topic||x.title),
    'Use one telling physical detail and one thought someone might text a friend but avoid saying out loud. No generic motivation, engagement bait, private names or copied memes. Let tender moments stay tender. Try three angles silently, return the strongest.',
    'Avoid repeating this draft: '+old.slice(0,1200),
    {Picture:'1–5 short lines, 32 words total maximum, one surprising last line.',Carousel:'3–5 slides, one line per slide, change the meaning on the final swipe.',Reel:'Exactly 3 beats. Include [action] and spoken lines. Open, turn, hold.'}[x.fmt],
    'Return ONLY JSON with keys "parts" (array of strings), "pose" (expression, gesture, prop, logo clear at top), "caption" (one fresh English aside plus up to three relevant hashtags).'].join('\n')
}
function validDraft(d){
  return Array.isArray(d.parts)&&d.parts.length>0&&d.parts.length<=8&&
    d.parts.every(p=>typeof p==='string'&&p.trim()&&!p.includes('\n'))&&
    typeof d.pose==='string'&&typeof d.caption==='string'
}
async function batch(){
  const report=$('progress')
  if(dirty){report.textContent='Save your active edit first.';return}
  const pending=Object.values(db).filter(x=>x.fresh&&x.status==='Draft'&&x.date)
    .sort((a,b)=>a.date.localeCompare(b.date)).slice(0,7)
  if(!pending.length){report.textContent='Use Plan 7 days to add untouched drafts first.';return}
  $('batch').disabled=true
  let done=0
  try{
    for(const item of pending){
      report.textContent='Drafting '+item.id+' on this computer…'
      const draft=await (await post('/generate',{prompt:promptText(item,item.title,item.copy)})).json()
      if(!validDraft(draft)||db[item.id]!==item||(current.id===item.id&&dirty))continue
      const copy=draft.parts.join('\n')
      if(ideas.some(x=>similarity(copy,db[x.id]?.copy||x.parts.join(' '))>.78))continue
      db[item.id]={...item,copy,pose:draft.pose,caption:draft.caption,fresh:false}
      persist()
      if(current.id===item.id)openIdea(current)
      done++
    }
    report.textContent=done+' new drafts saved. Edited, repetitive or invalid suggestions skipped. Check each before approval.'
  }catch{report.textContent=done+' saved. Check Ollama and qwen2.5:3b. Remaining ideas still available.'}
  finally{$('batch').disabled=false}
}
function apply(){
  try{
    const d=JSON.parse($('reply').value.trim().replace(/^\x60{3}json\n/,'').replace(/\x60{3}$/,''))
    if(!validDraft(d))throw Error()
    $('copy').value=d.parts.join('\n');$('pose').value=d.pose;$('caption').value=d.caption
    dirty=true;refresh();message('Review the new version before saving.')
  }catch{message('Expected JSON with parts, pose and caption. Existing copy unchanged.')}
}
async function post(url,data){
  const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
  if(!r.ok)throw Error()
  return r
}
async function generate(){
  const x=current
  message('Waiting for Ollama on this computer…')
  try{
    const r=await post('/generate',{prompt:promptText()})
    const s=await r.text()
    if(x!==current)return
    $('reply').value=s
    message('Local draft ready. Click Review draft to preview it.')
  }catch{message('Local AI unavailable. Start Ollama with qwen2.5:3b or use Copy ChatGPT prompt.')}
}
async function pack(){
  const x=current,imgs=[]
  try{
    if(x.fmt!=='Reel'){
      for(let i=0;i<(x.fmt==='Picture'?1:parts().length);i++){
        if(!paint(i))throw Error()
        imgs.push($('art').toDataURL().split(',')[1])
      }
      paint(slide)
    }
    const r=await post('/pack',{images:imgs,brief:[x.id,x.cast,x.fmt,$('date').value,$('pose').value,...parts()].join('\n'),caption:$('caption').value})
    const link=document.createElement('a')
    link.href=URL.createObjectURL(await r.blob());link.download=x.id+'-'+x.fmt+'.zip'
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000)
  }catch{message('Export failed. Check the server and image size.')}
}
async function init(){
  const bank=await (await fetch('/library')).json()
  ideas=bank.ideas; voices=bank.voices
  for(const k of ['fmt','cast','mood']){
    for(const s of [...new Set(ideas.map(x=>x[k]))].sort())$(k).add(new Option(s,s))
    $(k).onchange=list
  }
  for(const name of Object.keys(voices)){
    const img=new Image();img.src='/'+name;images[name]=img
  }
  await Promise.all([logo,...Object.values(images)].map(i=>i.decode()))
  $('query').oninput=list
  for(const k of fields)$(k).oninput=()=>{dirty=true;refresh()}
  $('portrait').onchange=async()=>{
    const f=$('portrait').files[0],x=current
    if(!f)return
    try{
      const img=await createImageBitmap(f)
      if(current!==x)return
      custom=img;dirty=true;refresh()
    }catch{message('Choose a valid PNG, JPEG or WebP.')}
  }
  $('save').onclick=()=>save('Draft')
  $('approve').onclick=()=>save('Approved')
  $('posted').onclick=()=>{if(confirm('Already uploaded on Instagram? This locks the entry.'))save('Posted')}
  $('prompt').onclick=async()=>{
    try{await navigator.clipboard.writeText(promptText());message('Paste into ChatGPT, then bring the JSON back here.')}
    catch{$('reply').value=promptText();message('Copy the prompt from the box.')}
  }
  $('ai').onclick=generate;$('apply').onclick=apply
  $('batch').onclick=batch;$('week').onclick=plan;$('export').onclick=pack
  queue();setInterval(queue,60000)
  openIdea(ideas.find(x=>x.id==='Z076')||ideas[0])
  window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=true}})
}
init().catch(()=>message('Could not load the studio. Check the repository assets and local server.'))

