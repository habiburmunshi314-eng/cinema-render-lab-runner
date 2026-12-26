import * as THREE from 'three';
import { createTerrain } from 'procedural-terrains';
const mode=new URLSearchParams(location.search).get('mode')||'finite';
const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setPixelRatio(1);renderer.setSize(1920,1080,false);
const scene=new THREE.Scene();scene.background=new THREE.Color('#a9c8d6');
const camera=new THREE.PerspectiveCamera(47,1920/1080,1,15000);
let terrain,pipeline,target=new THREE.Vector3(0,140,0),base=new THREE.Vector3(1100,900,1300);
async function init(){
 if(mode==='mini'){
  terrain=await (await import('procedural-terrains/mini')).createMiniTerrain({renderer,mini:{recipe:'cove',quality:'balanced',seed:1337},backdrop:false});
  const f=terrain.mini.framing();target.fromArray(f.target);base.setFromSphericalCoords(f.radius,f.phi,f.theta).add(target);
  pipeline=new (await import('procedural-terrains/render')).TerrainRenderPipeline({renderer,terrains:[terrain]});
 }else{
  terrain=await createTerrain({renderer,configuration:{layout:{chunkCount:4,chunkSize:128},source:{kind:'noise',seed:1337,octaves:7},heightScale:560}});
 }
 scene.add(terrain.object);camera.position.copy(base);camera.lookAt(target);camera.updateMatrixWorld(true);
 await terrain.prepare(camera);
 const Y=new THREE.Vector3(0,1,0);
 window.__terrainFrame=(n)=>{
  camera.position.copy(base).sub(target).applyAxisAngle(Y,n*.0032).add(target);camera.lookAt(target);camera.updateMatrixWorld(true);
  terrain.update(1/30,{camera});if(pipeline)pipeline.render(scene,camera);else renderer.render(scene,camera);
  renderer.getContext().finish();
  return renderer.domElement.toDataURL('image/png');
 };
 window.__terrainFrame(0);window.__ready=true;
}
init().catch(e=>{window.__error=String(e.stack||e);console.error(e)});
