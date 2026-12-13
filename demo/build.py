"""Rebuild the CPU-only import fixture with onnx==1.19.1. No training or robot control."""
from hashlib import sha256
import json
import math
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import onnx
from onnx import TensorProto, helper

HERE = Path(__file__).resolve().parent


def make_actor():
    # A small, input-dependent test graph. It has no learned weights.
    graph = helper.make_graph(
        [
            helper.make_node("Gather", ["obs", "indices"], ["selected"], axis=1),
            helper.make_node("Mul", ["selected", "scale"], ["scaled"]),
            helper.make_node("Tanh", ["scaled"], ["actions"]),
        ],
        "G1_import_demo_untrained",
        [helper.make_tensor_value_info("obs", TensorProto.FLOAT, [1, 103])],
        [helper.make_tensor_value_info("actions", TensorProto.FLOAT, [1, 29])],
        initializer=[
            helper.make_tensor("indices", TensorProto.INT64, [29], list(range(12, 41))),
            helper.make_tensor("scale", TensorProto.FLOAT, [1], [-0.125]),
        ],
    )
    model = helper.make_model(graph, ir_version=9, opset_imports=[helper.make_opsetid("", 17)])
    onnx.checker.check_model(model, full_check=True)
    return model.SerializeToString()


def reference_samples():
    # Exact binary fractions keep the inputs stable across platforms.
    for i in range(98):
        obs = [0.0] * 103 if i == 0 else [((i * 13 + j * 7) % 127 - 63) / 64 for j in range(103)]
        yield {"obs": [obs], "actions": [[math.tanh(-x / 8) for x in obs[12:41]]]}


def build():
    contract_bytes = (HERE / "control-contract.json").read_bytes()
    contract = json.loads(contract_bytes)
    actor = make_actor()
    manifest = {
        "format": "vnrobo-playground-onnx-v1",
        "purpose": "Untrained import demo for simulation only",
        "environment": contract["environment"],
        "playgroundRevision": contract["playgroundRevision"],
        "sceneSha256": contract["sceneSha256"],
        "controlContractFile": "control-contract.json",
        "controlContractSha256": sha256(contract_bytes).hexdigest(),
        "actionJointsInOrder": contract["jointOrder"],
        "input": {"name": "obs", "shape": [1, 103], "dtype": "float32"},
        "output": {"name": "actions", "shape": [1, 29], "dtype": "float32"},
        "opset": 17, "irVersion": 9, "paritySamples": 98,
        "sha256": sha256(actor).hexdigest(),
    }
    files = {
        "actor.onnx": actor,
        "control-contract.json": contract_bytes,
        "manifest.json": json.dumps(manifest, indent=2).encode(),
        "parity-vectors.json": json.dumps(list(reference_samples()), allow_nan=False).encode(),
    }
    with ZipFile(HERE / "g1-import-demo.zip", "w") as bundle:
        for name, data in files.items():
            bundle.writestr(ZipInfo("onnx-export/" + name), data, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    build()
