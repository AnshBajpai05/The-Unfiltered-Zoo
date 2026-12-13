from playwright.sync_api import sync_playwright
from zipfile import ZipFile
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=__import__("shutil").which("chromium"),args=['--disable-dev-shm-usage'])
    p=b.new_page(viewport={'width':1340,'height':1000})
    p.on('pageerror',lambda e:print(e))
    p.goto('http://127.0.0.1:8765')
    p.wait_for_selector('#results button')
    assert not p.evaluate('''()=>ideas.filter(x=>{openIdea(x);return invalid}).map(x=>x.id)''')
    for key,count in [('Z076',1),('Z007',3),('Z013',0)]:
        p.evaluate("openIdea(ideas.find(x=>x.id==='"+key+"'))")
        p.click('#approve')
        with p.expect_download(timeout=5000) as event:
            p.click('#export')
        with ZipFile(event.value.path()) as z:
            print(z.namelist())
            assert len(z.namelist())==count+2 and not z.testzip()
    p.click('#week')
    assert p.locator('#queue button').count()==10
    p.reload()
    p.wait_for_selector('#queue button')
    assert p.locator('#queue button').count()==10
    print('ok')
    p.evaluate("openIdea(ideas.find(x=>x.id!=='Z001'&&!db[x.id]))")
    p.fill('#copy',p.evaluate("ideas[0].parts.join(' ')"))
    assert p.is_disabled('#approve')
    p.locator('summary').first.click()
    p.fill('#reply','{"parts":["One","Two"],"caption":"Test caption","pose":"Raised eyebrow"}')
    p.click('#apply')
    assert p.input_value('#copy')=='One\nTwo'
    p.click('#save')
    import json
    counter=[]
    def mock(route):
        counter.append(1)
        token=chr(64+len(counter))
        route.fulfill(json={"parts":[token+"cat",token+"hat",token+"mat"],"pose":"Test","caption":"Test"})
    p.route('**/generate',mock)
    p.locator('summary').last.click()
    p.click('#batch')
    p.wait_for_selector('#batch:enabled')
    assert len(counter)==7
    assert p.evaluate("db.Z076.status==='Approved' && Object.values(db).some(x=>x.copy==='One\\nTwo')")
    p.evaluate("openIdea(ideas.find(x=>x.id==='T001'))")
    p.click('#approve')
    with p.expect_download(timeout=5000) as event:
        p.click('#export')
    with ZipFile(event.value.path()) as z:
        assert '01.png' in z.namelist()
    assert not p.evaluate("""()=>ideas.filter(x=>x.fmt==='Picture').filter(x=>{
      dirty=false;openIdea(x);$('layout').value='overlay';return !paint(0)
    }).length""")
    p.click('#week')
    p.locator('summary').nth(1).click()
    ids=p.evaluate('planned().map(x=>x.id)')
    p.fill('#weeklyReply',json.dumps([dict(id=k,parts=['New'],pose='Sitting',caption='Hello') for k in ids]))
    p.click('#importBatch')
    assert len(ids)==7 and '7 drafts imported' in p.inner_text('#progress')
    b.close()
