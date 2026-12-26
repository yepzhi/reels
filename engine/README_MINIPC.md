# Pipeline en Mini PC (`yzai-local`)

Todo el procesamiento pesado (FFmpeg, Whisper, Edge TTS, HyperFrames) y la generación de guiones con **Qwen** corren exclusivamente en la Mini PC `yzai-local`.

## 1. Primera instalación en Mini PC

```bash
ssh yzai-local "git clone https://github.com/yepzhi/reels.git ~/reels || (cd ~/reels && git pull)"
ssh yzai-local "bash ~/reels/engine/setup_minipc.sh"
```

## 2. Estudiar referencias virales → `ESTILO.md`

Suelta 2 o 3 reels virales en `referencias/` y ejecuta:

```bash
scp referencias/*.mp4 yzai-local:~/reels/referencias/
ssh yzai-local "cd ~/reels && source .venv/bin/activate && python3 engine/analyze_reference.py"
```

## 3. Generar 2 reels de una lectura de JSweb con Qwen

```bash
ssh yzai-local "cd ~/reels && source .venv/bin/activate && python3 engine/generate_reel_script.py --module 0-1"
```

Esto crea `exportar/0-1_reel1.json` y `exportar/0-1_reel2.json`.

## 4. Renderizar voz (Edge TTS) + subtítulos (Whisper) + MP4 (FFmpeg)

```bash
ssh yzai-local "cd ~/reels && source .venv/bin/activate && python3 engine/render_reel.py --script exportar/0-1_reel1.json"
```

Variables opcionales para Qwen:
- `YZAI_BASE_URL` (default: `http://127.0.0.1:8080/v1`)
- `YZAI_MODEL` (default: `qwen3.6-35b-a3b`)
- `YZAI_API_KEY` (default: `local-yzai`)
