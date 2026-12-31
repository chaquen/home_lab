#!/bin/bash
# Se ejecuta en la Raspberry (lo copia remoto.sh). Instala Tailscale y agrega una red de respaldo.
set -euo pipefail
sudo -v
if ! command -v tailscale >/dev/null; then
  . /etc/os-release
  URL=https://pkgs.tailscale.com/stable/debian/$VERSION_CODENAME
  sudo curl -fsSL "$URL.noarmor.gpg" -o /usr/share/keyrings/tailscale-archive-keyring.gpg
  sudo curl -fsSL "$URL.tailscale-keyring.list" -o /etc/apt/sources.list.d/tailscale.list
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tailscale
fi
read -rp "Red del celular como respaldo (Enter para omitir): " S
if [ -n "$S" ]; then
  read -rsp "Clave (no se ve): " P; echo
  sudo nmcli connection delete celular >/dev/null 2>&1 || true
  sudo nmcli connection add type wifi con-name celular ssid "$S" wifi-sec.key-mgmt wpa-psk \
    wifi-sec.psk "$P" connection.autoconnect yes connection.autoconnect-priority -5
fi
echo "Abre el enlace que sale abajo y entra con tu cuenta:"
sudo tailscale up --hostname=medidores
echo "Direccion: $(tailscale ip -4)"
