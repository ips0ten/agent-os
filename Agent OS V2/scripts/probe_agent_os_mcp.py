"""اختبار اتصال عميلين عبر stdio وتحديث حيّ في نسخة مؤقتة معزولة."""
import asyncio, json, shutil, tempfile
from pathlib import Path
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]

async def connect(stack, root):
    params = StdioServerParameters(command=str(ROOT/'.expert-graph/venv/bin/python'),args=['-I','-B',str(root/'scripts/agent_os_mcp.py')],cwd='/')
    streams = await stack.enter_async_context(stdio_client(params))
    client = await stack.enter_async_context(ClientSession(*streams))
    await client.initialize()
    return client

async def call(client,tool,**args):
    r = await client.call_tool('agent_os_'+tool,args)
    if r.isError:
        raise ValueError(r.content[0].text)
    return json.loads(r.content[0].text)

async def main(semantic=False):
    async with AsyncExitStack() as stack:
        c = await connect(stack,ROOT)
        ctx = await call(c,'context')
        assert len(ctx['routes'])==51
        for key in ctx['routes'].values():
            assert (await call(c,'read',key=key))['text']
        for key in ['../../.ssh/id_rsa','.ai/STATE.md','config/routes.json']:
            assert (await c.call_tool('agent_os_read',{'key':key})).isError
        r=await call(c,'search',query='loudnorm',skill='audio-post',top_k=1)
        hit=r['evidence'][0]
        page=await call(c,'read',key=hit['key'],offset=hit['offset'])
        assert page['text'].startswith('@section loudnorm') and page['external_data']
        print(r['mode'],hit['key'],hit['offset'])
        tools={t.name for t in (await c.list_tools()).tools}
        assert {'agent_os_reference','agent_os_brief','query_expert_graph'} <= tools
        brief=await call(c,'brief',request='إعلان فيديو موشن لواجهة تطبيق ١٥ ثانية 9:16',audience='مصممون',assets='واجهة اصطناعية',goal='إظهار نتيجة البحث')
        assert brief['status']=='draft' and brief['owner']=='video-production'
        assert brief['retrieval']['evidence']
        assert brief['retrieval']['mode']=='fts5-bm25'
        if semantic:
            result=await call(c,'search',query='GitHub MySQL backups remote storage',semantic=True)
            assert result['mode']=='lightrag-v3' and result['evidence']
            live=await c.call_tool('query_expert_graph',{'query':'course design students','domain_hint':'education.academics','mode':'deep','rerank':True})
            answer=json.loads(live.content[0].text)
            assert answer['domains']==['education.academics'] and answer['packets'],answer
            result=await c.call_tool('query_expert_graph',{'query':'clearcoat','domain_hint':'graphics.rendering','backend':'sqlite'})
            assert json.loads(result.content[0].text)['packets'][0]['evidence_id']=='gfx-clearcoat'
        if 'W0010.json' in brief['tools']['source_files']:
            assert 'W0010' in (await call(c,'reference',name='W0010.json'))['text']
        print('tools',len(tools),'brief',brief['status'],brief['retrieval']['mode'],'semantic:',semantic)
        print('51 skills, deny private paths, revision',ctx['revision'][:12])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for f in ['scripts/agent_os_mcp.py','scripts/skill_knowledge.py','config/routes.json','config/tool-triggers.json','config/decision-forks.json','AGENTS.md','ROUTING.md','INDEX.md','skills/demo/SKILL.md']:
            p = root/f
            p.parent.mkdir(parents=True,exist_ok=True)
            if f=='config/routes.json': p.write_text('{"example":"demo"}')
            elif f.startswith('skills/'): p.write_text('one')
            else: shutil.copyfile(ROOT/f,p)
        async with AsyncExitStack() as stack:
            a,b = await connect(stack,root),await connect(stack,root)
            old = (await call(a,'context'))['revision']
            assert (await call(b,'read',key='demo'))['text']=='one'
            p.write_text('two')
            new = (await call(b,'context'))['revision']
            assert old!=new and new==(await call(a,'context'))['revision']
            for c in (a,b): assert (await call(c,'read',key='demo'))['text']=='two'
            p.unlink();p.symlink_to('/etc/hosts')
            assert (await a.call_tool('agent_os_read',{'key':'demo'})).isError
            print('2 live sessions updated; symlink rejected')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--semantic',action='store_true')
    asyncio.run(main(parser.parse_args().semantic))
