#!/bin/bash
# Configura el acceso remoto de la Raspberry con Tailscale (pide su contrasena).
set -euo pipefail
scp -q "$(dirname "$0")/pi-remoto.sh" medidores:pi-remoto.sh
ssh -t medidores 'bash pi-remoto.sh; rm -f pi-remoto.sh'
