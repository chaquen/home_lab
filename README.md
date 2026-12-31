# home_lab: monitoreo de medidores

Una ESP32-CAM fotografía un medidor de luz y una Raspberry Pi guarda una foto por minuto. Todo queda en la red de la casa.

*An ESP32-CAM photographs an electricity meter and a Raspberry Pi stores one picture per minute, locally.*

![Diagrama de componentes](docs/arquitectura.svg)

> **Estado: prueba de concepto.** El programa de captura está probado con una cámara simulada y el firmware compila. Falta la prueba de 24 horas con el medidor real. Todavía no lee los números ni cuenta pulsos.

## Qué necesitas

- ESP32-CAM (AI-Thinker, OV2640 u OV3660) con base USB.
- Raspberry Pi con Raspberry Pi OS de 64 bits, o cualquier Linux con Python 3.
- Wi-Fi de 2.4 GHz para la cámara.

## Empezar

**1. Cámara**

```bash
python3 -m venv .venv && .venv/bin/pip install platformio
cp firmware/include/secrets.example.h firmware/include/secrets.h   # pon aquí tu Wi-Fi
.venv/bin/pio run -d firmware -t upload
.venv/bin/pio device monitor -d firmware   # muestra la dirección de la cámara
```

Abre `http://DIRECCION/` para encuadrar y enfocar.

**2. Captura**

```bash
python3 captura/capturar.py DIRECCION --horas 24 --flash
```

Cada sesión crea una carpeta en `captura/datos/` con las fotos y un `registro.csv`. Un fallo se anota y la captura sigue.

Los pasos completos están en la [guía de instalación](docs/guia.md).

## Contenido

| Carpeta | Qué hay |
|---|---|
| `firmware/` | Programa de la ESP32-CAM (PlatformIO) |
| `captura/` | Programa que pide y guarda las fotos, sin dependencias |
| `scripts/` | Acceso, Wi-Fi y conexión remota de la Raspberry |
| `docs/` | [Arquitectura](docs/arquitectura.md) y guía |
| `tests/` | Pruebas con una cámara simulada |

## Pruebas

```bash
python3 -m unittest discover tests
```

## Seguridad

- **La cámara no tiene contraseña ni cifrado.** Cualquiera en el mismo Wi-Fi puede ver la imagen. No abras su puerto en el router; para entrar desde afuera usa una VPN, como Tailscale.
- La clave del Wi-Fi va en `firmware/include/secrets.h`, que Git ignora. También queda dentro de la placa y del archivo compilado: no compartas `.pio/`.
- Una foto del medidor puede mostrar su número de serie y tu consumo.
- Todo se monta por fuera. No abras el medidor ni rompas sus sellos.

Si vas a contribuir, activa el bloqueo de secretos:

```bash
git config core.hooksPath .githooks
```

## Licencia

[MIT](LICENSE)
