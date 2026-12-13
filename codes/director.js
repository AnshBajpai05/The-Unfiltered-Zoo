'use strict'
// Render at export resolution. The preview and downloads use the same drawing path.
const controls=['palette','lettering','softness','placement','focus','focusX','focusY']
const looks={
  receipt:['Warm receipt','#f9eaca','#edd6aa','#382315','#983711'],
  night:['Midnight editor','#112637','#0a161f','#f8f3da','#8be6ba'],
  paper:['Notebook','#fff9e8','#efdfc4','#332b25','#934127'],
  blue:['Blue hour','#374563','#161f35','#fff7df','#f6c68d'],
  peach:['Apricot','#ffe9ce','#ffbb7a','#351c11','#812e11'],
  sage:['Soft sage','#edf0d4','#b6d1aa','#21372b','#734122']
}
const fonts={sans:'bold @px Arial, sans-serif',book:'bold @px Georgia, serif',
  mono:'bold @px "Courier New", monospace',note:'italic bold @px Georgia, serif'}
function artPlan(x,copy,layout){
  const scene=(x.title+' '+copy).toLowerCase()
  const tech=/\b(git|debug|code|coding|backend|developer|deploy|bug|testing|qa|dev|programming|reboot|server|database|compiler|pull request|app|ux|build failed)\b/.test(scene)
  const money=/[₹$€£]\s?\d|invoice|payment|budget|paycheck|price list/.test(scene)
  const school=/\b(school|class|exam|grades|test paper|roll call|teacher|college|study|homework|marks|lecturer)\b/.test(scene)
  const quiet=/drained|tender|nostalgia|comfort|bittersweet|hope|kindness|vulnerable/i.test(x.mood)
  const late=/midnight|3 a\.m|2 a\.m|night|couldn’t sleep|on.call/i.test(scene)
  const palette=money?'receipt':tech?'night':school?'paper':late||quiet?'blue':x.cast==='Frankie'?'sage':'peach'
  const photo=['reaction','overlay'].includes(layout)
  const lettering=photo||layout==='horizon'?'sans':x.twin?'note':tech||money?'mono':quiet?'book':school?'note':'sans'
  const writing=x.fmt==='Reel'?'Start on the action. Give each subtitle one spoken beat. Cut the explanation after the reaction.':
    x.fmt==='Carousel'?'Slide one sets the scene. Change one fact per swipe. Give the reveal a slide of its own.':
    x.twin?'One shared observation in a friend’s texting voice. Let the two expressions answer it.':
    layout==='horizon'?'Use a small first-person action, then an unexpected sign of progress. Break at a natural pause. Avoid advice.':
    photo?'Keep the confession under 18 words if possible. Say what you did. Let the face supply the excuse.':
    money?'One line per item. Align the prices. Save the most expensive favour for last.':
    tech?'Use one recognisable detail. Even someone outside the job should understand what went wrong.':
    quiet?'Use one ordinary object and one small gesture. End before naming the emotion.':
    school?'Use the words a classmate would actually whisper. Leave the awkward pause in the art.':
    'Separate the setup and payoff with a line break. Give the last line the shortest read.'
  const backdrop=layout==='horizon'?'Distant hills at sunset. Keep the sky behind the lettering simple.':
    tech?'Monitor light at a desk. Keep one telling detail, such as the selected tab, sharp.':
    money?'A counter, paper bill and one visible price. Leave space after the setup.':
    school?'Worn desk by a classroom window. One handwritten prop, no readable names.':
    late?'A single lamp in a dark room. Leave some quiet space around the eyes.':
    quiet?'Side light from a window. Leave space around the gesture and keep the small prop visible.':
    x.twin?'Both characters in one frame with a shared eyeline. Keep the horizon below the header.':
    'A clean warm wall with one clue to the situation. Keep the expression prominent.'
  return {palette,lettering,backdrop,writing,blur:photo?(quiet?15:9):x.twin?4:layout==='horizon'?2:0}
}
function styleFor(){
  const layout=current.twin?'pair':current.fmt==='Picture'?$('layout').value:'card'
  const plan=artPlan(current,parts().join(' '),layout)
  const palette=$('palette').value||plan.palette
  const lettering=$('lettering').value||plan.lettering
  const blur=$('softness').value===''?plan.blur:Number($('softness').value)
  return {...plan,layout,palette,lettering,blur,colors:looks[palette],font:size=>fonts[lettering].replace('@',size)}
}
function visualBrief(){
  const a=styleFor(),photo=['overlay','reaction'].includes(a.layout)
  return [a.backdrop,a.writing,'Treatment '+a.layout+', '+(a.layout==='horizon'?'landscape':a.colors[0])+', '+a.lettering+' type, '+a.blur+' px blur.',
    photo?'Text '+($('placement').value||'automatic')+'. Protect focus at '+$('focusX').value+'%, '+$('focusY').value+'% with radius '+$('focus').value+'%.':'Reserve a clear copy area.'].join(' ')
}
function artPrompt(){
  const a=styleFor()
  return ['Create a single original illustration for The Unfiltered Zoo. Match the supplied approved character references for '+pairName(current)+'.',
    'Mood: '+current.mood+'. '+($('pose').value||parts().join(' ')),a.backdrop,
    current.twin?'Wide shared shot, both faces inside the middle 70%.':
    ['overlay','reaction'].includes(a.layout)?'4:5 portrait. Centre the key expression near '+$('focusX').value+'% across and '+$('focusY').value+'% down. Leave the '+($('placement').value||'lower third')+' uncluttered for later lettering.':
    'Square portrait for a circular crop. Keep the whole expression inside the centre 75%.',
    'Use warm chocolate outlines. No lettering, watermark or logo. Studio adds the official logo and typesets the copy.'].join('\n')
}
function setArt(data){
  for(const k of controls)$(k).value=data.design?.[k]??({focusX:50,focusY:36,focus:30}[k]??'')
}
function setupArt(){
  for(const [key,[name]] of Object.entries(looks))$('palette').add(new Option(name,key))
  for(const k of controls)$(k).oninput=()=>{dirty=true;refresh()}
  $('resetArt').onclick=()=>{setArt({});dirty=true;refresh()}
  $('artPrompt').onclick=async()=>{
    $('artText').value=artPrompt();$('artText').hidden=false
    try{await navigator.clipboard.writeText($('artText').value);message('Copied. Attach the character references in ChatGPT.')}
    catch{$('artText').select()}
  }
}
function explainArt(){
  const a=styleFor(),photo=['reaction','overlay'].includes(a.layout),scene=photo||a.layout==='pair'
  $('toneBox').hidden=a.layout==='horizon'
  $('focusBox').hidden=!scene
  $('anchorBox').hidden=!photo
  $('artText').hidden=true
  $('advice').textContent=a.backdrop
  $('writing').textContent=a.writing
  $('applied').textContent=[a.layout==='horizon'?'Sunset':a.colors[0],a.lettering+' type',a.blur+' px '+(scene?'edge blur':'background blur'),$('art').dataset.position].filter(Boolean).join(' · ')
  for(const k of [...controls,'resetArt'])$(k).disabled=db[current.id]?.status==='Posted'
}
function softLayer(c,radius){
  if(!radius)return
  const layer=document.createElement('canvas')
  layer.width=1080;layer.height=1350
  layer.getContext('2d').drawImage(c.canvas,0,0)
  c.save();c.filter='blur('+radius+'px)'
  c.drawImage(layer,0,0);c.restore()
}
// Preserve the chosen region using a feathered circular mask, not object detection.
function softenScene(c,a,top=0){
  if(!a.blur)return
  const layer=document.createElement('canvas')
  layer.width=1080;layer.height=1350
  const b=layer.getContext('2d')
  b.filter='blur('+a.blur+'px)';b.drawImage(c.canvas,0,0);b.filter='none'
  b.globalCompositeOperation='destination-out'
  const x=10.8*Number($('focusX').value),y=top+(1350-top)*Number($('focusY').value)/100
  const radius=10.8*Number($('focus').value)
  const mask=b.createRadialGradient(x,y,radius,x,y,radius+190)
  mask.addColorStop(0,'black');mask.addColorStop(1,'transparent')
  b.fillStyle=mask;b.fillRect(0,0,1080,1350)
  c.drawImage(layer,0,top,1080,1350-top,0,top,1080,1350-top)
}
function background(c,a){
  const [,from,to,ink,accent]=a.colors
  const g=c.createLinearGradient(0,0,300,1350)
  g.addColorStop(0,from);g.addColorStop(1,to)
  c.fillStyle=g;c.fillRect(0,0,1080,1350)
  c.save();c.globalAlpha=.12
  if(a.palette==='paper'||a.palette==='night'){
    c.fillStyle=ink
    for(let i=0;i<1350;i+=60)c.fillRect(0,i,1080,2)
    if(a.palette==='night')for(let i=0;i<1080;i+=60)c.fillRect(i,0,2,1350)
    else{c.fillStyle=accent;c.fillRect(54,0,3,1350)}
  }else if(a.palette==='receipt'){
    c.fillStyle=ink
    for(const y of [163,818])for(let x=55;x<1010;x+=32)c.fillRect(x,y,18,5)
  }else{
    c.fillStyle=accent
    for(const [x,y,r] of [[-55,1190,338],[1090,120,236],[965,1202,118]]){
      c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()
    }
  }
  c.restore();softLayer(c,a.blur)
}
function wrapLines(c,lines,width){
  const rows=[]
  for(const line of lines){
    const words=line.split(/\s+/)
    let row=''
    for(const word of words){
      if(row&&c.measureText(row+' '+word).width>width){rows.push(row);row=''}
      row+=(row?' ':'')+word
    }
    // Balance a stranded last word within this paragraph only.
    if(!row.includes(' ')&&row!==line&&rows.length&&!/[₹$€£]/.test(row)){
      const prev=rows.at(-1).split(' '),tail=prev.at(-1)+' '+row
      if(prev.length>2&&c.measureText(tail).width<=width){
        rows[rows.length-1]=prev.slice(0,-1).join(' ');row=tail
      }
    }
    rows.push(row)
  }
  return rows
}
function cardCopy(c,x,index,a){
  const lines=x.fmt==='Picture'?parts():[parts()[index]||'']
  const receipt=a.palette==='receipt',mono=a.lettering==='mono'
  const width=900
  for(let size=mono?72:87;size>=34;size-=2){
    c.font=a.font(size)
    const groups=lines.map(s=>{
      const price=receipt&&mono&&s.match(/^(.+?)\s+([₹$€£]\d+)$/)
      if(!price||c.measureText(price[2]).width>width/3)return wrapLines(c,[s],width)
      const wrapped=wrapLines(c,[price[1]],width-c.measureText('  '+price[2]).width)
      wrapped[wrapped.length-1]+=' '+price[2]
      return wrapped
    })
    const height=groups.flat().length*size*1.16+Math.max(0,groups.length-1)*size*.36
    if(height>583||groups.flat().some(r=>c.measureText(r).width>width))continue
    let y=490-height/2
    c.textBaseline='middle';c.textAlign=mono?'left':'center'
    groups.forEach((group,i)=>{
      const end=groups.length>1&&i===groups.length-1||x.fmt==='Carousel'&&index===parts().length-1
      c.fillStyle=end?a.colors[4]:a.colors[3]
      for(const line of group){
        const price=receipt&&mono&&line.match(/^(.+?)\s+([₹$€£]\d+)$/)
        if(price&&c.measureText(line+' ').width<width){
          c.fillText(price[1],90,y+size*.58)
          c.fillText(price[2],990-c.measureText(price[2]).width,y+size*.58)
        }else c.fillText(line,mono?90:540,y+size*.58)
        y+=size*1.16
      }
      y+=size*.36
    })
    c.fillStyle=a.colors[3];c.textAlign='center'
    return true
  }
  return false
}

