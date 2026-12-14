import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import agent_os_mcp as mcp
import telemetry


class Inline(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,HOME=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(telemetry.close)
        self.db=Path(tmp.name)/'.local/share/agent-os/telemetry.db'

    def call(self,op,session='alpha',**args):
        r=mcp.dispatch('tools/call',dict(name='agent_os_'+op,arguments=dict(session=session,**args)))
        self.assertNotIn('isError',r)
        if op in ('context','read'):
            self.assertRegex(r['content'][0]['text'],r'^\[Agent OS \| skill: .+ \| file: .+ \| offset: \d+ \| latency: [0-9.]+ms\]$')
        return json.loads(r['content'][-1]['text'])

    def test_read_depth_scope_and_receipt(self):
        self.call('context',skill='audio-post',purpose='do-not-log-123')
        self.call('read',key='audio-post')
        hit=self.call('search',query='loudnorm',skill='audio-post')['evidence'][0]
        for i in range(3):
            result=self.call('read',key=hit['key'],offset=hit['offset'])
            self.assertEqual('alerts' in result,i==2)
        self.assertIn('out-of-scope',self.call('read',key='web-3d')['alerts'][0])
        receipt=self.call('telemetry',view='receipt')
        self.assertEqual(receipt['skills'],{'audio-post':'upstream','web-3d':'SKILL.md'})
        self.assertEqual((receipt['fts5'],receipt['references']),(1,3))
        self.assertEqual(receipt['verification'],'unobserved')
        self.assertEqual(len(self.call('telemetry',view='audit')['events']),2)
        self.assertFalse(self.call('telemetry',session='beta',view='receipt')['observed'])
        for v in telemetry.VIEWS:self.call('telemetry',view=v)
        self.assertEqual(telemetry.connect().execute('PRAGMA journal_mode').fetchone()[0],'wal')
        self.assertEqual(self.db.stat().st_mode & 0o777,0o600)
        for file in self.db.parent.glob('telemetry.db*'):
            for s in (b'do-not-log-123',b'alpha',b'loudnorm',b'EBU R128'):
                self.assertNotIn(s,file.read_bytes())

    def test_hook_and_cross_process(self):
        self.call('search',query='do-not-log-123')
        subprocess.run([sys.executable,'-IB',telemetry.__file__,'event','--session','alpha','--tool','pytest','--ms','12','--status','error'],check=True)
        result=self.call('telemetry',view='receipt')
        self.assertEqual(result['verification'],'error')
        self.assertEqual(result['tools'][0]['ms'],12)
        self.assertNotIn(b'do-not-log-123',self.db.read_bytes())

    def test_observation_failure_does_not_block(self):
        with patch.object(telemetry,'connect',side_effect=sqlite3.OperationalError('locked')):
            result=self.call('read',key='routing')
            self.assertTrue(result['text'])
            self.assertEqual(result['alerts'],['unobserved'])
            self.assertFalse(self.call('telemetry',view='receipt')['observed'])

    def test_retired_surface(self):
        names={t['name'] for t in mcp.dispatch('tools/list',{})['tools']}
        self.assertEqual(len(names),6)
        self.assertNotIn('query_expert_graph',names)
        with self.assertRaises(ValueError):self.call('search',query='test',semantic=True)
        with self.assertRaises(ValueError):telemetry.report('sql','alpha')

    def test_untrusted_link(self):
        self.db.parent.mkdir(parents=True,exist_ok=True)
        target=self.db.with_name('private')
        target.write_text('unchanged')
        self.db.symlink_to(target)
        self.assertEqual(self.call('read',key='index')['alerts'],['unobserved'])
        self.assertEqual(target.read_text(),'unchanged')
