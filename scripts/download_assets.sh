#!/usr/bin/env bash
# Fetch third-party weights and the CC0 synthetic portraits (about 150 MB), then check SHA-256 sums.
set -euo pipefail
cd "$(dirname "$0")/.."
R=https://raw.githubusercontent.com; M=https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models
mkdir -p weights datasets/portraits
for m in taesd taesdxl taesd3 taef1; do for p in encoder decoder; do curl -sfL -o weights/${m}_$p.pth $R/madebyollin/taesd/main/${m}_$p.pth; done; done
curl -sfL -o weights/face_paint_512_v2.pt $R/bryandlee/animegan2-pytorch/main/weights/face_paint_512_v2.pt
curl -sfL -o weights/face_recognition_sface_2021dec.onnx $M/face_recognition_sface/face_recognition_sface_2021dec.onnx
curl -sfL -o weights/face_detection_yunet_2023mar.onnx $M/face_detection_yunet/face_detection_yunet_2023mar.onnx
T=$(mktemp -d); pip download --no-deps --no-binary :all: -d "$T" lpips_jax==0.1.0 >/dev/null; tar xzf "$T"/lpips_jax-0.1.0.tar.gz -C "$T"
python scripts/convert_lpips_backbone.py "$T"/lpips_jax-0.1.0/lpips_jax/weights/alexnet.ckpt weights/lpips_alex_backbone.pt
D=faker-js/assets-person-portrait/main
for s in female male; do seq 0 99 | xargs -P 8 -I{} sh -c "curl -sfL -o datasets/portraits/${s}_{}.jpg $R/$D/$s/512/{}.jpg; curl -sfL -o datasets/portraits/${s}_{}.json $R/$D/$s/metadata/{}.json"; done
sha256sum -c scripts/assets.sha256
