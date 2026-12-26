import {chromium} from "playwright-core";import fs from "node:fs";import path from "node:path";
const out=process.argv[2],errors=[],blocked=[];fs.mkdirSync(out,{recursive:true});let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:["--no-sandbox","--disable-dev-shm-usage","--use-angle=swiftshader","--enable-unsafe-swiftshader","--mute-audio","--disable-gpu-watchdog"]});
 const ctx=await browser.newContext({viewport:{width:1920,height:1080},deviceScaleFactor:1});const page=await ctx.newPage();
 page.on("pageerror",e=>errors.push(String(e).slice(0,400)));
 page.on("console",m=>{if(m.type()==="error"&&errors.length<40)errors.push(m.text().slice(0,300))});
 page.on("response",r=>{if(r.status()>=400&&errors.length<40)errors.push("HTTP "+r.status()+" "+new URL(r.url()).pathname)});
 await page.route("**/*",r=>{const u=new URL(r.request().url());if(u.protocol==="data:"||u.protocol==="blob:")return r.continue();if(u.hostname!=="127.0.0.1"||r.request().resourceType()==="media"||/\.(mp3|wav|ogg|m4a|aac|flac|mp4|webm)$/i.test(u.pathname)){blocked.push(u.origin+u.pathname);return r.abort()}return r.continue()});
 await page.goto("http://127.0.0.1:8080/?mode=still&skipfirst&w=1920&h=1080&q=preview&spp=1&modules=pagoda,terrain",{waitUntil:"commit",timeout:30000});
 await page.waitForFunction(()=>window.__READY===true||window.__ERROR,null,{timeout:240000,polling:500});
 const e=await page.evaluate(()=>window.__ERROR);if(e)throw Error(e);
 for(let i=0;i<5;i++){const t=4.5+i/30;const data=await page.evaluate(t=>window.__renderView("shot=3&t="+t+"&spp=1&fi="+Math.round(t*30)+"&dof=0&ao=0"),t);if(!data?.startsWith("data:image/png;base64,"))throw Error("missing native PNG");fs.writeFileSync(path.join(out,"frame-"+String(i).padStart(2,"0")+".png"),Buffer.from(data.split(",")[1],"base64"));console.log("NATIVE_CAPTURED=golden-temple:"+(i+1))}
 fs.writeFileSync(path.join(out,"browser.json"),JSON.stringify({id:"golden-temple",frames:5,width:1920,height:1080,errors,blocked,sourceRenderer:await page.evaluate(()=>window.__info),view:"Original pagoda and terrain modules, original shot 3, preview quality, conceptual Japanese pagoda"}));await ctx.close();
}catch(e){fs.writeFileSync(path.join(out,"error.json"),JSON.stringify({id:"golden-temple",error:String(e),errors,blocked,frames:fs.readdirSync(out).filter(x=>x.startsWith("frame-")).length}));throw e}finally{if(browser)await browser.close()}
