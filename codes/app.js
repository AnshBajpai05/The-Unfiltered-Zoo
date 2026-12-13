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
  return {...x,copy:x.parts.join('\n'),caption:(x.aside||asides[x.id]||x.title)+'\n\n#TheUnfilteredZoo #'+x.cast,date:'',status:'Draft'}
}
function filtered(){
  const q=$('query').value.toLowerCase().trim()
  return ideas.filter(x=>(!$('series').value||x.style===$('series').value)&&['fmt','cast','mood'].every(k=>!$(k).value||x[k]===$(k).value||(k==='cast'&&(x.twin||x.partner)===$(k).value))
    && [x.id,x.id.startsWith('S')?'siblings':'',x.title,x.parts.join(' '),db[x.id]?.copy].join(' ').toLowerCase().includes(q))
}
function list(){
  const hits=filtered()
  $('results').replaceChildren()
  $('total').textContent=hits.length+' ideas'
  for(const x of hits)button(x.id+' · '+x.title+'\n'+pairName(x)+' / '+x.fmt,()=>openIdea(x),'results',x===current?'selected':'')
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
  $('layout').parentElement.hidden=x.fmt!=='Picture'
  $('layout').parentElement.style.display=x.fmt==='Picture'?'block':'none'
  $('layout').value=data.layout||x.style||'card'
  $('title').textContent=x.title
  $('label').textContent=x.id+' / '+pairName(x)+' / '+x.mood+' / '+x.fmt
  $('portrait').parentElement.firstChild.textContent=x.twin?'Shared scene · landscape or square':'Replace portrait · square image for this session'
  $('note').textContent=x.twin?'Upload a scene with both characters. Default preview pairs their poster portraits.':x.fmt==='Reel'?'Script and caption only. Record or edit the video separately.':'1080 × 1350 PNG. Check the portrait against the art direction.'
  message('')
  desk()
  list()
  refresh()
}
function paint(index){
  const canvas=$('art'),c=canvas.getContext('2d'),x=current
  if(x.fmt==='Picture'&&$('layout').value==='horizon')return horizon(c,x)
  if(x.fmt==='Picture'&&['overlay','reaction'].includes($('layout').value))return overlay(c,x)
  if(x.twin)return twinFrame(c,x)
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
  const count=current.twin||fmt==='Picture'?1:n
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
  showNotes()
  $('checks').textContent=issues.join(' ')
  const status=dirty?'Unsaved':db[current.id]?.status||'Draft'
  $('status').textContent=status
  $('export').disabled=invalid||!['Approved','Posted'].includes(status)
  $('posted').disabled=status!=='Approved'
  $('approve').disabled=invalid||status==='Posted'
  for(const k of [...fields,'layout','portrait','apply','save','ai'])$(k).disabled=status==='Posted'
}
function persist(){
  localStorage.setItem(key,JSON.stringify(db))
  queue()
}
function save(status){
  if(status!=='Draft'&&invalid)return
  db[current.id]={...current,...Object.fromEntries(fields.map(k=>[k,$(k).value])),status,layout:$('layout').value,custom:!!custom}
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
        cost+=((x.style&&r.style===x.style?6:0)+(x.id[0]===r.id[0]&&x.id[0]!=='Z'?3:0)+(r.cast===x.cast?5:0)+(r.mood===x.mood?3:0)+(r.fmt===x.fmt?2:0)+4*similarity(r.copy,x.parts.join(' ')))/(j+1)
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
function promptText(x=current,topic=$('topic').value,old=$('copy').value,route=''){
  const style=x===current?$('layout').value:(x.layout||x.style)
  return ['Write one original English Instagram '+x.fmt+' for The Unfiltered Zoo. Audience roughly 12–32, centered on 22.',
    brief(x,route),style==='horizon'?'Quiet hope, grounded in a tiny action. No slogans. Avoid forcing a punchline.':style==='reaction'?'First person, one unflattering confession. The expression must contradict the excuse.':'',
    voices[x.cast],(x.twin||x.partner)?voices[x.twin||x.partner]:'',x.id.startsWith('S')?'Sibling POV skit. Keep both characters in the scene. No permanent family lore.':'', 'Mood: '+x.mood+'. Situation: '+(topic||x.title),
    'Use one telling physical detail and one thought someone might text a friend but avoid saying out loud. No generic motivation, engagement bait, private names or copied memes. Let tender moments stay tender. Try three angles silently, return the strongest.',
    'Avoid repeating this draft: '+old.slice(0,1200),
    {Siblings:'One short sibling POV caption. Let the shared reaction finish the joke.', 'Me & Twin':'One brief lowercase line starting with me and twin or us. Let their silent reaction finish the joke. Describe both in one scene with logo in the header.',Picture:'1–5 short lines, 32 words total maximum. End on the telling detail.',Carousel:'3–5 slides, one line per slide, change the meaning on the final swipe.',Reel:'Exactly 3 beats. Include [action] and spoken lines. Open, turn, hold.'}[x.fmt],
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
    if(d.takes)return compare(d.takes)
    if(!validDraft(d))throw Error()
    $('copy').value=d.parts.join('\n');$('pose').value=d.pose;$('caption').value=d.caption
    dirty=true;refresh();message('Review the new version before saving.')
  }catch{message('Use parts, pose and caption or three distinct takes. Existing copy unchanged.')}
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
      for(let i=0;i<(x.twin||x.fmt==='Picture'?1:parts().length);i++){
        if(!paint(i))throw Error()
        imgs.push($('art').toDataURL().split(',')[1])
      }
      paint(slide)
    }
    const r=await post('/pack',{images:imgs,brief:[x.id,pairName(x),x.fmt,$('date').value,$('pose').value,...parts()].join('\n'),caption:$('caption').value})
    const link=document.createElement('a')
    link.href=URL.createObjectURL(await r.blob());link.download=x.id+'-'+x.fmt+'.zip'
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000)
  }catch{message('Export failed. Check the server and image size.')}
}
async function init(){
  const bank=await (await fetch('/library')).json()
  ideas=bank.ideas.concat(twinIdeas,siblingIdeas,features); voices=bank.voices
  for(const k of ['fmt','cast','mood']){
    for(const s of [...new Set(ideas.map(x=>x[k]))].sort())$(k).add(new Option(s,s))
    $(k).onchange=list
  }
  for(const name of Object.keys(voices)){
    const img=new Image();img.src='/'+name;images[name]=img
  }
  await Promise.all([logo,...Object.values(images)].map(i=>i.decode()))
  writersRoom()
  $('series').onchange=list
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
  $('layout').onchange=()=>{dirty=true;refresh()}
  $('weeklyPrompt').onclick=copyWeek
  $('importBatch').onclick=importWeek
  $('batch').onclick=batch;$('week').onclick=plan;$('export').onclick=pack
  queue();setInterval(queue,60000)
  openIdea(ideas.find(x=>x.id==='Z076')||ideas[0])
  window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=true}})
}
function pairName(x){return (x.twin||x.partner)?x.cast+' + '+(x.twin||x.partner):x.cast}
const siblingIdeas=[
  {
    "id": "S001",
    "cast": "Ginger",
    "twin": "Rocky",
    "mood": "Dry",
    "title": "Door policy",
    "parts": [
      "my brother came into my room, turned the light on, looked at me and left the door open"
    ],
    "pose": "Ginger under a blanket, Rocky already halfway down the hall.",
    "aside": "A very productive visit.",
    "fmt": "Siblings"
  },
  {
    "id": "S002",
    "cast": "Leo",
    "twin": "Frankie",
    "mood": "Pride",
    "title": "The remote",
    "parts": [
      "being the oldest meant I got to pick what we watched until he learnt how to read “skip intro”"
    ],
    "pose": "Leo gripping the remote. Frankie pointing at the countdown.",
    "aside": "I used to tell him it was an ad.",
    "fmt": "Siblings"
  },
  {
    "id": "S003",
    "cast": "Coco",
    "twin": "Ginger",
    "mood": "Tender",
    "title": "The apology",
    "parts": [
      "my sister and I haven’t spoken since lunch but she just slid a plate of cut mango through the door"
    ],
    "pose": "Coco on the floor. One paw and a plate visible through the gap.",
    "aside": "She gave me the seed too.",
    "fmt": "Siblings"
  },
  {
    "id": "S004",
    "cast": "Frankie",
    "twin": "Rocky",
    "mood": "Awkward",
    "title": "The alibi",
    "parts": [
      "when Mum asks what time we got home and my brother starts with “which version did you hear”"
    ],
    "pose": "Frankie stares straight at Rocky. Rocky is still wearing one shoe.",
    "aside": "We were four minutes late.",
    "fmt": "Siblings"
  },
  {
    "id": "S005",
    "cast": "Pablo",
    "twin": "Leo",
    "mood": "Nostalgia",
    "title": "Shared room",
    "parts": [
      "we spent 15 years asking for separate rooms and now he calls me to sit on the phone while he folds laundry"
    ],
    "pose": "Pablo beside an empty bunk. Leo on a video call holding a fitted sheet.",
    "aside": "He still thinks I know how.",
    "fmt": "Siblings"
  },
  {
    "id": "S006",
    "cast": "Rocky",
    "twin": "Coco",
    "mood": "Chaos",
    "title": "Emergency meeting",
    "parts": [
      "me and my brother silently agreeing the broken fridge shelf was like that when we got here"
    ],
    "pose": "Both hold the shelf perfectly level as Mum walks past.",
    "aside": "Nobody move.",
    "fmt": "Siblings"
  },
  {
    "id": "S007",
    "cast": "Ginger",
    "twin": "Leo",
    "mood": "Wry",
    "title": "Family IT",
    "parts": [
      "my brother works in cybersecurity and still texts me “what’s the wifi password at home”"
    ],
    "pose": "Ginger looks up from her mug. Leo stands next to the router.",
    "aside": "It’s been his name since 2012.",
    "fmt": "Siblings"
  },
  {
    "id": "S008",
    "cast": "Coco",
    "twin": "Rocky",
    "mood": "Dry",
    "title": "Equal halves",
    "parts": [
      "when your sibling cuts the last slice and suddenly remembers you get to pick first"
    ],
    "pose": "Rocky squints at a sliver of pizza. Coco waits with a ruler.",
    "aside": "A brief introduction to fractions.",
    "fmt": "Siblings"
  },
  {
    "id": "S009",
    "cast": "Frankie",
    "partner": "Ginger",
    "mood": "Relief",
    "title": "Results day",
    "parts": [
      "[Frankie at the door] “Did Mum see my marks?”",
      "[Ginger] “Yes. I showed her mine from that year.”",
      "[Frankie exhales. Ginger] “You owe me a lot.”"
    ],
    "pose": "",
    "aside": "Older sister insurance.",
    "fmt": "Reel"
  },
  {
    "id": "S010",
    "cast": "Leo",
    "partner": "Rocky",
    "mood": "Awkward",
    "title": "Family pickup",
    "parts": [
      "[Leo outside school] “Don’t do anything embarrassing.”",
      "[Rocky nods. They walk past Leo’s friends in silence.]",
      "[Rocky, loudly] “Was that normal enough?”"
    ],
    "pose": "",
    "aside": "Almost.",
    "fmt": "Reel"
  },
  {
    "id": "S011",
    "cast": "Pablo",
    "partner": "Coco",
    "mood": "Tender",
    "title": "The new address",
    "parts": [
      "[Pablo moves into his first flat. Coco texts] “Send address.”",
      "[Doorbell. A single steel spoon arrives.]",
      "[Text] “Now stop saying you left your favourite one at home.”"
    ],
    "pose": "",
    "aside": "Check the drawer, top left.",
    "fmt": "Reel"
  },
  {
    "id": "S012",
    "cast": "Ginger",
    "partner": "Rocky",
    "mood": "Chaos",
    "title": "The charger",
    "parts": [
      "[Ginger] “Are you using my charger?” [Rocky] “No.”",
      "[She pulls the cable. Rocky’s phone slides slowly across the sofa.]",
      "[Rocky follows it without looking up] “I’m on 3%.”"
    ],
    "pose": "",
    "aside": "The cable gave him away.",
    "fmt": "Reel"
  }
]
const twinIdeas=[
  {
    "cast": "Frankie",
    "twin": "Ginger",
    "mood": "Drained",
    "title": "The long week",
    "parts": [
      "me and twin trying to remember if all that happened today or yesterday"
    ],
    "pose": "Both on a lakeside wall at dusk. Frankie still has his work badge on. Ginger watches a single duck.",
    "aside": "It’s Tuesday.",
    "fmt": "Me & Twin",
    "id": "T001"
  },
  {
    "cast": "Rocky",
    "twin": "Leo",
    "mood": "Chaos",
    "title": "The shortcut",
    "parts": [
      "me and bro watching the bus we got off to take a shortcut go past us again"
    ],
    "pose": "Rocky holds a folded map. Leo stares through the bus window at their empty seats.",
    "aside": "We waved.",
    "fmt": "Me & Twin",
    "id": "T002"
  },
  {
    "cast": "Pablo",
    "twin": "Coco",
    "mood": "Comfort",
    "title": "The driveway",
    "parts": [
      "me and twin 47 minutes after “text me when you get home”"
    ],
    "pose": "Parked outside Coco’s house. Both still strapped in, porch light on, takeaway bag empty.",
    "aside": "We live six minutes apart.",
    "fmt": "Me & Twin",
    "id": "T003"
  },
  {
    "cast": "Ginger",
    "twin": "Frankie",
    "mood": "Dry",
    "title": "Code review",
    "parts": [
      "us waiting for the senior dev to finish trying everything we said we already tried"
    ],
    "pose": "Two blank faces reflected in a dark monitor. A third mug sits by the keyboard.",
    "aside": "He’s restarting it now.",
    "fmt": "Me & Twin",
    "id": "T004"
  },
  {
    "cast": "Leo",
    "twin": "Rocky",
    "mood": "Awkward",
    "title": "The other section",
    "parts": [
      "me and twin after loudly explaining the answer to two different versions of the exam"
    ],
    "pose": "Two papers marked A and B. Leo looks straight ahead. Rocky quietly folds his in half.",
    "aside": "We both got 17.",
    "fmt": "Me & Twin",
    "id": "T005"
  },
  {
    "cast": "Coco",
    "twin": "Pablo",
    "mood": "Bittersweet",
    "title": "Moving day",
    "parts": [
      "us taking a break from packing the flat we spent two years complaining about"
    ],
    "pose": "Both on bare tiles sharing noodles. Two pale rectangles on the wall where the posters were.",
    "aside": "The upstairs guy is still moving furniture.",
    "fmt": "Me & Twin",
    "id": "T006"
  },
  {
    "cast": "Frankie",
    "twin": "Pablo",
    "mood": "Tender",
    "title": "Quiet call",
    "parts": [
      "me and twin on a two hour call with roughly four minutes of conversation"
    ],
    "pose": "Two desks in different cities, same moon. Pablo reads. Frankie quietly folds clothes.",
    "aside": "Stay on while I finish this?",
    "fmt": "Me & Twin",
    "id": "T007"
  },
  {
    "cast": "Ginger",
    "twin": "Coco",
    "mood": "Relief",
    "title": "Closing time",
    "parts": [
      "me and my work bestie sitting outside after being nice to people for eight hours"
    ],
    "pose": "Two aprons on a bench. Ginger’s eyes shut. Coco holds a chip halfway to his mouth.",
    "aside": "Nobody ask us anything.",
    "fmt": "Me & Twin",
    "id": "T008"
  },
  {
    "cast": "Rocky",
    "twin": "Frankie",
    "mood": "Mischief",
    "title": "The voice note",
    "parts": [
      "us replaying the voice note to check how loud we said their name in the background"
    ],
    "pose": "Both lean into one phone at full volume. Frankie covers his mouth a second too late.",
    "aside": "Crystal clear.",
    "fmt": "Me & Twin",
    "id": "T009"
  },
  {
    "cast": "Leo",
    "twin": "Ginger",
    "mood": "Dry",
    "title": "The handover",
    "parts": [
      "me and twin meeting the three people they hired to replace us"
    ],
    "pose": "Two cardboard boxes by the lift. Leo counts on his paw. Ginger waits for him to get it.",
    "aside": "Interesting budget.",
    "fmt": "Me & Twin",
    "id": "T010"
  },
  {
    "cast": "Pablo",
    "twin": "Leo",
    "mood": "Nostalgia",
    "title": "School gate",
    "parts": [
      "me and bro outside school at 25 waiting for someone to tell us to tuck our shirts in"
    ],
    "pose": "Both stand at the old gate, automatically adjusting their shirts. Evening light.",
    "aside": "Same watchman. Same whistle.",
    "fmt": "Me & Twin",
    "id": "T011"
  },
  {
    "cast": "Coco",
    "twin": "Rocky",
    "mood": "Comfort",
    "title": "Dinner",
    "parts": [
      "us after spending an hour deciding where to eat and going to the same guy again"
    ],
    "pose": "Two stools at a street stall. The cook already has their plates ready.",
    "aside": "He didn’t even ask.",
    "fmt": "Me & Twin",
    "id": "T012"
  }
]

