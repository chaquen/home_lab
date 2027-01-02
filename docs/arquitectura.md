# Arquitectura: monitoreo de medidores

![Diagrama de componentes](arquitectura.svg)

El diagrama se genera con `python3 docs/diagrama.py docs/arquitectura.svg`.

Estado al 2 de enero de 2027.

| Componente | Qué hace | Estado |
|---|---|---|
| Medidor DDS5558 | Muestra el consumo acumulado en kWh. No se abre ni se modifica. | Existente |
| ESP32-CAM | Fotografía el medidor y entrega la foto por HTTP. Solo usa Wi-Fi de 2.4 GHz. | Entrega fotos por Wi-Fi; falta probarla frente al medidor |
| Programa de captura (`capturar.py`) | Desde la Raspberry pide una foto por minuto y anota también los fallos. | Probado con una cámara simulada |
| Almacenamiento | Guarda las fotos y `registro.csv` en la tarjeta de la Raspberry. | Probado con una cámara simulada |
| Router Wi-Fi | Une la cámara y la Raspberry, y da salida a internet. | Falta probarlo en el sitio |
| Acceso remoto | SSH por Tailscale desde el celular y el portátil. | Probado |
| Lector de números → SQLite | Convierte cada foto en una lectura en kWh. | Para después |
| Sensor LDR | Cuenta los pulsos del LED (3200 por kWh) por el GPIO13. | Para después, no comprado |

## Decisiones

- **La Raspberry pide las fotos; la cámara no las envía.** La cámara queda simple y los fallos se registran en un solo lugar.
- **Las fotos se guardan en la casa.** Tailscale solo da acceso remoto. Si se cae internet, la captura sigue mientras funcione el router.
- **El número del medidor es la referencia.** Las fotos servirán para comprobar el conteo de pulsos cuando haya sensor.

## Puntos débiles

- Si se va la luz, no hay fotos hasta que vuelva. La captura todavía no arranca sola después de un reinicio.
- Las fotos están en una sola tarjeta, sin copia de respaldo.
- Si el router falla, la Raspberry deja de recibir fotos.
