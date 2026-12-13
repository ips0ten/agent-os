"""واجهة طرفية للموجز نفسه، دون اعتماد على اكتشاف المضيف لأدوات MCP."""
import argparse
import json
from agent_os_mcp import agent_os_brief

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request')
    for key in ['goal','audience','assets','format-hint','deliverable','constraints','acceptance']:
        parser.add_argument('--'+key,default='')
    print(json.dumps(agent_os_brief(**vars(parser.parse_args())),ensure_ascii=False,indent=2))
