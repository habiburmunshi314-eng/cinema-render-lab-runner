import {chromium} from "playwright-core";import fs from "node:fs";import path from "node:path";
const out=process.argv[2],errors=[],blocked=[];fs.mkdirSync(out,{recursive:true});let browser;
try{browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--use-angle=swiftshader","--enable-unsafe-swiftshader","--mute-audio","--disable-gpu-watchdog"]});const ctx=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});const page=await ctx.newPage();
page.on("pageerror",e=>errors.push(String(e).slice(0,400)));page.on("console",m=>{if(m.type()==="error"&&errors.length<30)errors.push(m.text().slice(0,300))});page.on("response",r=>{if(r.status()>=400&&errors.length<30)errors.push("HTTP "+r.status()+" "+new URL(r.url()).pathname)});
await page.route("**/*",r=>{const u=new URL(r.request().url());if(u.protocol==="data:"||u.protocol==="blob:")return r.continue();if(u.hostname!=="127.0.0.1"||r.request().resourceType()==="media"||/\.(mp3|wav|ogg|m4a|aac|flac|mp4|webm)$/i.test(u.pathname)){blocked.push(u.origin+u.pathname);return r.abort()}return r.continue()});
await page.goto("http://127.0.0.1:8080/?w=1920&h=1080&zones=terrain,pond,bridge&scale=1&msaa=1&samples=1&shadow=2048&t=14.5",{waitUntil:"commit",timeout:30000});
await page.waitForFunction(()=>window.__temple?.ready===true,null,{timeout:180000,polling:500});
for(let [kind,start] of [["lotus",14.5],["koi",21.5]]){const dir=path.join(out,kind);fs.mkdirSync(dir,{recursive:true});try{
for(let i=0;i<5;i++){const data=await page.evaluate(t=>{window.__temple.renderAt(t);return window.__temple.frameDataURL("image/png")},start+i/30);if(!data?.startsWith("data:image/png;base64,"))throw Error("missing native PNG");fs.writeFileSync(path.join(dir,"frame-"+String(i).padStart(2,"0")+".png"),Buffer.from(data.split(",")[1],"base64"));console.log("NATIVE_CAPTURED=codefilms-"+kind+":"+(i+1))}
fs.writeFileSync(path.join(dir,"browser.json"),JSON.stringify({id:"codefilms-"+kind,frames:5,width:1920,height:1080,errors,blocked,stats:await page.evaluate(()=>window.__temple.stats()),clock:"original native procedural pond shots, no external media"}));
}catch(e){fs.writeFileSync(path.join(dir,"error.json"),JSON.stringify({id:"codefilms-"+kind,error:String(e),errors,blocked}));}}
await ctx.close();
}catch(e){fs.writeFileSync(path.join(out,"error.json"),JSON.stringify({error:String(e),errors,blocked}));throw e}finally{if(browser)await browser.close()}
