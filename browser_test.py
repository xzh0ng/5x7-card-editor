"""Optional development check: uv run --with playwright --with pillow --with psd-tools python browser_test.py."""
import io
import tempfile
import zipfile
from pathlib import Path
from PIL import Image
from psd_tools import PSDImage
from playwright.sync_api import sync_playwright

URL='http://127.0.0.1:8877/card-studio-pages/'
with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
    folder=Path(folder)
    for name,size,color in [('reference',(1000,700),'blue'),('task',(4000,2800),'red'),('portrait',(700,1000),'green')]:
        Image.new('RGB',size,color).save(folder/f'{name}.jpg',dpi=(size[0]/10,)*2)
    PSDImage.frompil(Image.new('RGB',(1000,700),'orange')).save(folder/'source.psd')
    browser=p.chromium.launch(executable_path='/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100},accept_downloads=True)
    errors=[]; requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append((r.method,r.url)))
    page.goto(URL)
    page.locator('#referenceFiles').set_input_files(str(folder/'reference.jpg'))
    page.wait_for_function("document.querySelector('#references').options.length===1")
    page.locator('#taskFiles').set_input_files([str(folder/'task.jpg'),str(folder/'portrait.jpg'),str(folder/'source.psd')])
    page.wait_for_function("document.querySelectorAll('.task').length===3",timeout=30000)
    page.locator('#proof').wait_for(state='visible',timeout=30000)
    page.locator('#syncLocation').click()
    assert 'Synced' in page.locator('#syncStatus').inner_text()
    page.locator('#zoom').fill('1.5');page.locator('#zoom').dispatch_event('input')
    assert page.locator('#referenceCanvas').evaluate('(e)=>e.style.width')=='150%'
    assert page.locator('#taskCanvas').evaluate('(e)=>e.style.width')=='150%'
    page.locator('#clearance').fill('.6');page.locator('#clearance').dispatch_event('change')
    page.wait_for_function("document.querySelector('#previewError').textContent.includes('clearance')")
    page.locator('#scale_to_fit').check()
    page.wait_for_function("document.querySelector('#dimensions').textContent.includes('SCALED')")
    page.locator('#scale_to_fit').uncheck()
    page.locator('#clearance').fill('.25');page.locator('#clearance').dispatch_event('change')
    with page.expect_download(timeout=30000) as download:
        page.locator('#export').click()
    saved=folder/'batch.zip';download.value.save_as(saved)
    with zipfile.ZipFile(saved) as z:
        assert len(z.namelist())==3
        with Image.open(io.BytesIO(z.read('task_guidelines.jpg'))) as im:
            assert im.size==(4400,3400)
            assert im.info['dpi']==(400,400)
            assert im.info.get('icc_profile')
        with Image.open(io.BytesIO(z.read('portrait_guidelines.jpg'))) as im:
            assert im.size==(850,1100)
            assert im.info['dpi']==(100,100)
        with Image.open(io.BytesIO(z.read('source_guidelines.jpg'))) as im:
            assert im.size==(1100,850)
    # Verify the renderer independently of UI state, using actual worker messages.
    page.evaluate('''() => { const worker=new Worker('./worker.js'); let seq=0; const jobs=new Map(); worker.onmessage=({data})=>{const j=jobs.get(data.id); jobs.delete(data.id);data.error?j.reject(Error(data.error)):j.resolve(data.result);}; window.rpc=(type,data)=>new Promise((resolve,reject)=>{const id=++seq;jobs.set(id,{resolve,reject});worker.postMessage({id,type,data});}); }''')
    ids=page.evaluate('''async()=>{const file=(name,color,w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.fillStyle=color;x.fillRect(0,0,w,h);return new Promise(res=>c.toBlob(b=>res(new File([b],name,{type:'image/jpeg'})),'image/jpeg'));}; return [await rpc('import',await file('ref.jpg','blue',1000,700)),await rpc('import',await file('task.jpg','red',1000,700))];}''')
    edit={'reference':ids[0]['id'],'task':ids[1]['id'],'reference_rotation':0,'task_rotation':0,'patch_rotation':0,'mode':'rectangle','panel':'left','crop':{'x':0,'y':0,'w':.1,'h':.1},'replacement':{'x':0,'y':0,'w':.05,'h':.05},'placement':{'x':.1,'y':.1,'w':.1,'h':.1},'guides':False,'clearance':.25,'mark_length':.25,'thickness':.5,'scale_to_fit':False}
    result=page.evaluate('''async e=>{const out=await rpc('export',e);return {bytes:Array.from(new Uint8Array(await out.blob.arrayBuffer())),meta:out.card_inches};}''',edit)
    with Image.open(io.BytesIO(bytes(result['bytes']))) as im:
        assert im.size==(1000,700)
        assert im.getpixel((20,20))[0]>240 and im.getpixel((20,20))[2]>240
        assert im.getpixel((150,100))[2]>240
        assert im.getpixel((800,300))[0]>240 and im.getpixel((800,300))[2]<10
    edit['guides']=True;edit['task_rotation']=90;edit['reference_rotation']=270;edit['patch_rotation']=90
    result=page.evaluate('''async e=>{const out=await rpc('export',e);return Array.from(new Uint8Array(await out.blob.arrayBuffer()));}''',edit)
    with Image.open(io.BytesIO(bytes(result))) as im: assert im.size==(850,1100)
    page.set_viewport_size({'width':390,'height':844})
    page.locator('#resetZoom').click()
    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    assert not errors,errors
    assert not [(method,url) for method,url in requests if method!='GET' or '/api/' in url],requests
    assert all(url.startswith(('http://127.0.0.1:8877/','blob:','data:')) for _,url in requests),requests
    browser.close()
    print('PASS: JPEG+PSD, shared zoom, sync, batch ZIP, 400 DPI letter output, portrait, rotations, custom clearing, clearance/scaling, mobile layout. No backend calls, uploads, external requests, or JS errors.')