// Sample only the image, before drawing the logo or lettering.
function chooseBand(c,h,a){
  const focusY=13.5*Number($('focusY').value),r=10.8*Number($('focus').value)
  const preferred=a.layout==='reaction'?885:1260-h/2
  const bands={top:162,center:675-h/2,bottom:1260-h}
  const candidates=Object.entries(bands)
  if(!$('placement').value)for(let y=165;y+h<1250;y+=48)candidates.push(['auto',y])
  const small=document.createElement('canvas')
  small.width=54;small.height=68
  const b=small.getContext('2d',{willReadFrequently:true})
  b.drawImage(c.canvas,0,0,54,68)
  const pixels=b.getImageData(0,0,54,68).data
  let best
  for(const [name,y] of candidates){
    if($('placement').value&&name!==$('placement').value)continue
    let sum=0,edges=0,n=0
    for(let j=Math.floor(y/20);j<Math.ceil((y+h)/20);j++){
      let last
      for(let i=3;i<51;i++){
        const k=4*(j*54+i),l=(pixels[k]*.2126+pixels[k+1]*.7152+pixels[k+2]*.0722)/255
        if(i>3)edges+=Math.abs(l-last)
        last=l;sum+=l;n++
      }
    }
    const overlap=Math.max(0,Math.min(y+h,focusY+r)-Math.max(y,focusY-r))
    const cost=overlap/h*10+edges/n*3+Math.abs(y+h/2-preferred)/1250
    if(!best||cost<best.cost)best={y,cost,overlap,mean:sum/n,busy:edges/n}
  }
  return best
}
function photoCopy(c,a){
  c.textAlign='center';c.textBaseline='middle';c.lineJoin='round'
  for(let size=84;size>=42;size-=2){
    c.font=a.font(size)
    const rows=wrapLines(c,parts(),920),h=rows.length*size*1.17
    if(h>560||rows.some(r=>c.measureText(r).width>920))continue
    const band=chooseBand(c,h,a)
    if(!$('placement').value&&band.overlap>0&&size>50)continue
    const dark=band.mean>.72&&band.busy<.065
    c.canvas.dataset.position=(dark?'Dark':'Light')+' text at '+Math.round(band.y/13.5)+'%'+
      (band.overlap?' · Check focus overlap':'')
    const wash=c.createLinearGradient(0,band.y-70,0,band.y+h+70)
    const tint=dark?'255,246,228':'11,12,20'
    const strength=Math.min(.65,.14+band.busy*1.8+(dark?0:band.mean*.36))
    for(const s of [0,.18,.82,1])wash.addColorStop(s,'rgba('+tint+','+(s===0||s===1?0:strength)+')')
    c.fillStyle=wash;c.fillRect(0,band.y-70,1080,h+140)
    c.strokeStyle=dark?'#fff6e3':'#121214';c.fillStyle=dark?'#1e1514':'#fffdf6'
    c.lineWidth=size*.125
    rows.forEach((r,i)=>{
      const y=band.y+(i+.5)*size*1.17
      c.strokeText(r,540,y);c.fillText(r,540,y)
    })
    return true
  }
  return false
}

