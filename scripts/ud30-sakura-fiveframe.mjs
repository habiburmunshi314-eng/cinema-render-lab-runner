import {chromium} from 'playwright-core';
import fs from 'node:fs';import path from 'node:path';
const [out,id]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const errors=[];let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--mute-audio']});
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});const page=await context.newPage();
 page.on('pageerror',e=>errors.push(String(e).slice(0,500)));
 page.on('response',r=>{if(r.status()>=400&&errors.length<20)errors.push('HTTP '+r.status()+' '+new URL(r.url()).pathname)});
 await page.route('**/*',r=>{const u=new URL(r.request().url());return (u.protocol==='data:'||u.protocol==='blob:'||(u.hostname==='127.0.0.1'&&r.request().resourceType()!=='media'&&!/\.(mp3|wav|ogg|m4a|mp4|webm)$/i.test(u.pathname)))?r.continue():r.abort()});
 await page.goto('http://127.0.0.1:8080/index.html?quality=medium&adaptive=0',{waitUntil:'commit',timeout:30000});
 await page.waitForFunction(()=>window.SAKURA?.engine?.renderer,null,{timeout:180000,polling:500});
 await page.evaluate(()=>{const s=window.SAKURA;s.systems.player.update=()=>{};s.state.time.timeOfDay=18.4;s.state.time.daySpeed=0;s.systems.weather.setWeather?.('clear',.01);s.ctx.camera.position.set(14,2,18);s.ctx.camera.lookAt(0,8,0);s.ctx.camera.updateMatrixWorld(true);for(let i=0;i<3;i++)s.tick(1/30)});
 for(let n=0;n<5;n++){const data=await page.evaluate(n=>{const s=window.SAKURA;s.ctx.camera.position.set(14+n*.018,2,18);s.ctx.camera.lookAt(0,8,0);s.ctx.camera.updateMatrixWorld(true);s.tick(1/30);s.engine.renderer.getContext().finish();return s.engine.renderer.domElement.toDataURL('image/png')},n);if(!data.startsWith('data:image/png;base64,'))throw Error('Missing frame');fs.writeFileSync(path.join(out,'frame-'+String(n).padStart(2,'0')+'.png'),Buffer.from(data.split(',')[1],'base64'));console.log('NATIVE_CAPTURED='+id+':'+(n+1))}
 fs.writeFileSync(path.join(out,'browser.json'),JSON.stringify({id,errors,frames:5,width:1920,height:1080,clock:'original review camera, silent native 5 frame proof'}));await context.close();
}catch(e){fs.writeFileSync(path.join(out,'error.json'),JSON.stringify({id,error:String(e).slice(0,1400),errors,frames:fs.readdirSync(out).filter(x=>x.endsWith('.png')).length}));throw e}finally{if(browser)await browser.close()}
