import * as THREE from 'three';
import { PRESETS,buildBuilding } from 'cheoma/building';
const mode=new URLSearchParams(location.search).get('mode')||'palace';
const preset=mode==='palace'?'korea':mode==='temple'?'temple':'giwa';
try{
 const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 renderer.setPixelRatio(1);renderer.setSize(1920,1080,false);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;
 const scene=new THREE.Scene();scene.background=new THREE.Color('#13181e');scene.fog=new THREE.Fog('#13181e',65,230);
 const building=buildBuilding({...PRESETS[preset]});building.traverse(o=>{if(o.isMesh||o.isInstancedMesh){o.castShadow=true;o.receiveShadow=true}});scene.add(building);
 const bounds=new THREE.Box3().setFromObject(building),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
 if(!Number.isFinite(size.x)||size.x<1)throw Error('Invalid source building');
 const span=Math.max(size.x,size.z,size.y*1.5,1),target=center.clone();target.y=Math.max(center.y*.82,1.4);
 const camera=new THREE.PerspectiveCamera(36,1920/1080,Math.max(.05,span*.008),Math.max(160,span*12));
 const base=new THREE.Vector3(center.x+span*.72,target.y+span*.34,center.z+span*1.22);
 const hemi=new THREE.HemisphereLight(0xccdeed,0x3b3030,.85),sun=new THREE.DirectionalLight(0xffd1a1,3.45);sun.position.set(26,38,32);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-span*1.25,right:span*1.25,top:span*1.25,bottom:-span*1.25,near:1,far:160});sun.shadow.camera.updateProjectionMatrix();sun.shadow.bias=-.0002;sun.shadow.normalBias=.035;const rim=new THREE.DirectionalLight(0x8db8ff,1.35);rim.position.set(center.x-span,span*.85,center.z-span);scene.add(hemi,sun,rim);
 const ground=new THREE.Mesh(new THREE.PlaneGeometry(300,300),new THREE.MeshStandardMaterial({color:0x303940,roughness:.83}));ground.rotation.x=-Math.PI/2;ground.position.y=-.055;ground.receiveShadow=true;scene.add(ground);
 const Y=new THREE.Vector3(0,1,0);
 window.__buildingFrame=n=>{camera.position.copy(base).sub(target).applyAxisAngle(Y,n*.006).add(target);camera.lookAt(target);camera.updateMatrixWorld(true);renderer.render(scene,camera);renderer.getContext().finish();return renderer.domElement.toDataURL('image/png')};
 window.__buildingFrame(0);window.__ready=true;
}catch(e){window.__error=String(e.stack||e);console.error(e)}
