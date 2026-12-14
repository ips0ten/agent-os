"""mMARCO MiniLMv2 متعدد اللغات؛ ملفات محلية ثابتة دون كود أو إعدادات من الناشر."""
from pathlib import Path
import hashlib
import tempfile
import urllib.request

MODEL = 'cross-encoder/mmarco-mMiniLMv2-L12-H384-v1'
REVISION = '1427fd652930e4ba29e8149678df786c240d8825'
DIRECTORY = Path(__file__).resolve().parents[1]/'.expert-graph/reranker'
FILES = {
    'model.onnx': ('onnx/model_quint8_avx2.onnx',118620016,'6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b'),
    'tokenizer.json': ('tokenizer.json',17082660,'62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626'),
}


def verify(path, size, expected):
    if path.resolve() != path or path.stat().st_size != size:
        raise ValueError('مسار أو حجم غير مطابق: '+path.name)
    with path.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest() != expected:
            raise ValueError('بصمة غير مطابقة: '+path.name)


def provision():
    DIRECTORY.mkdir(exist_ok=True,parents=True)
    if DIRECTORY.resolve() != DIRECTORY:
        raise ValueError('مجلد غير مباشر')
    for name,(remote,size,digest) in FILES.items():
        target = DIRECTORY/name
        if target.exists():
            verify(target,size,digest)
            continue
        url = f'https://huggingface.co/{MODEL}/resolve/{REVISION}/{remote}'
        with tempfile.TemporaryDirectory(dir=DIRECTORY) as tmp:
            part = Path(tmp)/name
            with urllib.request.urlopen(url,timeout=90) as src, part.open('xb') as out:
                if not src.url.startswith('https://'):
                    raise ValueError('تحويل غير آمن')
                while block := src.read(min(1024*1024,size+1-out.tell())):
                    out.write(block)
            verify(part,size,digest)
            target.hardlink_to(part)


class Reranker:
    def __init__(self):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        for name,(_,size,digest) in FILES.items():
            verify(DIRECTORY/name,size,digest)
        ort.disable_telemetry_events()
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=4
        opts.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(DIRECTORY/'model.onnx'),opts,providers=['CPUExecutionProvider'])
        self.encoder=Tokenizer.from_file(str(DIRECTORY/'tokenizer.json'))
        self.encoder.enable_padding(pad_id=self.encoder.token_to_id('<pad>'),pad_token='<pad>')
        self.encoder.enable_truncation(max_length=384,strategy='only_second')

    def score(self,query,passages):
        import numpy as np
        if len(self.encoder.encode(query,add_special_tokens=False).ids)>320:
            raise ValueError('الطلب أطول من ميزانية المصنف')
        columns={'input_ids':'ids','attention_mask':'attention_mask','token_type_ids':'type_ids'}
        scores=[]
        for start in range(0,len(passages),6):
            pairs=self.encoder.encode_batch([(query,p) for p in passages[start:start+6]])
            inputs={c.name:np.asarray([getattr(p,columns[c.name]) for p in pairs],dtype=np.int64)
                    for c in self.session.get_inputs()}
            logits,=self.session.run(['logits'],inputs)
            if logits.shape!=(len(pairs),1) or not np.isfinite(logits).all():
                raise ValueError('درجات ONNX غير صالحة')
            scores.extend(map(float,logits[:,0]))
        return scores


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download',action='store_true',required=True)
    parser.parse_args()
    provision()
    print('SHA256 OK',MODEL,REVISION)
