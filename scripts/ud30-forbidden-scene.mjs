import * as THREE from 'three';
import {TextureLibrary} from './src/utils/TextureLibrary.js';
import {buildCornerTower} from './src/scene/RoofBuilder.js';
let seed=1961;Math.random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
try{const lib=new TextureLibrary({quality:"sd",anisotropy:4});const renderer=new THREE.WebGLRenderer({canvas:document.querySelector("canvas"),antialias:true,preserveDrawingBuffer:true});renderer.setSize(1920,1080,false);renderer.setPixelRatio(1);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const scene=new THREE.Scene();scene.background=new THREE.Color("#19232f");scene.fog=new THREE.Fog("#19232f",65,220);
const tower=buildCornerTower(lib,{size:12});tower.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true}});scene.add(tower);
const b=new THREE.Box3().setFromObject(tower),c=b.getCenter(new THREE.Vector3()),s=b.getSize(new THREE.Vector3());if(!Number.isFinite(s.x)||s.x<2)throw Error("invalid procedural model");const span=Math.max(s.x,s.y*1.25,s.z);
const camera=new THREE.PerspectiveCamera(39,1920/1080,.1,500);
let base=new THREE.Vector3(c.x+span*.77,c.y+span*.45,c.z+span*1.36);
const hemi=new THREE.HemisphereLight(0xe5ecff,0x51413a,1.1),sun=new THREE.DirectionalLight(0xffd5a5,3.4),rim=new THREE.DirectionalLight(0x92b9ff,1.1);sun.position.set(20,32,26);rim.position.set(-18,12,-18);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-span*1.2,right:span*1.2,top:span*1.2,bottom:-span*1.2,near:.1,far:100});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.018;scene.add(hemi,sun,rim);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(180,180),new THREE.MeshStandardMaterial({color:0x303940,roughness:.85}));floor.rotation.x=-Math.PI/2;floor.position.y=-.02;floor.receiveShadow=true;scene.add(floor);
const axis=new THREE.Vector3(0,1,0);window.__frame=t=>{camera.position.copy(base).sub(c).applyAxisAngle(axis,t*.16).add(c);camera.lookAt(c);camera.updateMatrixWorld(true);renderer.render(scene,camera);renderer.getContext().finish();return renderer.domElement.toDataURL("image/png")};window.__frame(0);window.__READY=true
}catch(e){window.__ERROR=String(e.stack||e);console.error(e)}
