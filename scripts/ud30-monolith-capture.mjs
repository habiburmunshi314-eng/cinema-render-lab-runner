import {chromium} from 'playwright-core';
import fs from 'node:fs';import path from 'node:path';
const [out,id]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const errors=[];let browser;
const site=id.replace('monolith-','');
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--mute-audio']});
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});const page=await context.newPage();
 page.on('pageerror',e=>errors.push(String(e).slice(0,500)));
 page.on('response',r=>{if(r.status()>=400&&errors.length<20)errors.push('HTTP '+r.status()+' '+new URL(r.url()).pathname)});
 await page.route('**/*',r=>{const u=new URL(r.request().url());return (u.protocol==='data:'||u.protocol==='blob:'||(u.hostname==='127.0.0.1'&&r.request().resourceType()!=='media'&&!/\.(mp3|wav|ogg|m4a|mp4|webm)$/i.test(u.pathname)))?r.continue():r.abort()});
 const q=new URLSearchParams({shot:'',q:'medium',modules:'sky,terrain,water,rocks,landmark:'+site});
 await page.goto('http://127.0.0.1:8080/index.html?'+q,{waitUntil:'domcontentloaded',timeout:60000});
 await page.waitForFunction(()=>window.__MW?.ready,null,{timeout:220000,polling:500});
 const initial=await page.evaluate(site=>{const m=window.__MW,landmark=m.ctx.landmarks.find(x=>x.site.id===site);if(!landmark?.viewpoints?.length)throw Error('No original curated camera');const v=landmark.viewpoints[0];m.setHour(v.hour??17.5);m.setView(v.pos,v.look);return {pos:v.pos,look:v.look,errors:m.errors,modules:m.modules}},site);
 if(initial.errors.length||Object.values(initial.modules).some(m=>!m.ok))throw Error('Source module failure: '+JSON.stringify(initial.errors).slice(0,600));
 for(let n=0;n<10;n++){const data=await page.evaluate(({n,initial})=>{const m=window.__MW,c=m.ctx,T=m.THREE,look=new T.Vector3(...initial.look),pos=new T.Vector3(...initial.pos).sub(look).applyAxisAngle(new T.Vector3(0,1,0),n*.0028).add(look);m.setView(pos.toArray(),initial.look);c.tick(1/30,n/30);c.render(1/30);c.renderer.getContext().finish();return c.canvas.toDataURL('image/png')},{n,initial});if(!data.startsWith('data:image/png;base64,'))throw Error('Missing actual frame');fs.writeFileSync(path.join(out,'frame-'+String(n).padStart(2,'0')+'.png'),Buffer.from(data.split(',')[1],'base64')); console.log('NATIVE_CAPTURED='+id+':'+(n+1))}
 errors.push(...await page.evaluate(()=>window.__MW.errors));
 fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify({id,errors,frames:10,width:1920,height:1080,clock:'source curated camera and manual deterministic frame tick, isolated selected landmark'}));await context.close();
}catch(e){fs.writeFileSync(path.join(out,'error.json'),JSON.stringify({id,error:String(e).slice(0,1400),errors,frames:fs.readdirSync(out).filter(x=>x.endsWith('.png')).length}));throw e}finally{if(browser)await browser.close()}
