#!/usr/bin/env bash
# Docker 빌드 검증 스크립트 (환경에 docker가 있을 때)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v docker >/dev/null 2>&1; then
  echo "[VERIFY] docker 명령 없음 – 이 환경에서는 빌드 스킵"
  echo "[VERIFY] Dockerfile / docker-compose.yml 존재 여부만 확인"
  test -f Dockerfile && echo "  OK Dockerfile"
  test -f docker-compose.yml && echo "  OK docker-compose.yml"
  echo "[VERIFY] 로컬에서 실행: docker build -t aeroprep:v4 . && docker run -p 8501:8501 aeroprep:v4"
  exit 0
fi

echo "[VERIFY] docker build..."
docker build -t aeroprep:v4 .
echo "[VERIFY] build OK"
echo "Run: docker run --rm -p 8501:8501 aeroprep:v4"
