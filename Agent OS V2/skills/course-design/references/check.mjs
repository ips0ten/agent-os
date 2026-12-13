// اختبار ملف الدرس أوفلاين بمدخلات Chromium الفعلية عبر أنبوب محلي.
import {spawn} from 'node:child_process';
import {mkdtemp, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const profile=await mkdtemp(join(tmpdir(),'lesson-'));
const chrome=spawn(process.env.CHROME || 'google-chrome',['--headless','--remote-debugging-pipe','--disable-background-networking','--disable-sync','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND',`--user-data-dir=${profile}`,'about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe']});
const pending=new Map(); let serial=0, buffer='', sessionId;
chrome.stdio[4].setEncoding('utf8').on('data',data=>{buffer+=data;let i;while((i=buffer.indexOf('\0'))>=0){const msg=JSON.parse(buffer.slice(0,i));buffer=buffer.slice(i+1);if(pending.has(msg.id)){pending.get(msg.id)(msg);pending.delete(msg.id);}}});
async function call(method,params={}){const id=++serial;const wait=new Promise(r=>pending.set(id,r));chrome.stdio[3].write(JSON.stringify({id,sessionId,method,params})+'\0');const msg=await wait;if(msg.error)throw Error(msg.error.message);return msg.result;}
const value=async expression=>(await call('Runtime.evaluate',{expression,returnByValue:true})).result.value;
const closed=new Promise(r=>chrome.once('exit',r));const timer=setTimeout(()=>chrome.kill(),15000);
try{
const {targetId}=await call('Target.createTarget',{url:'about:blank'});({sessionId}=await call('Target.attachToTarget',{targetId,flatten:true}));
await call('Emulation.setDeviceMetricsOverride',{width:390,height:800,deviceScaleFactor:1,mobile:true});await call('Emulation.setTouchEmulationEnabled',{enabled:true});
await call('Page.navigate',{url:new URL('./unit.html',import.meta.url).href});
while(!await value("document.querySelectorAll('summary').length===2")) await new Promise(r=>setTimeout(r,30));
await call('Page.bringToFront');
await call('Emulation.setFocusEmulationEnabled',{enabled:true});
await call('Input.dispatchKeyEvent',{type:'rawKeyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
assert.equal(await value('document.activeElement.tagName'),'SUMMARY');
await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13,text:'\r',unmodifiedText:'\r'});
await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
assert.ok(await value("document.querySelector('details').open && document.activeElement===document.querySelector('summary')"));
const box=await value("(()=>{let s=document.querySelectorAll('summary')[1];s.scrollIntoView({block:'center'});let b=s.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2,b.width,b.height]})()");assert.ok(box[2]>=24&&box[3]>=24);
await call('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:box[0],y:box[1]}]});await call('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});assert.ok(await value("document.querySelectorAll('details')[1].open && document.documentElement.dir==='rtl'"));
console.log('PASS: RTL offline, 390×800, Tab/Enter, touch → rubric');
} finally {clearTimeout(timer);chrome.kill();await closed;await rm(profile,{recursive:true,force:true});}
