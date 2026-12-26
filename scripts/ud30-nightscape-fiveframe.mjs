import {chromium} from 'playwright-core';
import fs from 'node:fs';import path from 'node:path';
const [out,id]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const errors=[];let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--mute-audio']});
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});const page=await context.newPage();
 await page.addInitScript(()=>{window.__cloudDebug={bakeN:64,scale:.5,t:2,frozen:true,frames:1}});
 page.on('pageerror',e=>errors.push(String(e).slice(0,500)));
 page.on('response',r=>{if(r.status()>=400&&errors.length<20)errors.push('HTTP '+r.status()+' '+new URL(r.url()).pathname)});
 await page.route('**/*',r=>{const u=new URL(r.request().url());return (u.protocol==='data:'||u.protocol==='blob:'||(u.hostname==='127.0.0.1'&&r.request().resourceType()!=='media'&&!/\.(mp3|wav|ogg|m4a|mp4|webm)$/i.test(u.pathname)))?r.continue():r.abort()});
 await page.goto('http://127.0.0.1:8080/index.html',{waitUntil:'commit',timeout:30000});
 await page.waitForFunction(()=>window.__done&&window.__cloudScene,{},{timeout:240000,polling:500});
 for(let n=0;n<5;n++){const data=await page.evaluate(()=>{window.__cloudScene.advance(1/30);const canvas=Array.from(document.querySelectorAll('canvas')).find(c=>c.width===1920&&c.height===1080);if(!canvas)throw Error("Missing native canvas");return canvas.toDataURL('image/png')});if(!data.startsWith('data:image/png;base64,'))throw Error('Missing frame');fs.writeFileSync(path.join(out,'frame-'+String(n).padStart(2,'0')+'.png'),Buffer.from(data.split(',')[1],'base64'));console.log('NATIVE_CAPTURED='+id+':'+(n+1))}
 fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify({id,errors,frames:5,width:1920,height:1080,clock:'native original debug frame API after source cloud bake, procedural moon texture; no audio'}));await context.close();
}catch(e){fs.writeFileSync(path.join(out,'error.json'),JSON.stringify({id,error:String(e).slice(0,1400),errors,frames:fs.readdirSync(out).filter(x=>x.endsWith('.png')).length}));throw e}finally{if(browser)await browser.close()}
