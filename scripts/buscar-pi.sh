#!/bin/bash
# Busca la Raspberry en la red actual (la reconoce por su llave) y actualiza el acceso "medidores".
CONF=$HOME/.ssh/config
RED=$(ip -4 route get 1.1.1.1 2>/dev/null | sed -n 's/.* src \([0-9.]*\)\.[0-9]* .*/\1/p')
[ -n "$RED" ] || { echo "El portatil no tiene red."; exit 1; }
echo "Buscando en $RED.x ..."
export RED
IPS=$(seq 1 254 | xargs -P 64 -I{} bash -c 'timeout 2 bash -c "</dev/tcp/$RED.{}/22" 2>/dev/null && echo $RED.{}')
for ip in $IPS; do
  if ssh -o BatchMode=yes -o ConnectTimeout=4 -o StrictHostKeyChecking=yes -o HostName="$ip" medidores true 2>/dev/null; then
    sed -i "/^Host medidores\$/,/^Host /s/^  HostName .*/  HostName $ip/" "$CONF"
    echo "Raspberry encontrada: $ip"; exit 0
  fi
done
echo "No aparece. Revisa que este encendida y en el mismo Wi-Fi que el portatil."; exit 1
