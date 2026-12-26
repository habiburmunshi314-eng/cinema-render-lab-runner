import {chromium} from "playwright-core";
import fs from "node:fs";
import path from "node:path";
const [root,out,id]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const errors=[],requests=[],received=[];
let browser;
const qs={
 navis:"", "open-water":"?render&q=rt&scale=1",
 "jungle-trail":"#manual&tier=high", athenaion:"?quality=preview&w=1920&h=1080&mode=still&shot=1",
 "golden-temple":"?mode=still&skipfirst&w=1920&h=1080&spp=1",
 napali:"?mode=drone&offline&post&rs=1", monolithwilds:"?shot"
};
const ready={
 navis:()=>typeof window.__UD_FRAME==="function",
 "open-water":()=>!!window.app,
 "jungle-trail":()=>!!window.__game?.renderer,
 athenaion:()=>!!window.__READY&&typeof window.__renderVideoFrame==="function",
 "golden-temple":()=>!!window.__READY&&typeof window.__renderView==="function"&&!window.__ERROR,
 napali:()=>!!window.__ready&&typeof window.renderAt==="function",
 monolithwilds:()=>!!window.__MW?.ready
};
function deadline(p,ms,label){let timer;return Promise.race([p,new Promise((_,reject)=>timer=setTimeout(()=>reject(Error(label+" timed out")),ms))]).finally(()=>clearTimeout(timer))}
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--use-angle=swiftshader","--enable-unsafe-swiftshader","--mute-audio"]});
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const page=await context.newPage();
 page.on("pageerror",e=>errors.push(String(e).slice(0,350)));
 page.on("console",m=>{if(m.type()==="error"&&errors.length<30)errors.push(m.text().slice(0,350))});
 await page.route("**/*",async r=>{
  const u=new URL(r.request().url());
  if(id==="napali"&&u.hostname==="127.0.0.1"&&u.pathname==="/frame"&&r.request().method()==="POST"){
   const w=+u.searchParams.get("w"),h=+u.searchParams.get("h"),n=+u.searchParams.get("i"),b=r.request().postDataBuffer();
   if(w===1920&&h===1080&&n>=0&&n<10&&b?.length===w*h*4){fs.writeFileSync(path.join(out,"frame-"+String(n).padStart(2,"0")+".rgba"),b);received.push(n);}
   return r.fulfill({status:200,body:"ok"});
  }
  if(u.protocol==="data:"||u.protocol==="blob:")return r.continue();
  if(u.hostname!=="127.0.0.1"||r.request().resourceType()==="media"||/\.(?:mp3|ogg|wav|m4a|flac|mp4|webm|aac)(?:$|\?)/i.test(u.pathname)){if(requests.length<30)requests.push(u.origin+u.pathname);return r.abort();}
  return r.continue();
 });
 page.on("response",r=>{if(r.status()>=400&&errors.length<30)errors.push("HTTP "+r.status()+" "+new URL(r.url()).pathname)});
 await page.goto("http://127.0.0.1:8080/index.html"+qs[id],{waitUntil:"commit",timeout:30000});
 await page.waitForFunction(ready[id],null,{timeout:160000,polling:500});
 if(id==="jungle-trail")await deadline(page.evaluate(()=>{const g=window.__game;g.setPaused(true);g.goTo(.225);g.walker.setAuto(.225,"walk");g.walker.pitch=.1;g.render();g.render();}),90000,"jungle warmup");
 for(let n=0;n<10;n++){
  let data;
  if(id==="navis")data=await deadline(page.evaluate(()=>window.__UD_FRAME()),90000,"navis frame");
  else if(id==="open-water")data=await deadline(page.evaluate(f=>{const g=window.app;g.filmFrame(2+f/30,1/30,2);g.gl.finish();return g.canvas.toDataURL("image/png")},n),90000,"ocean frame");
  else if(id==="jungle-trail")data=await deadline(page.evaluate(()=>{const g=window.__game;g.step(1/30);g.render();return g.renderer.domElement.toDataURL("image/png")}),90000,"jungle frame");
  else if(id==="athenaion")data=await deadline(page.evaluate(f=>window.__renderVideoFrame(0,45+f,1,0),n),90000,"Athens frame");
  else if(id==="golden-temple")data=await deadline(page.evaluate(f=>window.__renderView("shot=1&t="+(2+f/30)+"&spp=1&fi="+(f+1)),n),90000,"temple frame");
  else if(id==="napali"){await deadline(page.evaluate(f=>window.renderAt(3+f/30,1,0,f,30),n),90000,"coast frame");if(!received.includes(n))throw Error("missing exact raw frame");continue;}
  else if(id==="monolithwilds"){await page.waitForFunction(f=>window.__MW.frame>=f,await page.evaluate(()=>window.__MW.frame+1),{timeout:90000,polling:250});data=await page.evaluate(()=>document.getElementById("world").toDataURL("image/png"));}
  if(!data?.startsWith("data:image/png;base64,"))throw Error("Missing native PNG buffer");
  fs.writeFileSync(path.join(out,"frame-"+String(n).padStart(2,"0")+".png"),Buffer.from(data.split(",")[1],"base64"));
  console.log("NATIVE_CAPTURED="+id+":"+(n+1));
 }
 fs.writeFileSync(path.join(out,"browser.json"),JSON.stringify({id,errors,frames:10,width:1920,height:1080,clock:"native capture; monolith uses sequential rendering clock; others source-specific frame clock"}));
 await context.close();
}catch(e){fs.writeFileSync(path.join(out,"error.json"),JSON.stringify({id,error:String(e),errors,requests,frames:fs.readdirSync(out).filter(f=>f.endsWith(".png")||f.endsWith(".rgba")).length}));throw e;}
finally{if(browser)await browser.close();}
