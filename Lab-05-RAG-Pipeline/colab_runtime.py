"""Prepare Python packages and Ollama inside a Google Colab runtime."""

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / ".runtime" / "colab"
PACKAGES = RUNTIME / "packages"
REQUIREMENTS = ROOT / "requirements-colab.txt"
OLLAMA_URL = "http://127.0.0.1:11434"
MODELS = ("llama3.2:3b", "qwen3-embedding:0.6b")
OLLAMA_RELEASE = "https://github.com/ollama/ollama/releases/download/v0.40.18/ollama-linux-amd64.tar.zst"
OLLAMA_SHA256 = "b82649006cb5b54ed1237fa2d1a26a7f939a4fd03150033759acbff7ff315adf"


def install_packages():
    fingerprint = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    marker = PACKAGES / ".requirements-sha256"
    if not marker.is_file() or marker.read_text().strip() != fingerprint:
        print("Installing the lab's Python packages in this runtime…", flush=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
                        "--upgrade", "--target", str(PACKAGES), "-r", str(REQUIREMENTS)], check=True)
        marker.write_text(fingerprint + "\n", encoding="utf-8")
    sys.path.insert(0, str(PACKAGES))


def install_ollama():
    install_dir = RUNTIME / "ollama-v0.40.18"
    binary = install_dir / "bin" / "ollama"
    if binary.is_file():
        return binary

    from zstandard import ZstdDecompressor

    print("Downloading Ollama for Linux from the official release (about 1.5 GB)…", flush=True)
    with TemporaryDirectory(dir=RUNTIME) as location:
        archive = Path(location) / "ollama.tar.zst"
        with urlopen(OLLAMA_RELEASE, timeout=90) as response, archive.open("wb") as output:
            shutil.copyfileobj(response, output, length=1024 * 1024)
        with archive.open("rb") as compressed:
            if hashlib.file_digest(compressed, "sha256").hexdigest() != OLLAMA_SHA256:
                raise ValueError("Ollama archive checksum failed. Rerun the setup cell to retry.")
        unpacked = Path(location) / "unpacked"
        unpacked.mkdir()
        with archive.open("rb") as compressed, ZstdDecompressor().stream_reader(compressed) as data:
            with tarfile.open(fileobj=data, mode="r|") as package:
                package.extractall(unpacked, filter="data")
        if not (unpacked / "bin" / "ollama").is_file():
            raise ValueError("The Ollama archive does not contain its expected executable.")
        unpacked.rename(install_dir)
    return binary


def available_models():
    try:
        with urlopen(f"{OLLAMA_URL}/api/tags", timeout=3) as response:
            return {entry["name"] for entry in json.load(response)["models"]}
    except (URLError, TimeoutError):
        return None


def start_ollama(binary, env):
    with (RUNTIME / "ollama.log").open("a", encoding="utf-8") as log:
        process = subprocess.Popen([str(binary), "serve"], env=env, stdout=log,
                                   stderr=subprocess.STDOUT, start_new_session=True)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        models = available_models()
        if models is not None:
            return models
        if process.poll() is not None:
            break
        time.sleep(1)
    raise RuntimeError(f"Ollama did not start. Open {RUNTIME / 'ollama.log'} for details.")


def prepare_ollama():
    models = available_models()
    if models is not None and set(MODELS) <= models:
        return

    binary = install_ollama()
    env = {**os.environ, "OLLAMA_HOST": OLLAMA_URL, "OLLAMA_NO_CLOUD": "1",
           "OLLAMA_MODELS": str(RUNTIME / "models"), "TERM": "dumb"}
    if models is None:
        models = start_ollama(binary, env)
    for model in MODELS:
        if model in models:
            continue
        print(f"Downloading {model} into this runtime…", flush=True)
        log_path = RUNTIME / "model-downloads.log"
        with log_path.open("ab") as log:
            result = subprocess.run([str(binary), "pull", model], env=env, stdout=log,
                                    stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f"Could not download {model}. Rerun the setup cell to resume. See {log_path}.")
    if not set(MODELS) <= (available_models() or set()):
        raise RuntimeError("The Ollama service is missing one of the lab models.")


def main():
    if sys.platform != "linux" or platform.machine() != "x86_64":
        raise SystemExit("Use this setup only on Colab's standard Linux x86-64 runtime.")
    RUNTIME.mkdir(parents=True, exist_ok=True)
    install_packages()
    prepare_ollama()
    print(f"Colab is ready with {MODELS[0]} and {MODELS[1]}.", flush=True)


if __name__ == "__main__":
    main()
