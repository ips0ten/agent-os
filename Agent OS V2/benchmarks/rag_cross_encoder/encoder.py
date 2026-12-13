"""واجهة ONNX محلية خاصة بالتجربة؛ لا تحمل كوداً أو ملفات من الشبكة."""
from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

MODEL_DIR = Path('/tmp/agent-os-cross-encoder-JM0eo7cp')
MODEL_ID = 'cross-encoder/mmarco-mMiniLMv2-L12-H384-v1'
REVISION = '1427fd652930e4ba29e8149678df786c240d8825'
ASSETS = {
    'model.onnx': '6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b',
    'tokenizer.json': '62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626',
}
PAIR_TOKENS = 256
QUESTION_TOKENS = 128
TEXT_CHARS = 4096
MAX_BATCH = 6
INTRA_THREADS = 4


def digest(path):
    with path.open('rb') as file:
        return file_digest(file, 'sha256').hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    require(isinstance(value, str) and len(value) <= TEXT_CHARS and bool(value.strip()),
            'النص يجب أن يكون غير فارغ وفي حدود 4096 محرفاً')
    return value.strip()


@dataclass(frozen=True)
class Scores:
    logits: tuple[float, ...]
    tokens: tuple[int, ...]
    truncated: tuple[bool, ...]
    padded_width: int
    tokenize_ms: float
    infer_ms: float


class CrossEncoder:
    def __init__(self):
        for filename, expected in ASSETS.items():
            path = MODEL_DIR / filename
            require(path.resolve() == path and digest(path) == expected, f'أثر غير مطابق: {filename}')
        ort.disable_telemetry_events()
        self.plain = Tokenizer.from_file(str(MODEL_DIR / 'tokenizer.json'))
        self.plain.no_truncation()
        self.plain.no_padding()
        self.pairs = Tokenizer.from_str(self.plain.to_str())
        pad_id = self.pairs.token_to_id('<pad>')
        require(pad_id is not None, 'لا توجد علامة حشو في القاموس')
        self.pairs.enable_truncation(max_length=PAIR_TOKENS, strategy='only_second', direction='right')
        self.pairs.enable_padding(direction='right', pad_id=pad_id, pad_token='<pad>')
        options = ort.SessionOptions()
        options.intra_op_num_threads = INTRA_THREADS
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(MODEL_DIR / 'model.onnx'), options,
                                           providers=['CPUExecutionProvider'])
        self.inputs = self.session.get_inputs()
        names = {item.name for item in self.inputs}
        require({'input_ids', 'attention_mask'} <= names <= {'input_ids', 'attention_mask', 'token_type_ids'}
                and all(item.type == 'tensor(int64)' and len(item.shape) == 2 for item in self.inputs),
                'مدخلات نموذج ONNX مختلفة عن العقد')
        self.outputs = self.session.get_outputs()
        require(len(self.outputs) == 1 and self.outputs[0].name == 'logits'
                and self.outputs[0].type == 'tensor(float)' and len(self.outputs[0].shape) == 2
                and self.outputs[0].shape[1] == 1, 'مخرج نموذج ONNX مختلف عن العقد')
        require(self.session.get_providers() == ['CPUExecutionProvider'], 'جلسة ONNX ليست على CPU وحده')

    def interface(self):
        return {
            'providers': self.session.get_providers(),
            'inputs': [{'name': i.name, 'shape': i.shape, 'type': i.type} for i in self.inputs],
            'outputs': [{'name': o.name, 'shape': o.shape, 'type': o.type} for o in self.outputs],
        }

    def score(self, question: str, passages: list[str]) -> Scores:
        started = perf_counter_ns()
        require(isinstance(passages, (list, tuple)) and 1 <= len(passages) <= MAX_BATCH,
                'الدفعة يجب أن تضم بين زوج واحد وستة أزواج')
        question = text(question)
        passages = [text(passage) for passage in passages]
        question_ids = self.plain.encode(question, add_special_tokens=False).ids
        require(0 < len(question_ids) <= QUESTION_TOKENS, 'السؤال يجب أن يضم من 1 إلى 128 توكناً')
        encodings = self.pairs.encode_batch([(question, passage) for passage in passages])
        tokens = tuple(sum(pair.attention_mask) for pair in encodings)
        width = len(encodings[0].ids)
        require(max(tokens) == width <= PAIR_TOKENS and all(
            [token for token, segment in zip(pair.ids, pair.sequence_ids, strict=True) if segment == 0] == question_ids
            and any(segment == 1 for segment in pair.sequence_ids) for pair in encodings),
            'الترميز تجاوز الحد أو غيّر السؤال أو حذف الحزمة')
        columns = {'input_ids': 'ids', 'attention_mask': 'attention_mask', 'token_type_ids': 'type_ids'}
        feeds = {i.name: np.asarray([getattr(pair, columns[i.name]) for pair in encodings], dtype=np.int64)
                 for i in self.inputs}
        inference = perf_counter_ns()
        [logits] = self.session.run(['logits'], feeds)
        finished = perf_counter_ns()
        require(logits.shape == (len(passages), 1) and np.isfinite(logits).all(), 'درجات ONNX غير صالحة')
        return Scores(tuple(map(float, logits[:, 0])), tokens, tuple(bool(p.overflowing) for p in encodings),
                      width, (inference - started) / 1e6, (finished - inference) / 1e6)
