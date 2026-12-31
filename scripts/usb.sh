#!/bin/bash
# Da permiso a tu usuario para usar el ESP32 por USB.
if sudo usermod -aG dialout "$(id -un)"; then
  echo "Listo. Ahora reinicia el portatil."
else
  echo "No se pudo dar el permiso."
  exit 1
fi
