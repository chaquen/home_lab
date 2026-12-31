#!/bin/bash
# Agrega una red Wi-Fi a la Raspberry sin desconectarla de la actual.
ssh -t medidores '
  read -rp "Nombre exacto de la red: " S
  read -rsp "Clave de la red (no se ve): " P; echo
  sudo nmcli connection add type wifi con-name "$S" ssid "$S" \
    wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$P" connection.autoconnect yes \
    && echo "Red agregada."
'
