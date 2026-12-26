#!/usr/bin/env bash
set -euo pipefail

# Instala y verifica las 4 herramientas gratuitas en la Mini PC (yzai-local)
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "==> Creando carpetas videos/, referencias/, exportar/ ..."
mkdir -p videos referencias exportar

echo "==> Verificando herramientas del sistema..."
command -v ffmpeg >/dev/null && echo "OK ffmpeg: $(ffmpeg -version | head -n1)" || echo "FALTA ffmpeg (sudo apt install -y ffmpeg)"
command -v node >/dev/null && echo "OK node: $(node -v)" || echo "FALTA node"
command -v python3 >/dev/null && echo "OK python3: $(python3 --version)" || echo "FALTA python3"

echo "==> Creando/actualizando entorno virtual .venv ..."
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
# PyTorch CPU-only (evita descargar >3GB de CUDA innecesario en Mini PC)
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install edge-tts openai-whisper requests --no-build-isolation || pip install edge-tts openai-whisper requests

echo "==> Verificando CLI de HyperFrames..."
npx --yes hyperframes --version || echo "Nota: verifica acceso a npm para npx hyperframes"

echo ""
echo "Listo. Activa el entorno con: source $ROOT_DIR/.venv/bin/activate"