const asides = {
  "Z001": "He still checked the total over my shoulder.",
  "Z002": "The zip on this bag has done six laps.",
  "Z003": "Section B seems lovely.",
  "Z004": "He wants it in a different font.",
  "Z005": "She still stands on tiptoe to fix my collar.",
  "Z006": "Keys are out. Shoes are a separate decision.",
  "Z007": "The group photo has more contributors than the document.",
  "Z008": "I stayed for the whole lunch break.",
  "Z009": "He voted in the poll.",
  "Z010": "I asked her to send a video. I’m in too deep.",
  "Z011": "I’d happily take a blurry photo of your lunch.",
  "Z012": "Half my plate left the room on someone else’s fork.",
  "Z013": "We can go through the invoice together.",
  "Z014": "Noodles. I lost eleven minutes to noodles.",
  "Z015": "Should’ve named myself Absent.",
  "Z016": "Happy to send a sample receipt too.",
  "Z017": "I kept the card.",
  "Z018": "I’m sleeping in the earrings.",
  "Z019": "Mum has the link.",
  "Z020": "Someone please send a worse photo.",
  "Z021": "At least the books are getting used.",
  "Z022": "There’s another one in 38 minutes.",
  "Z023": "He’d already checked the Sunday timetable.",
  "Z024": "She put my name on the lid. I live alone.",
  "Z025": "I was also head of accounts.",
  "Z026": "I nearly told them about the stair.",
  "Z027": "He guessed the password on his first try.",
  "Z028": "They made that field mandatory too.",
  "Z029": "The little guy could jump. Sometimes.",
  "Z030": "Maybe a tin with a less dramatic lid.",
  "Z031": "The minutes will reflect my growth.",
  "Z032": "Sent “fixed” and went for a walk.",
  "Z033": "She’d had that name quite a while.",
  "Z034": "My name is still in the greeting.",
  "Z035": "I still draw the same little spaceship.",
  "Z036": "A surprisingly nice beep.",
  "Z037": "Could somebody please hold the paper for me?",
  "Z038": "She’s my emergency contact for this exact situation.",
  "Z039": "He’s started keeping a scorecard.",
  "Z040": "We agreed on a centimetre for next time.",
  "Z041": "The bakery still shuts early on Thursdays.",
  "Z042": "I already skipped the recap.",
  "Z043": "He sent the portfolio. Kid’s actually good.",
  "Z044": "They held the door the whole time.",
  "Z045": "You should see the balcony though.",
  "Z046": "Scheduled for 9 am with a smiling emoji.",
  "Z047": "I still have a key to both.",
  "Z048": "Someone order before we change our minds.",
  "Z049": "I moved the dentist.",
  "Z050": "That thumb went through four takes.",
  "Z051": "The mirror saw everything.",
  "Z052": "The cat also attended the jury.",
  "Z053": "I could hear her smiling behind the phone.",
  "Z054": "Four alarms feels like a fair compromise.",
  "Z055": "She made me practise saying the number out loud.",
  "Z056": "I saved you a seat yesterday too.",
  "Z057": "Please bring your own container.",
  "Z058": "I haven’t even found the bride yet.",
  "Z059": "Next trip I’m handing someone the camera.",
  "Z060": "Two spoons. No questions until the lid comes off.",
  "Z061": "She unmuted herself for the next question.",
  "Z062": "They were very convincing in my imaginary argument.",
  "Z063": "The certificate survived. The seats didn’t.",
  "Z064": "The sun has another booking at six.",
  "Z065": "He’s still pinned in my chats.",
  "Z066": "I found the instructions under the rotis.",
  "Z067": "Windows down for the entire drive home.",
  "Z068": "Perfect delivery on the third one.",
  "Z069": "My most loyal viewer has another request.",
  "Z070": "I could tell them the specials from memory by now.",
  "Z071": "Some of us shared a bench for five years.",
  "Z072": "The second one will involve potatoes.",
  "Z073": "I keep receipts. Mostly screenshots.",
  "Z074": "I’m excellent at other people’s messages.",
  "Z075": "Please specify which day too.",
  "Z076": "Payment due the second I hear “he’s changed.”",
  "Z077": "Set two reminders. Worth it.",
  "Z078": "You can change your answer halfway through.",
  "Z079": "My profile picture came up before my name did.",
  "Z080": "I’ve never closed a tab so gently.",
  "Z081": "The third one has free shipping.",
  "Z082": "We had room for the actual reason.",
  "Z083": "I left the comment in.",
  "Z084": "The potato was having a perfectly normal day.",
  "Z085": "I took the long way back past the window.",
  "Z086": "The simpler word was right there.",
  "Z087": "The intro took fourteen seconds to fix and another hour to export.",
  "Z088": "I believe in you. With both hands.",
  "Z089": "I understood the reply, too.",
  "Z090": "We ate it outside before the shutters came down.",
  "Z091": "Read the second digit again please.",
  "Z092": "Somebody check whether I was cute in 2022.",
  "Z093": "Please pick up when she calls.",
  "Z094": "It was a really good pen.",
  "Z095": "The lesson is on Thursdays. I signed up.",
  "Z096": "She tucked it in my pocket anyway.",
  "Z097": "I printed the complaint.",
  "Z098": "The dog’s doing fine, by the way.",
  "Z099": "I’ve looked up the train. Don’t ask.",
  "Z100": "They got back to me within six minutes.",
  "Z101": "I wrote “now we know” on a sticky note.",
  "Z102": "Even the pan he said needed to soak.",
  "Z103": "I checked the register for my name twice.",
  "Z104": "I’m still holding on to absolutely nothing.",
  "Z105": "I’m in the framed one at their house.",
  "Z106": "Same time next month, please.",
  "Z107": "We both went straight for the orange ones.",
  "Z108": "Two breakfasts and a nap in between.",
  "Z109": "We’ll compare prize money later.",
  "Z110": "You never used to capitalise my name either.",
  "Z111": "Someone with their ringer on, ideally.",
  "Z112": "I’ll start with the episode where you mention me.",
  "Z113": "The little shop on the corner is still there.",
  "Z114": "The guy already knows how you take yours.",
  "Z115": "I wonder if they saved it too.",
  "Z116": "I’ve refreshed the inbox on three different devices.",
  "Z117": "The van’s here. That’s one of us.",
  "Z118": "They particularly liked the bold total.",
  "Z119": "I still eat the carrots off her plate.",
  "Z120": "Second drawer, behind the sauce packets.",
  "Z121": "I was very professional for the other 23 minutes.",
  "Z122": "We fixed it in twelve minutes. He let me type.",
  "Z123": "I’m the one waving cutlery.",
  "Z124": "I’ve been holding this smile since the first verse.",
  "Z125": "He knew my order before he knew my name.",
  "Z126": "Some measurements only make sense on a video call.",
  "Z127": "You can come if you bring a chair.",
  "Z128": "He said it back. Now what?",
  "Z129": "Track seven deserves my full attention.",
  "Z130": "The paneer’s nearly gone.",
  "Z131": "She asked for a picture, then zoomed in.",
  "Z132": "I can reach the toast if nobody breathes.",
  "Z133": "He’s sent me a photo of the pitch every ten minutes.",
  "Z134": "Next day I asked Mum to pack a little extra.",
  "Z135": "Excellent height if you work sitting on the floor.",
  "Z136": "I’d like that in writing too.",
  "Z137": "I stayed by the door until he got it right.",
  "Z138": "I saved her the crispy ones this time.",
  "Z139": "The kid gave me a thumbs up.",
  "Z140": "April me had every intention of replying.",
  "Z141": "We’re keeping the first take.",
  "Z142": "The incident report says four minutes.",
  "Z143": "The teacher remembered exactly where he sat.",
  "Z144": "I took the long way just to come here.",
  "Z145": "Your aunties are about to hear about this.",
  "Z146": "I read the whole plan every time.",
  "Z147": "The sofa and I are on speaking terms again.",
  "Z148": "I’ve got it starred for convenience.",
  "Z149": "No explanation needed.",
  "Z150": "I know which cupboard the clean mugs are in."
}
const motives={
  Frankie:'He wants reassurance without anyone noticing he needed it. Give him a tiny precaution that gives him away.',
  Ginger:'She notices exactly what is wrong. Let a helpful gesture contradict her unimpressed face.',
  Leo:'He wants someone to witness a victory. Catch the second his composure slips.',
  Rocky:'He has already acted. Let the viewer spot the consequence a beat before he does.',
  Pablo:'Let an ordinary object make him notice something has changed. Lose the philosophical speech.',
  Coco:'He fixes feelings with practical comforts. The portion size or spare chair can carry the line.'
}
const routes=[
  'Catch a private habit mid-action. What gets hidden as someone walks in?',
  'Give the prop the last word. What can the viewer spot before the character does?',
  'Put the polite thing they said next to what they did two seconds later.',
  'Let a small act of care give someone away. Leave the feeling unnamed.',
  'Use the witness. What tiny detail would only the other person remember?',
  'Start with the consequence. Let the reader reconstruct the bad decision.',
  'Give the punchline to the person with the least dialogue.'
]
const notebook=JSON.parse(localStorage.getItem('zoo-notes-v1')||'{}')
let options=[],baseline
function snapshot(){
  return {parts:parts(),pose:$('pose').value,caption:$('caption').value}
}
function brief(x,route){
  const other=x.partner||x.twin
  const memo=notebook[x.id]||{}
  return [
    x.id+' / '+x.fmt+' / '+pairName(x)+' / '+x.mood,
    motives[x.cast],other?motives[other]:'',
    'Direction: '+(memo.route||route||routes[Number(x.id.slice(1))%routes.length]),
    memo.detail?'Anonymised observed detail to keep: '+memo.detail:'',
    memo.edit?'Creator feedback for this ID: '+memo.edit:'',
    'Visual reference for the original situation: '+(x.pose||x.parts[0]),
    'If the situation changes, replace the props too. Keep the emotional tension.',
    'Test the line without the caption. Cut any ending that just explains the feeling. Give the caption one extra detail. Use ordinary spoken English. No borrowed meme slogans, fake testimonials or tagging requests.'
  ].filter(Boolean).join('\n')
}
function nearest(x,copy){
  let best=null,score=0
  for(const item of ideas){
    if(item.id===x.id)continue
    const value=similarity(copy,db[item.id]?.copy||item.parts.join(' '))
    if(value>score){best=item;score=value}
  }
  return score>.29?best:null
}
function review(d){
  const lines=d.parts,copy=lines.join(' '),notes=[]
  const stock=copy.match(/\b(adulting is hard|living my best life|it is what it is|hits different|just vibes|the struggle is real|in my .*? era|plot twist|literally me|we all have that one|built different|main character energy|nobody talks about|social battery|mood af)\b/i)
  if(stock)notes.push('Replace “'+stock[0]+'” with the thing the character actually did.')
  if(/\b(tag (a|your)|like if|share if|comment below|who relates|drop a)\b/i.test(copy+' '+d.caption))notes.push('Cut the engagement request. Try an aside from the other person.')
  if(/\b(and that.s (why|how)|moral of the story|lesson learned|and that.s okay|turns out life)\b/i.test(lines.at(-1)||''))notes.push('Read it without the last sentence. Does the scene already tell us this?')
  if(similarity(copy,d.caption.replace(/#\S+/g,''))>.6)notes.push('The caption repeats the post. Add an offscreen detail.')
  if(current.fmt==='Reel'&&!/\[.+?\]/.test(copy))notes.push('Give Claude a visible action for the first silent frame.')
  if(['Picture','Me & Twin','Siblings'].includes(current.fmt)&&copy.split(/\s+/).length>35)notes.push('Try moving the setup into the art and cutting a line.')
  if(!d.pose.trim()&&!copy.includes('['))notes.push('Add one expression or gesture for the artist.')
  const near=nearest(current,copy)
  if(near)notes.push('Compare '+near.id+' · '+near.title+' for a similar setup.')
  return notes
}
function showNotes(){
  const warnings=review(snapshot())
  $('feedback').textContent=warnings.join(' ')||'Read it aloud. Which detail would your friend recognise without seeing the names?'
}
function remember(){
  notebook[current.id]={detail:$('detail').value,edit:$('edit').value,route:$('route').value}
  localStorage.setItem('zoo-notes-v1',JSON.stringify(notebook))
}
function desk(){
  const memo=notebook[current.id]||{}
  for(const k of ['detail','edit','route'])$(k).value=memo[k]||''
  $('direction').textContent=motives[current.cast]
  $('compare').replaceChildren()
  $('handoffText').value=''
  $('handoffText').hidden=true
  options=[]
}
function useTake(d){
  if(db[current.id]?.status==='Posted')return
  $('copy').value=d.parts.join('\n')
  $('pose').value=d.pose
  $('caption').value=d.caption
  dirty=true;slide=0;refresh()
  message('Preview only. Save draft to keep this version.')
}
function compare(list){
  if(!Array.isArray(list)||list.length!==3||!list.every(validDraft))throw Error()
  if(new Set(list.map(d=>d.parts.join(' ').trim().toLowerCase())).size!==3)throw Error()
  if(!options.length)baseline=snapshot()
  options=list
  $('compare').replaceChildren()
  button('Restore original',()=>useTake(baseline),'compare')
  list.forEach((d,i)=>{
    button(['A · Private thought','B · Visual reveal','C · Other person'][i]+'\n'+d.parts.join(' / ')+'\n'+d.caption,()=>useTake(d),'compare','take')
    const p=document.createElement('p')
    p.textContent=review(d).join(' ')||d.pose
    $('compare').append(p)
  })
  message('Select a take to preview it. You can switch back before saving.')
}
async function transfer(s){
  $('handoffText').hidden=false
  $('handoffText').value=s
  try{await navigator.clipboard.writeText(s);message('Copied. Review for private details before sharing.')}
  catch{$('handoffText').select();message('Copy the selected text.')}
}
function handoff(){
  const d=snapshot()
  return ['The Unfiltered Zoo · '+current.id+' · '+current.title,
    'Owner: '+(current.fmt==='Reel'?'Claude':'ChatGPT')+' / '+$('status').textContent,
    brief(current),'Current draft:',...d.parts,'Art: '+d.pose,'Caption: '+d.caption,
    'Editorial checks: '+$('feedback').textContent,
    'Request: Preserve the observed detail. Identify one predictable beat and propose one precise replacement. Return the ID, revised copy, visual change and any missing asset. Follow coordination_chatgpt_claude.md. No publication.'].join('\n')
}
function writersRoom(){
  for(const r of routes)$('route').add(new Option(r,r))
  for(const k of ['detail','edit','route'])$(k).oninput=remember
  $('handoff').onclick=()=>transfer(handoff())
  $('angles').onclick=()=>transfer(promptText().split('Return ONLY JSON')[0]+
    'Give three genuinely different scenes from the same observation. A: private thought. B: a visual reveal. C: the other person has the last word. Change the action and ending each time. Return ONLY JSON {"takes":[{"parts":["..."],"pose":"...","caption":"..."}, ...]} with exactly three objects. No explanation.')
}


const features=[
  ['Leo','Courage','Open mic','I wrote my name on the list before I could ask anyone if I was good enough.','There’s a little ink on my cuff.','At the edge of an outdoor stage, clutching the pen.'],
  ['Frankie','Hope','Application','I sent it with my hands shaking. It went through just the same.','The confirmation email is staying starred.','Thumb hovering above the trackpad at dawn.'],
  ['Ginger','Relief','Old hobby','I bought the paints again. This time nobody gets to grade me.','I started with the expensive blue.','Sunlit meadow, a streak of blue across her cheek.'],
  ['Pablo','Nostalgia','Old notebook','I found a list of things I wanted at sixteen. Two of them are ordinary Tuesdays now.','A library card and my own key.','Old notebook open on a hillside.'],
  ['Rocky','Courage','First rehearsal','I was terrible at it on Thursday. I booked next Thursday too.','Same room. Slightly less audience, hopefully.','One drumstick up, the other lost in the grass.'],
  ['Coco','Comfort','A better day','Yesterday I ate over the sink. Today I set the table for one.','Even got the good plate out.','Small picnic in the last patch of sunlight.'],
  ['Rocky','Chaos','Caught on camera','me asking “what video” so I know how much to admit','Was there sound?','Eyes wide, one paw quietly covering a stain.'],
  ['Ginger','Dry','Sibling evidence','my face when my sister says “ask her” and I realise we did not agree on a story','We had the whole car ride.','Stiff smile, pupils darting left.'],
  ['Frankie','Awkward','Missed call','me calling back after one ring because I was already staring at their contact','I let it ring twice in my head.','Phone against cheek, deeply unconvincing yawn.'],
  ['Leo','Pride','Production bug','me asking who approved this and seeing my own little thumbs up','Excellent question from the team.','One raised paw freezes beside a glowing monitor.'],
  ['Pablo','Awkward','The search bar','me after typing their name in the group chat instead of the search bar','Autocorrect would like to be left out of this.','Beak open, scarf pulled over the phone.'],
  ['Coco','Mischief','Leftovers','me hearing “I was saving that” with the fork still in my mouth','I can explain half of it.','Fork suspended, cheeks full, eyes locked on the doorway.']
].map(([cast,mood,title,line,aside,pose],i)=>({id:(i<6?'H':'R')+String(i%6+1).padStart(3,'0'),fmt:'Picture',cast,mood,title,parts:[line],aside,pose,style:i<6?'horizon':'reaction'}))

// Reproducible brush marks so that the export matches the preview.
function horizon(c,x){
  let seed=+x.id.slice(1)+1
  const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
  const sky=c.createLinearGradient(0,0,0,1350)
  ;['#6198ae','#efad8a','#ffd890','#465965','#223e38','#162e2b'].forEach((color,i)=>sky.addColorStop([0,.2,.31,.34,.72,1][i],color))
  c.fillStyle=sky;c.fillRect(0,0,1080,1350)
  c.fillStyle='#ffefbd';c.beginPath();c.arc(750,347,74,0,Math.PI*2);c.fill()
  for(let i=0;i<2200;i++){
    const u=rnd()*1080,v=rnd()*410
    c.fillStyle=rnd()<.5?'#fff0b61e':'#71485d10'
    c.fillRect(u,v,5+rnd()*100,rnd()*8)
  }
  for(const [i,color] of ['#746980','#4a5567','#324c46','#243d35'].entries()){
    c.fillStyle=color;c.beginPath();c.moveTo(0,1350)
    for(let u=0;u<=1090;u+=5)c.lineTo(u,400+i*104+45*Math.sin(u/162+i*2)+17*Math.cos(u/65)+rnd()*8)
    c.lineTo(1080,1350);c.fill()
  }
  for(let i=0;i<11000;i++){
    const u=rnd()*1080,v=690+rnd()*680
    c.strokeStyle=['#f7c96a44','#ff988044','#9cb46544','#152f31aa'][i%4]
    c.lineWidth=1+rnd()*7;c.beginPath();c.moveTo(u,v)
    c.lineTo(u+rnd()*40-17,v-rnd()*(v-640)*.1);c.stroke()
  }
  c.fillStyle='#11233355';c.fillRect(0,0,1080,1350)
  c.drawImage(logo,395,38,290,71)
  const im=custom||images[x.cast],s=custom?Math.min(im.width,im.height):im.width*.47
  c.save();c.beginPath();c.arc(540,1195,110,0,Math.PI*2)
  c.strokeStyle='#fff2c4';c.lineWidth=10;c.stroke();c.clip()
  c.drawImage(im,im.width*.5-s/2,im.height*(custom?.5:.35)-s/2,s,s,430,1085,220,220)
  c.restore()
  c.textAlign='center';c.textBaseline='middle'
  for(let size=95;size>=42;size-=2){
    c.font='bold '+size+'px "Trebuchet MS",sans-serif'
    const rows=[]
    for(const line of parts()){
      let row=''
      for(const word of line.toUpperCase().split(/\s+/)){
        if(row&&c.measureText(row+' '+word).width>890){rows.push(row);row=''}
        row+=(row?' ':'')+word
      }
      rows.push(row)
    }
    if(rows.length*size*1.19>740||rows.some(r=>c.measureText(r).width>890))continue
    c.save();c.fillStyle='#fff4c9';c.shadowColor='#231a1d';c.shadowBlur=10;c.shadowOffsetY=4
    rows.forEach((row,i)=>{
      const y=631+(i-(rows.length-1)/2)*size*1.19
      let u=-c.measureText(row).width/2
      for(const letter of row){
        const width=c.measureText(letter).width
        const mid=u+width/2,curve=(631-y)/920
        c.save();c.translate(540+mid,y+curve*mid*mid/2100)
        c.rotate(curve*mid/1050+(rnd()-.5)*.055)
        c.fillText(letter,0,0);c.restore();u+=width
      }
    })
    c.restore();return true
  }
  return false
}

init().catch(()=>message('Could not load the studio. Check the repository assets and local server.'))


function twinFrame(c,x){
  c.fillStyle='#172323'
  c.fillRect(0,0,1080,1350)
  c.drawImage(logo,740,30,280,69)
  c.fillStyle='#fff7e9'
  c.textBaseline='middle'
  c.textAlign='left'
  let rows=[],size=69
  for(;size>=40;size-=2){
    c.font='italic bold '+size+'px Georgia'
    rows=[]
    for(const line of parts()){
      let row=''
      for(const word of line.split(/\s+/)){
        if(row&&c.measureText(row+' '+word).width>960){rows.push(row);row=''}
        row+=(row?' ':'')+word
      }
      rows.push(row)
    }
    if(rows.length*size*1.18<=290&&rows.every(r=>c.measureText(r).width<=960))break
  }
  if(size<40)return false
  const top=Math.round(152+rows.length*size*1.18),h=1350-top
  rows.forEach((r,i)=>c.fillText(r,60,120+size*(.59+i*1.18)))
  if(custom){
    const scale=Math.max(1080/custom.width,h/custom.height)
    const w=1080/scale,sh=h/scale
    c.drawImage(custom,(custom.width-w)/2,(custom.height-sh)/2,w,sh,0,top,1080,h)
  }else{
    for(const [i,name] of [x.cast,x.twin].entries()){
      const im=images[name],sh=im.width*.49,sw=sh*540/h
      const cy=im.height*(name==='Coco'?.37:.342)
      c.drawImage(im,im.width*(name==='Coco'?.4:.47)-sw/2,cy-sh/2,sw,sh,i*540,top,540,h)
    }
  }
  return true
}

function overlay(c,x){
  const im=custom||images[x.cast]
  const sh=custom?Math.min(im.height,im.width*1.25):im.height*.265
  const sw=sh*.8
  const cy=custom?im.height/2:im.height*(x.cast==='Coco'?.37:.342)
  c.drawImage(im,im.width/2-sw/2,cy-sh/2,sw,sh,0,0,1080,1350)
  c.drawImage(logo,720,42,308,76)
  c.textBaseline='middle';c.textAlign='center'
  c.lineJoin='round';c.strokeStyle='#151414';c.fillStyle='white'
  for(let size=86;size>=42;size-=2){
    c.font='bold '+size+'px Arial'
    const rows=[]
    for(const p of parts()){
      let row=''
      for(const word of p.split(/\s+/)){
        if(row&&c.measureText(row+' '+word).width>960){rows.push(row);row=''}
        row+=(row?' ':'')+word
      }
      rows.push(row)
    }
    if(rows.length*size*1.16>580||rows.some(r=>c.measureText(r).width>960))continue
    c.lineWidth=size*.14
    rows.forEach((r,i)=>{
      const y=$('layout').value==='reaction'?842+(i-(rows.length-1)/2)*size*1.16:1290-(rows.length-i-.5)*size*1.16
      c.strokeText(r,540,y);c.fillText(r,540,y)
    })
    return true
  }
  return false
}
function planned(){
  return Object.values(db).filter(x=>x.fresh&&x.status==='Draft'&&x.date)
    .sort((a,b)=>a.date.localeCompare(b.date)).slice(0,7)
}
async function copyWeek(){
  const items=planned(), report=$('progress')
  if(!items.length){report.textContent='Plan seven days first. Only untouched planned drafts qualify.';return}
  const prompt='Vary openings, props and endings across the week. Write fresh English posts for each brief below. Return one JSON array only. Each object needs the original id, parts, pose and caption. No Markdown fences. Keep the same ID and format.\n'+items.map((x,i)=>x.id+'\n'+promptText(x,x.title,x.copy,routes[i])).join('\n\n')
  try{await navigator.clipboard.writeText(prompt);report.textContent='Paste into ChatGPT. Bring the JSON array back to Import ChatGPT drafts.'}
  catch{$('weeklyReply').parentElement.open=true;$('weeklyReply').value=prompt;report.textContent='Copy the prompt from the box, then replace it with the reply.'}
}
function importWeek(){
  const report=$('progress')
  if(dirty){report.textContent='Save the active edit first.';return}
  try{
    const rows=JSON.parse($('weeklyReply').value.trim().replace(/^\x60{3}(json)?\s*/,'').replace(/\x60{3}$/,''))
    const valid=planned()
    if(!Array.isArray(rows)||!rows.length||rows.length>7||new Set(rows.map(r=>r.id)).size!==rows.length||
      !rows.every(r=>valid.some(x=>x.id===r.id)&&validDraft(r)))throw Error()
    for(const r of rows)db[r.id]={...db[r.id],copy:r.parts.join('\n'),pose:r.pose,caption:r.caption,fresh:false}
    persist();openIdea(ideas.find(x=>x.id===rows[0].id))
    $('weeklyReply').value=''
    report.textContent=rows.length+' drafts imported. Review each before approving.'
  }catch{report.textContent='Check the JSON array and IDs. Only untouched planned drafts are eligible.'}
}

