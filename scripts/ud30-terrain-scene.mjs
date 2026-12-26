import * as THREE from 'three';
import {createInfiniteTerrain} from 'procedural-terrains/infinite';
import {createWater} from 'procedural-terrains/water';
import {createClouds} from 'procedural-terrains/clouds';
import {TerrainRenderPipeline} from 'procedural-terrains/render';
const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setPixelRatio(1);renderer.setSize(1920,1080,false);
const scene=new THREE.Scene();scene.background=new THREE.Color("#9dc3d1");scene.fog=new THREE.Fog("#9dc3d1",360,1700);
const camera=new THREE.PerspectiveCamera(52,1920/1080,1,1700);
async function init(){
 const terrain=await createInfiniteTerrain({renderer,configuration:{layout:{chunkSize:128,viewRadius:5,cacheResolution:128},source:{kind:"noise",seed:1337,octaves:7},heightScale:220,seaLevel:20}});
 scene.add(terrain.object);camera.position.set(0,240,180);camera.lookAt(0,100,-240);camera.updateMatrixWorld(true);await terrain.prepare(camera);
 const ground=terrain.sampleHeight(0,180),ahead=terrain.sampleHeight(0,-240);
 if(!Number.isFinite(ground)||!Number.isFinite(ahead))throw Error("missing source height");
 const y=ground+100,targetY=ahead+34;camera.position.set(0,y,180);camera.lookAt(0,targetY,-240);camera.updateMatrixWorld(true);
 const water=await createWater({terrain,mode:"realistic"});
 const clouds=await createClouds({terrain,mode:"legacy"});
 const pipeline=new TerrainRenderPipeline({renderer,terrains:[terrain]});await terrain.prepare(camera);
 window.__terrainFrame=n=>{const z=180-n*1.35;camera.position.set(n*.14,y,z);camera.lookAt(0,targetY,-240);camera.updateMatrixWorld(true);terrain.update(1/30,{camera});pipeline.render(scene,camera);renderer.getContext().finish();return renderer.domElement.toDataURL("image/png")};window.__terrainFrame(0);window.__ready=true;
}
init().catch(e=>{window.__error=String(e.stack||e);console.error(e)});
