import * as THREE from 'three';
import { createVillage } from 'cheoma';
try{
 const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 renderer.setPixelRatio(1);renderer.setSize(1920,1080,false);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;
 const scene=new THREE.Scene();scene.background=new THREE.Color('#b2c0c6');scene.fog=new THREE.Fog('#b2c0c6',120,650);
 const village=createVillage({seed:7,scale:'hamlet',includeTemple:true,includePalace:false});
 scene.add(village.group);village.group.updateMatrixWorld(true);
 const proxies=village.getPickProxies().filter(p=>p.cameraFraming?.position&&p.cameraFraming?.target);
 if(!proxies.length)throw Error('Source scene has no curated framing');
 const p=proxies[0],target=p.cameraFraming.target.clone(),base=p.cameraFraming.position.clone().sub(target).multiplyScalar(1.45).add(target);base.y+=7;
 const camera=new THREE.PerspectiveCamera(49,1920/1080,.1,1200);
 const hemi=new THREE.HemisphereLight(0xe3edf7,0x665744,1.35),sun=new THREE.DirectionalLight(0xffd9a7,3.0);
 sun.position.copy(target).add(new THREE.Vector3(55,65,50));sun.target.position.copy(target);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-60,right:60,top:60,bottom:-60,near:1,far:250});sun.shadow.camera.updateProjectionMatrix();sun.shadow.bias=-.0002;sun.shadow.normalBias=.04;scene.add(sun,sun.target,hemi);
 const Y=new THREE.Vector3(0,1,0);
 window.__buildingFrame=n=>{camera.position.copy(base).sub(target).applyAxisAngle(Y,n*.004).add(target);camera.lookAt(target);camera.updateMatrixWorld(true);renderer.render(scene,camera);renderer.getContext().finish();return renderer.domElement.toDataURL('image/png')};
 window.__buildingFrame(0);window.__ready=true;
}catch(e){window.__error=String(e.stack||e);console.error(e)}
