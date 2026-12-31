#!/bin/bash
# Autoriza a este portatil en la Raspberry y agrega un segundo Wi-Fi.
# Las claves se escriben aqui y no se guardan en este equipo.
set -euo pipefail
mkdir -p "$HOME/.ssh" && chmod 700 "$HOME/.ssh"
HOST=${1:-medidores.local}
LLAVE=$HOME/.ssh/medidores
[ -e "$LLAVE" ] || ssh-keygen -q -t ed25519 -N "" -C medidores -f "$LLAVE"
CONF=$HOME/.ssh/config

read -rp "Usuario de la Raspberry [$USER]: " U; U=${U:-$USER}
echo "== 1. Autorizar este portatil (contrasena de la Raspberry)"
ssh-copy-id -i "$LLAVE.pub" -o StrictHostKeyChecking=accept-new -o HostKeyAlias=medidores "$U@$HOST"

touch "$CONF"; chmod 600 "$CONF"
if ! grep -qx 'Host medidores' "$CONF"; then
  printf '\nHost medidores\n  HostName %s\n  HostKeyAlias medidores\n  User %s\n  IdentityFile %s\n  IdentitiesOnly yes\n' "$HOST" "$U" "$LLAVE" >> "$CONF"
fi
ssh -o BatchMode=yes medidores true && echo "Acceso listo."

echo "== 2. Segundo Wi-Fi"
ssh -t medidores '
  read -rp "Nombre exacto de la red: " S
  read -rsp "Clave de la red (no se ve): " P; echo
  sudo nmcli connection add type wifi con-name "$S" ssid "$S" \
    wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$P" connection.autoconnect yes
'
echo "Listo."
