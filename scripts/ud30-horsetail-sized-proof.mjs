import {chromium} from "playwright-core";
import fs from "node:fs";
import path from "node:path";
const [out,id]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const errors=[],requests=[];let browser;
const qs={"horsetail-firefall":"?render","coastal-simulation":"?webgl=1","room-at-dawn":"?shot=bed&q=high","sakura-realm":"","nightscape":""};
const ready={"horsetail-firefall":()=>!!window.film,"coastal-simulation":()=>!!window.saltreach?.diagnostics?.ready,"room-at-dawn":()=>!!window.__ready&&!!window.__api,"sakura-realm":()=>!!window.SAKURA?.engine?.renderer,"nightscape":()=>typeof window.__UD_FRAME==="function"};
function deadline(p,ms,label){let timer;return Promise.race([p,new Promise((_,reject)=>timer=setTimeout(()=>reject(Error(label+" timed out")),ms))]).finally(()=>clearTimeout(timer))}
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--use-angle=swiftshader","--enable-unsafe-swiftshader","--mute-audio"]});
 const context=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const page=await context.newPage();await page.addInitScript(()=>{window.__UD_CAPTURE=true;});
 page.on("pageerror",e=>errors.push(String(e).slice(0,300)));
 page.on("console",m=>{if(m.type()==="error"&&errors.length<30)errors.push(m.text().slice(0,300))});
 page.on("response",r=>{if(r.status()>=400&&errors.length<30)errors.push("HTTP "+r.status()+" "+new URL(r.url()).pathname)});
 await page.route("**/*",r=>{const u=new URL(r.request().url());if(u.protocol==="data:"||u.protocol==="blob:")return r.continue();if(u.hostname!=="127.0.0.1"||r.request().resourceType()==="media"||/\.(?:mp3|wav|ogg|m4a|aac|flac|mp4|webm)(?:$|\?)/i.test(u.pathname)){if(requests.length<20)requests.push(u.origin+u.pathname);return r.abort();}return r.continue();});
 await page.goto("http://127.0.0.1:8080/index.html"+qs[id],{waitUntil:"commit",timeout:30000});
 await page.waitForFunction(ready[id],null,{timeout:180000,polling:500});
 if(id==="horsetail-firefall")await page.evaluate(()=>window.film.size(1920,1080));
 if(id==="coastal-simulation")await page.evaluate(()=>{window.saltreach.setQuality("balanced");window.saltreach.setPause(true);});
 for(let n=0;n<10;n++){
  let data,jpeg=false;
  if(id==="horsetail-firefall"){data=await deadline(page.evaluate(f=>window.film.jpeg(2.5+f/30,.95),n),90000,"firefall frame");jpeg=true;}
  else if(id==="coastal-simulation")data=await deadline(page.evaluate(()=>{const g=window.saltreach;g.camera.position.x+=.02;g.renderer.render(g.scene,g.camera);return g.renderer.domElement.toDataURL("image/png")}),90000,"coastal frame");
  else if(id==="room-at-dawn")data=await deadline(page.evaluate(async f=>{const a=window.__api;const c=a.CAMS.bed;const cam={...c,pos:[c.pos[0]+f*.005,c.pos[1],c.pos[2]]};await a.shot({cam,w:1920,h:1080,accum:1,time:2+f/30});return a.renderer.domElement.toDataURL("image/png")},n),90000,"room frame");
  else if(id==="sakura-realm")data=await deadline(page.evaluate(()=>{const g=window.SAKURA;g.tick(1/30);return g.engine.renderer.domElement.toDataURL("image/png")}),90000,"sakura frame");
  else if(id==="nightscape")data=await deadline(page.evaluate(()=>window.__UD_FRAME()),90000,"night sky frame");
  if(jpeg){if(data.startsWith("data:"))data=data.split(",")[1];fs.writeFileSync(path.join(out,"frame-"+String(n).padStart(2,"0")+".jpg"),Buffer.from(data,"base64"));}
  else{if(!data?.startsWith("data:image/png;base64,"))throw Error("Missing direct visual frame");fs.writeFileSync(path.join(out,"frame-"+String(n).padStart(2,"0")+".png"),Buffer.from(data.split(",")[1],"base64"));}
  console.log("NATIVE_CAPTURED="+id+":"+(n+1));
 }
 fs.writeFileSync(path.join(out,"browser.json"),JSON.stringify({id,errors,frames:10,width:1920,height:1080,clock:"native source frames, silent; coastal uses controlled camera movement"}));await context.close();
}catch(e){fs.writeFileSync(path.join(out,"error.json"),JSON.stringify({id,error:String(e),errors,requests,frames:fs.readdirSync(out).filter(x=>/frame-.*\.(png|jpg)$/.test(x)).length}));throw e;}
finally{if(browser)await browser.close();}
