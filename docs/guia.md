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

### Sin cable USB de datos

La cámara también se puede cargar desde los pines serie de la Raspberry, con 5 cables DuPont hembra-hembra.

1. Habilita el puerto serie y apaga: `ssh -t medidores 'sudo raspi-config nonint do_serial_hw 0 && sudo raspi-config nonint do_serial_cons 1 && sudo poweroff'`
2. Desenchufa la Raspberry, saca la microSD de la cámara y conecta los cables. Los pines en blanco, incluido VCC, quedan vacíos.

   ![Conexiones entre la Raspberry y la ESP32-CAM](conexiones.png)

3. Enchufa la Raspberry. El puente entre IO0 y GND deja la cámara en modo de carga.
4. Instala `esptool`, compila y copia el programa:

   ```bash
   ssh medidores 'mkdir -p carga-esp32/bin && python3 -m venv carga-esp32/venv && carga-esp32/venv/bin/pip install esptool==4.8.1'
   .venv/bin/pio run -d firmware
   scp firmware/.pio/build/esp32cam/{bootloader,partitions,firmware}.bin ~/.platformio/packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin medidores:carga-esp32/bin/
   ```

5. Carga el programa y borra la copia, que lleva la clave del Wi-Fi:

   ```bash
   ssh medidores 'cd carga-esp32 && venv/bin/esptool.py --chip esp32 --port /dev/serial0 --baud 460800 --before no_reset --after no_reset write_flash --flash_mode dio --flash_freq 40m --flash_size 4MB 0x1000 bin/bootloader.bin 0x8000 bin/partitions.bin 0xe000 bin/boot_app0.bin 0x10000 bin/firmware.bin && rm -r bin'
   ```

6. Apaga, desenchufa, quita el puente y vuelve a enchufar. Mira la dirección: `ssh -t medidores carga-esp32/venv/bin/python -m serial.tools.miniterm /dev/serial0 115200` (se sale con `Ctrl+]`).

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
