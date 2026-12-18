import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,readFile,rm,writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {segments} from './segments.mjs';

const production=fileURLToPath(new URL('.',import.meta.url));
test('الميزانية تطبّق على كل مقطع دون فجوة',()=>{
  assert.deepEqual(segments(1920,1080,900),[[0,723],[723,900]]);
  assert.throws(()=>segments(1920,1080,900,1.6e9));
  assert.throws(()=>segments(640,360,1801));
});

test('التحقق الحي من RTL والقص في ست حالات لكل صفحة',async t=>{
  const dir=await mkdtemp(join(tmpdir(),'wave-ui-'));
  t.after(()=>rm(dir,{recursive:true,force:true}));
  for(const broken of [false,true]){
    const html=join(dir,'review.html'),out=join(dir,String(broken));
    const style=broken?'width:50px;white-space:nowrap;overflow:hidden':'';
    await writeFile(html,'<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><main style="'+style+'">قهوة ندى من اختيارك</main></html>');
    const p=spawnSync(process.execPath,['review-ui.mjs',html,out],{cwd:production,timeout:60000,encoding:'utf8'});
    assert.equal(p.status,broken?1:0,p.stderr);
    const report=JSON.parse(await readFile(join(out,'ui.json'),'utf8'));
    assert.equal(report.results.length,6);
    for(const row of report.results){
      assert.equal(row.rtl,true);
      assert.equal(row.cssWidth*row.zoom,row.width);
      assert.equal(row.passed,!broken);
      assert.equal(row.clipped.includes('MAIN'),broken);
      const png=await readFile(join(out,row.screenshot));
      assert.equal(png.readUInt32BE(16),row.width);
    }
  }
});

test('فيديو مقسم بزمن عالمي واتصال المواضع بعد الدمج',async t=>{
  const dir=await mkdtemp(join(tmpdir(),'wave-render-'));
  t.after(()=>rm(dir,{recursive:true,force:true}));
  const scene=join(dir,'scene.html');
  await writeFile(scene,`<script>
    let next=0;
    window.drawFrame=(i, fps, count)=>{
      if(i!==next++||count!==8||fps!==30) throw Error('انقطاع الزمن');
      document.body.style.background='rgb('+i*20+',80,80)';
    };
  </script>`);
  const p=spawnSync(process.execPath,['render.mjs',scene,join(dir,'test.webm'),'320','180','30','8'],
    {cwd:production,timeout:60000,encoding:'utf8',env:{...process.env,AGENT_OS_PIXEL_LIMIT:'172800'}});
  assert.equal(p.status,0,p.stderr);
  assert.deepEqual(JSON.parse(p.stdout).parts,[[0,3],[3,6],[6,8]]);
});
