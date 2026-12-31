# home_lab: monitoreo de medidores

- Lee `docs/arquitectura.md` antes de proponer cambios.
- El repositorio es público: nada de claves, nombres de redes, direcciones, lecturas ni fotos de la casa. Lo personal va en `privado/` o `CLAUDE.local.md`, que Git ignora.
- Alcance actual: un solo medidor, fotos cada minuto durante 24 horas. No añadir agua, gas, Grafana ni interfaz web todavía.
- `captura/capturar.py` usa solo la biblioteca estándar, para correr en la Raspberry sin instalar nada.
- En la ESP32-CAM, GPIO27 lo usa la cámara. Para un sensor, GPIO13 sin microSD.
- Pruebas: `python3 -m unittest discover tests`. Firmware: `pio run -d firmware`.
- Documentación y mensajes en español.
