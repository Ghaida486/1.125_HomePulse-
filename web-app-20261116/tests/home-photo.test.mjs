import test from 'node:test';
import assert from 'node:assert/strict';
import {mountHomePhoto} from '../public/home-photo.js';
class Element {
  constructor(){this.children=[];this.hidden=false;this.textContent='';this.events={};this.attributes={};this.classList={add(){},remove(){},toggle(){}};this.nodes=new Map()}
  querySelector(key){if(!this.nodes.has(key))this.nodes.set(key,new Element());return this.nodes.get(key)}
  setAttribute(k,v){this.attributes[k]=v} removeAttribute(k){delete this.attributes[k]}
  replaceChildren(...children){this.children=children} append(...children){this.children.push(...children)}
  addEventListener(event,fn){this.events[event]=fn} click(){return this.events.click?.()}
  getContext(){return {fillRect(){},drawImage(){}}}
  toDataURL(){return 'data:image/jpeg;base64,/9j/4AAA/9k='}
}
async function fixture(suggestion,run){
  const saved={document:globalThis.document,Image:globalThis.Image,fetch:globalThis.fetch};
  globalThis.document={createElement:()=>new Element()};
  globalThis.Image=class {naturalWidth=1000;naturalHeight=800;async decode(){}};
  let uploads=0;
  globalThis.fetch=async(_,options={})=>{if(options.method!=='POST')return {ok:true,json:async()=>({configured:true})};uploads++;return {ok:true,json:async()=>suggestion}};
  try{const container=new Element();const confirmations=[];let latest;
    const mounted=mountHomePhoto(container,{onConfirm:k=>confirmations.push(k),onChange:p=>latest=p});
    await container.querySelector('.photo-file').events.change({target:{files:[new File(['image'],'home.jpg',{type:'image/jpeg'})],value:''}});
    await run({container,mounted,confirmations,uploads,latest});
  }finally{Object.assign(globalThis,saved)}
}
test('recognized photo does not change the estimate until confirmed',()=>fixture({category:'detached',suggested_home_type:2,message:'Review'},async({container,confirmations,uploads,latest})=>{
  assert.equal(uploads,1);assert.ok(latest.src);assert.deepEqual(confirmations,[]);
  await container.querySelector('.photo-suggestion').children[0].click();assert.deepEqual(confirmations,[2]);
  assert.equal(container.querySelector('.photo-suggestion').hidden,true);
}));
test('apartment photo asks the user to choose the building unit band',()=>fixture({category:'apartment',suggested_home_type:null,message:'Confirm count'},async({container,confirmations})=>{
  const choices=container.querySelector('.photo-suggestion').children;
  assert.equal(choices.length,2);assert.match(choices[0].textContent,/2–4/);assert.match(choices[1].textContent,/5\+/);
  assert.deepEqual(confirmations,[]);await choices[1].click();assert.deepEqual(confirmations,[5]);
}));
test('unknown photo keeps manual choice; removal clears photo and suggestion',()=>fixture({category:'unknown',suggested_home_type:null,message:'Choose manually'},async({container,mounted,confirmations})=>{
  assert.deepEqual(confirmations,[]);assert.equal(container.querySelector('.photo-suggestion').hidden,true);
  await container.querySelector('.photo-remove').click();assert.equal(mounted.get(),null);
  assert.equal(container.querySelector('.photo-preview').hidden,true);
}));
