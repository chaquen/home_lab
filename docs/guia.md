# Guía de instalación

Los comandos se ejecutan desde la carpeta del proyecto.

## 1. Preparar la Raspberry

1. Graba Raspberry Pi OS Lite de 64 bits con Raspberry Pi Imager. Ponle el nombre `medidores`, crea un usuario y activa SSH.
2. Autoriza tu computador y agrega un segundo Wi-Fi: `bash scripts/pi.sh`
3. Más redes: `bash scripts/wifi.sh`
4. Acceso remoto con Tailscale (opcional): `bash scripts/remoto.sh`
5. Copia el programa: `ssh medidores mkdir -p medidores && scp captura/capturar.py medidores:medidores/`

Si la Raspberry cambia de dirección en tu red: `bash scripts/buscar-pi.sh`

## 2. Preparar la cámara

1. En Linux, da permiso al puerto USB y reinicia: `bash scripts/usb.sh`
2. Completa `firmware/include/secrets.h` con una red de 2.4 GHz.
3. Conecta la placa y carga el programa: `.venv/bin/pio run -d firmware -t upload`
   Si no conecta: mantén IO0, pulsa y suelta RST, suelta IO0 y repite.
4. Mira la dirección: `.venv/bin/pio device monitor -d firmware`

## 3. Encuadrar

1. Abre `http://DIRECCION/` y pon la cámara de frente a los números, a unos 10-15 cm.
2. Si se ve borroso, gira el lente muy despacio. Puede traer un punto de pegamento.
3. Prueba con luz, a oscuras y con flash. Si refleja, muévela a un lado o tapa el flash con papel blanco.

## 4. Capturar

Prueba corta de 5 minutos:

```bash
ssh medidores python3 medidores/capturar.py DIRECCION --horas 0.084 --flash
```

Si los números se leen, anota la lectura inicial y deja las 24 horas:

```bash
ssh medidores 'nohup python3 medidores/capturar.py DIRECCION --horas 24 --flash > captura.log 2>&1 < /dev/null &'
ssh medidores tail -3 captura.log
```

Las fotos quedan en `~/medidores/datos/`, en la Raspberry.

## 5. Se aprueba si

- Hay al menos el 95 % de las fotos (1368 de 1440).
- Los números se leen de día y de noche.
- La primera y la última foto coinciden con las lecturas anotadas a mano.
