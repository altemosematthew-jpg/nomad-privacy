#!/bin/bash
# Gets a fresh machine ready to make a reel. Takes a few minutes, and is safe to run again.   usage: bash studio/setup.sh
set -e; cd "$(dirname "$0")"; ROOT=$(pwd); mkdir -p models/split cache/raw work/audio work/takes work/out/parts; T0=$(date +%s); say(){ echo "[$(( $(date +%s)-T0 )) s] $*"; }
for t in ffmpeg gcc; do command -v $t >/dev/null || { say "installing $t"; (apt-get update -qq && apt-get install -y -qq $t) >/dev/null 2>&1 || { echo "CANNOT INSTALL $t"; exit 1; }; }; done
NEED=$(python3 - <<'P'
import importlib.util as u
M=dict(numpy="numpy",scipy="scipy",cv2="opencv-python-headless",soundfile="soundfile",soxr="soxr",cairocffi="cairocffi",uharfbuzz="uharfbuzz",fontTools="fonttools",shapely="shapely",onnx="onnx",onnxruntime="onnxruntime",sherpa_onnx="sherpa-onnx",parselmouth="praat-parselmouth",misaki="misaki",spacy="spacy",num2words="num2words",addict="addict",regex="regex")
print(" ".join(p for m,p in M.items() if u.find_spec(m) is None))
P
)
[ -z "$NEED" ] || { say "installing $NEED"; pip install -q --break-system-packages $NEED 2>&1 | grep -v -i "warning\|notice" || true; }
python3 -c "import cairocffi" 2>/dev/null || { say "installing cairo"; (apt-get update -qq && apt-get install -y -qq libcairo2) >/dev/null 2>&1; python3 -c "import cairocffi"; }
python3 -c "import en_core_web_sm" 2>/dev/null || pip install -q --break-system-packages https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl 2>&1 | grep -v -i "warning\|notice" || true
get(){ [ -s "$2" ] || { say "downloading $(basename "$2")"; curl -fsSL --retry 4 --retry-delay 3 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
GH=https://github.com
get $GH/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin models/voices-v1.0.bin &
get $GH/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx models/kokoro-v1.0.onnx &
get $GH/tarepan/SpeechMOS/releases/download/v1.0.0/utmos22_strong_step7459_v1.pt models/utmos.pt &
get $GH/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-small-en-2023-06-26.tar.bz2 models/ears.tar.bz2 &
[ -s models/pocket/lm_main.onnx ] || get $GH/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-pocket-tts-2026-01-26.tar.bz2 models/pocket.tar.bz2 &
[ -s cache/height.npy ] || ls cache/raw/*.whl >/dev/null 2>&1 || pip download -q --no-deps -d cache/raw basemap_data==2.0.0 2>&1 | grep -v -i "warning\|notice" &
wait
for f in models/voices-v1.0.bin models/kokoro-v1.0.onnx models/utmos.pt models/ears.tar.bz2; do [ -s $f ] || { echo "DOWNLOAD FAILED: $f"; exit 1; }; done
[ -s src/fly.so ] || gcc -O3 -march=native -ffast-math -shared -fPIC -o src/fly.so src/fly.c -lm
[ -s models/split/c.onnx ] || { say "preparing the voice"; python3 -I src/splitvoice.py; }
[ -s models/judge.onnx ] || { say "preparing the judge"; python3 -I src/judgeprep.py build assets/data/judge.skel.onnx models/utmos.pt models/judge.onnx; }
[ -s models/ears/tokens.txt ] || { say "preparing the listener"; mkdir -p models/ears; tar -xjf models/ears.tar.bz2 -C models/ears --strip-components=1; }
[ -s models/pocket/lm_main.onnx ] || { say "preparing the narrator"; rm -rf models/pocket.new; mkdir -p models/pocket.new; tar -xjf models/pocket.tar.bz2 -C models/pocket.new --strip-components=1 --exclude='*/test_wavs' && rm -rf models/pocket && mv models/pocket.new models/pocket && rm -f models/pocket.tar.bz2 || echo "NARRATOR NOT READY: the older voice will read. Run this again to retry"; }
[ -s cache/height.npy ] || { say "building the world map"; (cd cache/raw && unzip -qo *.whl 'mpl_toolkits/basemap_data/etopo1.jpg' 'mpl_toolkits/basemap_data/shadedrelief.jpg'); python3 -I src/terrain.py; }
say "checking"; python3 -I src/make.py draft stories/example-plate.json && python3 -I src/make.py look stories/example-plate.json >/dev/null && say "READY"
