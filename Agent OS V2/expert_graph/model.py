"""Local multilingual E5 ONNX inference, with no downloads at runtime."""

import argparse
from hashlib import file_digest
import os
import json
from pathlib import Path

MODEL_ID = "Xenova/multilingual-e5-small"
REVISION = "761b726dd34fb83930e26aab4e9ac3899aa1fa78"
FILES = ["tokenizer.json", "onnx/model_quantized.onnx"]
TOKENIZER_SHA256 = "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"
WEIGHT_SHA256 = "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193"
MODEL_VERSION = f"{MODEL_ID}@{REVISION}:{WEIGHT_SHA256}:{TOKENIZER_SHA256}"


def check_weights(root):
    for path, expected in zip(FILES, (TOKENIZER_SHA256, WEIGHT_SHA256), strict=True):
        with (root / path).open("rb") as asset:
            if file_digest(asset, "sha256").hexdigest() != expected:
                raise ValueError("بصمة ملف multilingual-e5-small مختلفة عن الإصدار المعتمد")


class Encoder:
    def __init__(self, model_dir=None):
        import onnxruntime as ort
        ort.disable_telemetry_events()
        from tokenizers import Tokenizer

        if model_dir is None:
            model_dir = os.environ.get("EXPERT_GRAPH_MODEL_DIR")
        if not model_dir:
            raise ValueError("حدد مسار أوزان multilingual-e5-small عبر --model-dir")
        root = Path(model_dir)
        check_weights(root)
        self.tokenizer = Tokenizer.from_file(str(root / FILES[0]))
        budget_config = json.loads(self.tokenizer.to_str())
        budget_config["truncation"] = budget_config["padding"] = None
        self.budget_tokenizer = Tokenizer.from_str(json.dumps(budget_config))
        self.tokenizer.enable_truncation(max_length=512)
        self.tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(root / FILES[1]), options,
                                            providers=["CPUExecutionProvider"])
        self.input_names = {i.name for i in self.session.get_inputs()}

    def _encode(self, texts):
        import numpy as np

        encoded = self.tokenizer.encode_batch(texts)
        feeds = {
            "input_ids": np.asarray([x.ids for x in encoded], dtype=np.int64),
            "attention_mask": np.asarray([x.attention_mask for x in encoded], dtype=np.int64),
            "token_type_ids": np.asarray([x.type_ids for x in encoded], dtype=np.int64),
        }
        [hidden, *_] = self.session.run(None, {k: v for k, v in feeds.items() if k in self.input_names})
        mask = feeds["attention_mask"][..., None]
        pooled = (hidden * mask).sum(axis=1) / mask.sum(axis=1)
        unit = pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)
        return [v.tobytes() for v in unit.astype("<f4")]

    def encode_passages(self, passages):
        return self._encode(["passage: " + passage for passage in passages])

    def encode_query(self, query):
        return self._encode(["query: " + query])[0]

    def token_count(self, text):
        return len(self.budget_tokenizer.encode(text, add_special_tokens=False).ids)


def main():
    parser = argparse.ArgumentParser(description="تنزيل الأوزان المحلية المثبتة من المصدر الرسمي")
    parser.add_argument("--download-to", required=True, type=Path)
    args = parser.parse_args()
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL_ID, revision=REVISION, allow_patterns=FILES, local_dir=args.download_to)
    check_weights(args.download_to)


if __name__ == "__main__":
    main()
