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
  return {...x,copy:x.parts.join('\n'),caption:(x.aside||x.title+'. '+tag)+'\n\n#TheUnfilteredZoo #'+x.cast,date:'',status:'Draft'}
}
function filtered(){
  const q=$('query').value.toLowerCase().trim()
  return ideas.filter(x=>['fmt','cast','mood'].every(k=>!$(k).value||x[k]===$(k).value||(k==='cast'&&(x.twin||x.partner)===$(k).value))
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
  $('layout').value=data.layout||'card'
  $('title').textContent=x.title
  $('label').textContent=x.id+' / '+pairName(x)+' / '+x.mood+' / '+x.fmt
  $('portrait').parentElement.firstChild.textContent=x.twin?'Shared scene · landscape or square':'Replace portrait · square image for this session'
  $('note').textContent=x.twin?'Upload a scene with both characters. Default preview pairs their poster portraits.':x.fmt==='Reel'?'Script and caption only. Record or edit the video separately.':'1080 × 1350 PNG. Check the portrait against the art direction.'
  message('')
  list()
  refresh()
}
function paint(index){
  const canvas=$('art'),c=canvas.getContext('2d'),x=current
  if(x.fmt==='Picture'&&$('layout').value==='overlay')return overlay(c,x)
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
    voices[x.cast],(x.twin||x.partner)?voices[x.twin||x.partner]:'',x.id.startsWith('S')?'Sibling POV skit. Keep both characters in the scene. No permanent family lore.':'', 'Mood: '+x.mood+'. Situation: '+(topic||x.title),
    'Use one telling physical detail and one thought someone might text a friend but avoid saying out loud. No generic motivation, engagement bait, private names or copied memes. Let tender moments stay tender. Try three angles silently, return the strongest.',
    'Avoid repeating this draft: '+old.slice(0,1200),
    {Siblings:'One short sibling POV caption. Let the shared reaction finish the joke.', 'Me & Twin':'One brief lowercase line starting with me and twin or us. Let their silent reaction finish the joke. Describe both in one scene with logo in the header.',Picture:'1–5 short lines, 32 words total maximum, one surprising last line.',Carousel:'3–5 slides, one line per slide, change the meaning on the final swipe.',Reel:'Exactly 3 beats. Include [action] and spoken lines. Open, turn, hold.'}[x.fmt],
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
  ideas=bank.ideas.concat(twinIdeas,siblingIdeas); voices=bank.voices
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
      const y=1290-(rows.length-i-.5)*size*1.16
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
  const prompt='Write fresh English posts for each brief below. Return one JSON array only. Each object needs the original id, parts, pose and caption. No Markdown fences. Keep the same ID and format.\n'+items.map(x=>x.id+'\n'+promptText(x,x.title,x.copy)).join('\n\n')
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
