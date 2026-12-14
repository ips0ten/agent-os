"""مزامنة التوثيق وحزمة المتصفح من جذر المستودع."""
from pathlib import Path
import runpy
import sys

if __name__=='__main__':
    directory=Path(__file__).resolve().parents[1]/'Agent OS V2/scripts'
    sys.path.insert(0,str(directory))
    runpy.run_path(str(directory/'docs_sync.py'),run_name='__main__')
