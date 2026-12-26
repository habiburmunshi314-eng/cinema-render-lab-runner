import {chromium} from "playwright-core";
import fs from "node:fs";
import path from "node:path";
const out=process.argv[2],errors=[],blocked=[]; fs.mkdirSync(out,{recursive:true});
let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--use-angle=swiftshader","--enable-unsafe-swiftshader","--mute-audio","--disable-gpu-watchdog"]});
 const ctx=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const page=await ctx.newPage();
 await page.addInitScript(()=>{const real=performance.now.bind(performance);performance.now=()=>window.__vclock===undefined?real():1e7+window.__vclock*1000;});
 page.on("pageerror",e=>errors.push(String(e).slice(0,400)));
 page.on("console",m=>{if(m.type()==="error"&&errors.length<40)errors.push(m.text().slice(0,300))});
 page.on("response",r=>{if(r.status()>=400&&errors.length<40)errors.push("HTTP "+r.status()+" "+new URL(r.url()).pathname)});
 await page.route("**/*",r=>{const u=new URL(r.request().url());if(u.protocol==="data:"||u.protocol==="blob:")return r.continue();if(u.hostname!=="127.0.0.1"||r.request().resourceType()==="media"||/\.(mp3|wav|ogg|m4a|aac|flac|mp4|webm)$/i.test(u.pathname)){blocked.push(u.origin+u.pathname);return r.abort()}return r.continue()});
 await page.goto("http://127.0.0.1:8080/?capture=1&video=1&view=golden-hour&shot=ref4&q=high&ao=0",{waitUntil:"commit",timeout:30000});
 await page.waitForFunction(()=>window.__captureReady===true,null,{timeout:240000,polling:500});
 const cdp=await ctx.newCDPSession(page);
 await page.evaluate(()=>window.__api.set("grade.grain",0));
 for(let i=0;i<5;i++){
  const t=2.5+i/30;
  const ok=await page.evaluate(async t=>{const a=window.__api.shots.ref4,b=window.__api.shots.ref3,u=t/10;return window.__api.videoFrame({pos:a.pos.map((v,j)=>v+(b.pos[j]-v)*u),yaw:a.yaw+(b.yaw-a.yaw)*u,pitch:a.pitch+(b.pitch-a.pitch)*u,fov:a.fov+(b.fov-a.fov)*u},t)},t);
  if(ok!==true)throw Error("native frame refused");
  const {data}=await cdp.send("Page.captureScreenshot",{format:"jpeg",quality:92,optimizeForSpeed:true,fromSurface:true});
  fs.writeFileSync(path.join(out,"frame-"+String(i).padStart(2,"0")+".jpg"),Buffer.from(data,"base64"));
  console.log("NATIVE_CAPTURED=casa-ocaso:"+(i+1));
 }
 fs.writeFileSync(path.join(out,"browser.json"),JSON.stringify({id:"casa-ocaso",frames:5,width:1920,height:1080,errors,blocked,renderer:"WebGPURenderer WebGL fallback; original scene/videoFrame, golden-hour CC0 source; audio removed"}));
 await ctx.close();
}catch(e){fs.writeFileSync(path.join(out,"error.json"),JSON.stringify({id:"casa-ocaso",error:String(e),errors,blocked,frames:fs.readdirSync(out).filter(x=>x.startsWith("frame-")).length}));throw e}finally{if(browser)await browser.close()}
