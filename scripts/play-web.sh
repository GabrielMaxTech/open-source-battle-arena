#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../web"
if ! command -v node >/dev/null || ! command -v npm >/dev/null; then
  echo 'Instale Node.js 22.12+ e npm para iniciar o frontend.' >&2
  exit 1
fi
if [[ ! -d node_modules/@angular/build ]]; then
  echo 'Instale primeiro as dependências: npm --prefix web ci (na raiz do repositório).' >&2
  exit 1
fi
exec npm start -- "$@"
