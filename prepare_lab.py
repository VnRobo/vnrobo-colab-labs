"""Copy only the four Control Lab inputs from your own Colab evidence ZIP."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path
import tempfile
import zipfile
import zlib

LIMITS = {
    "actor.onnx": 8 * 1024 * 1024,
    "manifest.json": 64 * 1024,
    "control-contract.json": 128 * 1024,
    "parity-vectors.json": 1024 * 1024,
}


# Same pinned Playground export as Control Lab's playgroundImportVerifier.ts.
REVISION = "4057c147714b6ac09b395377f1a1724bbeacc4d3"
SCENE_SHA = "a05233736c914984859fc0c94161036363a8972760699a59471fdd2aecb0bf2e"
CONTRACT_SHA = "78eaa81e269bb7fef9c521d503e34f02300980901ddf2f95a4a701165fc98852"


def check_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("Expected a G1 export manifest.")
    expected = {
        "format": "vnrobo-playground-onnx-v1", "environment": "G1JoystickFlatTerrain",
        "controlContractFile": "control-contract.json", "controlContractSha256": CONTRACT_SHA,
        "playgroundRevision": REVISION, "sceneSha256": SCENE_SHA,
        "opset": 17, "irVersion": 9, "paritySamples": 98,
    }
    for field, value in expected.items():
        if manifest.get(field) != value:
            raise ValueError(f"Unsupported {field}. Use the current G1 notebook and export again.")
    for field, name, size in (("input", "obs", 103), ("output", "actions", 29)):
        tensor = manifest.get(field)
        if (not isinstance(tensor, dict) or tensor.get("name") != name
                or tensor.get("dtype") != "float32" or tensor.get("shape") != [1, size]
                or any(isinstance(n, bool) for n in tensor["shape"])):
            raise ValueError(f"Expected {field} {name} with float32 shape [1, {size}].")


def check_sample(row, index):
    for field, size in (("obs", 103), ("actions", 29)):
        data = row.get(field) if isinstance(row, dict) else None
        label = f"Sample {index}, {field}"
        if (not isinstance(data, list) or len(data) != 1
                or not isinstance(data[0], list) or len(data[0]) != size):
            raise ValueError(f"{label}: expected shape [1, {size}].")
        for column, value in enumerate(data[0], start=1):
            # Control Lab checks the values after conversion to Float32Array.
            try:
                if type(value) not in (int, float):
                    raise ValueError
                rounded = struct.unpack("<f", struct.pack("<f", float(value)))[0]
                if not math.isfinite(rounded):
                    raise ValueError
            except (ValueError, OverflowError, struct.error):
                raise ValueError(f"{label}, column {column}: expected a finite float32.") from None
            if field == "actions" and abs(rounded) > 1:
                raise ValueError(f"{label}, column {column}: outside [-1, 1].")


def read_export(archive):
    files = {}
    with zipfile.ZipFile(archive) as bundle:
        for name, limit in LIMITS.items():
            entries = [i for i in bundle.infolist() if i.filename == "onnx-export/" + name]
            if len(entries) != 1:
                raise ValueError(f"Expected one {name}. Run evaluation, export and download the ZIP again.")
            entry = entries[0]
            if entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError(f"Unexpected compression for {name}. Use the original notebook ZIP.")
            if not 0 < entry.file_size <= limit:
                raise ValueError(f"{name} is empty or larger than the Control Lab limit.")
            with bundle.open(entry) as stream:
                files[name] = stream.read(limit + 1)
            if len(files[name]) != entry.file_size:
                raise ValueError(f"Incomplete file: {name}")

    manifest = json.loads(files["manifest.json"].decode("utf-8"))
    check_manifest(manifest)
    for name, key in (("actor.onnx", "sha256"), ("control-contract.json", "controlContractSha256")):
        if hashlib.sha256(files[name]).hexdigest() != manifest.get(key):
            raise ValueError(f"{name} does not match the manifest. Export the files together again.")
    contract = json.loads(files["control-contract.json"].decode("utf-8"))
    if not isinstance(contract, dict) or manifest.get("actionJointsInOrder") != contract.get("jointOrder"):
        raise ValueError("The manifest and control contract disagree on joint order.")
    vectors = json.loads(files["parity-vectors.json"].decode("utf-8"))
    if not isinstance(vectors, list) or len(vectors) != 98:
        raise ValueError("Expected 98 parity samples. Check the notebook export.")
    for index, row in enumerate(vectors, start=1):
        check_sample(row, index)
    return files


def prepare(archive):
    files = read_export(archive)
    # Never extract archive paths or overwrite a previous run.
    output = Path(tempfile.mkdtemp(prefix="g1-lab-", dir=archive.parent))
    try:
        for name, data in files.items():
            with (output / name).open("xb") as stream:
                stream.write(data)
    except OSError:
        for name in files:
            (output / name).unlink(missing_ok=True)
        output.rmdir()
        raise
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--check-only", action="store_true", help="Validate without writing any files.")
    args = parser.parse_args()
    try:
        if args.check_only:
            read_export(args.archive)
            print("98 samples checked. No files written. Đã kiểm tra 98 mẫu, không ghi tệp.")
        else:
            directory = prepare(args.archive)
            print(f"Select the four files in {directory} together in Control Lab.")
            print("Chọn cùng lúc bốn tệp trong thư mục trên ở Control Lab.")
    except OSError as error:
        parser.exit(1, f"File error / Lỗi tệp: {error}\n")
    except (ValueError, RuntimeError, zipfile.BadZipFile, zlib.error, EOFError) as error:
        parser.exit(1, f"Could not prepare the export. {error}\n"
                       "Re-export from the notebook. Hãy xuất lại từ notebook.\n")
    print("The browser still needs to verify the actor. Trình duyệt sẽ kiểm tra mô hình.")


if __name__ == "__main__":
    main()
