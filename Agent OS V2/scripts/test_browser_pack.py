import hashlib
import json
import re
import unittest
import zipfile
from browser_pack import ROOT,build


class BrowserPack(unittest.TestCase):
    def test_export_and_provenance(self):
        out=ROOT/'browser-pack'
        files=build()
        with zipfile.ZipFile(out/'Agent-OS-V2-Browser.zip') as archive:
            self.assertCountEqual(archive.namelist(),files)
            for name,data in files.items():
                self.assertEqual(archive.read(name),data)
                self.assertEqual((out/name).read_bytes(),data)
        manifest=json.loads(files['manifest.json'])
        for name,entry in manifest['files'].items():
            self.assertEqual(hashlib.sha256(files[name]).hexdigest(),entry['sha256'])
        core=files['Agent-OS-V2.txt'].decode()
        for output,owner in json.loads((ROOT/'config/routes.json').read_text()).items():
            self.assertEqual(core.count(f'=== {owner} | {output} ==='),1)
        self.assertEqual(files['Playbooks.txt'].count(b'=== playbooks/'),13)
        knowledge='\n\n'.join(files[n].decode().strip() for n in files if n.startswith('Knowledge-'))
        quotes=[json.loads(line) for line in (ROOT/'rag/corpus/expert-v3.jsonl').read_text().splitlines()]
        count=0
        for row in quotes:
            included=f"{row['uri']} | {row['locator']} | {row['revision']}\n{row['quote']}" in knowledge
            if 'remotion-dev/' in row['uri']:self.assertFalse(included)
            count+=included
        self.assertEqual(count,manifest['passages'])
        self.assertEqual(count+manifest['omitted'],len(quotes))
        self.assertEqual(re.findall(r'^\[K(\d+)\]',knowledge,re.M),[f'{i:04}' for i in range(1,count+1)])
        self.assertIn('paragraph:62',knowledge)
        self.assertNotRegex(knowledge,r'(?i)RFC\s*9110|/home/|\.ai/|remotion-dev/skills|ho-\d{3}\b|system prompt')
