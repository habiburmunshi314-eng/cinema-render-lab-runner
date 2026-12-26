import {chromium} from "playwright-core";
import fs from "node:fs";
import path from "node:path";
const [root,out,id]=process.argv.slice(2);
fs.mkdirSync(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--use-angle=swiftshader","--enable-unsafe-swiftshader","--enable-unsafe-webgpu","--mute-audio","--disable-background-networking"]});
try{
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const page=await context.newPage();
 const errors=[];
 page.on("pageerror",e=>errors.push(String(e).slice(0,300)));
 // No media, fonts, analytics, external images, external scripts or network requests.
 await page.route("**/*",r=>{
  const u=new URL(r.request().url());
  if(u.protocol==="data:"||u.protocol==="blob:")return r.continue();
  if(u.hostname!=="127.0.0.1"||r.request().resourceType()==="media"||/\.(?:mp3|ogg|wav|m4a|flac|mp4|webm|aac)(?:$|\?)/i.test(u.pathname))return r.abort();
  return r.continue();
 });
 await page.goto("http://127.0.0.1:8080/index.html",{waitUntil:"domcontentloaded",timeout:30000});
 await page.waitForFunction(()=>[...document.querySelectorAll("canvas")].some(c=>c.width>=360&&c.height>=200),null,{timeout:90000});
 // Never trigger an audio gesture. Hide developer overlays only, not visual canvas.
 await page.addStyleTag({content:".lil-gui,.tp-dfwv,#hud,#stats,#boot,.stats,.gui,.debug-overlay{display:none!important}"});
 await page.waitForTimeout(5000);
 for(let n=0;n<15;n++){
   await page.screenshot({path:path.join(out,"frame-"+String(n).padStart(2,"0")+".png"),timeout:30000});
   await page.waitForTimeout(34);
 }
 fs.writeFileSync(path.join(out,"browser.json"),JSON.stringify({id,errors,frames:15,width:1920,height:1080,clock:"15 actual sequential display captures; not a full deterministic film test"}));
 await context.close();
}finally{await browser.close();}
