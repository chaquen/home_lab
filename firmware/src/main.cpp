// ESP32-CAM: sirve fotos del medidor por HTTP.
//   /                 vista previa para encuadrar y enfocar
//   /foto.jpg         foto sin flash
//   /foto.jpg?flash=1 foto con el LED blanco
#include <Arduino.h>
#include <ESPmDNS.h>
#include <WebServer.h>
#include <WiFi.h>
#include "esp_camera.h"
#include "secrets.h"

constexpr int PIN_FLASH = 4;
WebServer server(80);

bool iniciarCamara() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0;
  c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = 5;
  c.pin_d1 = 18;
  c.pin_d2 = 19;
  c.pin_d3 = 21;
  c.pin_d4 = 36;
  c.pin_d5 = 39;
  c.pin_d6 = 34;
  c.pin_d7 = 35;
  c.pin_xclk = 0;
  c.pin_pclk = 22;
  c.pin_vsync = 25;
  c.pin_href = 23;
  c.pin_sccb_sda = 26;
  c.pin_sccb_scl = 27;
  c.pin_pwdn = 32;
  c.pin_reset = -1;
  c.xclk_freq_hz = 20000000;
  c.pixel_format = PIXFORMAT_JPEG;
  c.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  c.fb_count = 1;
  c.jpeg_quality = 10;
  if (psramFound()) {
    c.frame_size = FRAMESIZE_UXGA;  // 1600x1200
    c.fb_location = CAMERA_FB_IN_PSRAM;
  } else {
    c.frame_size = FRAMESIZE_SVGA;
    c.fb_location = CAMERA_FB_IN_DRAM;
  }
  esp_err_t err = esp_camera_init(&c);
  if (err != ESP_OK) {
    Serial.printf("ERROR de camara: 0x%x. Revisa el cable plano.\n", err);
    return false;
  }
  Serial.printf("Camara lista, sensor PID 0x%x\n", esp_camera_sensor_get()->id.PID);
  return true;
}

void enviarFoto() {
  bool flash = server.arg("flash") == "1";
  if (flash) digitalWrite(PIN_FLASH, HIGH);

  // Las primeras son viejas o tienen la exposicion sin ajustar.
  for (int i = 0; i < (flash ? 4 : 2); i++) {
    camera_fb_t *vieja = esp_camera_fb_get();
    if (vieja) esp_camera_fb_return(vieja);
  }
  camera_fb_t *foto = esp_camera_fb_get();
  digitalWrite(PIN_FLASH, LOW);

  if (!foto) {
    server.send(503, "text/plain", "La camara no entrego foto");
    return;
  }
  server.sendHeader("Cache-Control", "no-store");
  server.setContentLength(foto->len);
  server.send(200, "image/jpeg", "");
  server.client().write(foto->buf, foto->len);
  esp_camera_fb_return(foto);
}

const char PAGINA[] = R"(<!doctype html><meta charset=utf-8>
<meta name=viewport content="width=device-width"><title>Medidor</title>
<label><input type=checkbox id=f> Flash</label>
<p><img id=i style="max-width:100%"></p>
<script>
const i=document.getElementById('i'),f=document.getElementById('f');
const n=()=>i.src='/foto.jpg?flash='+(f.checked?1:0)+'&t='+Date.now();
i.onload=()=>setTimeout(n,300);i.onerror=()=>setTimeout(n,2000);n();
</script>)";

void setup() {
  Serial.begin(115200);
  pinMode(PIN_FLASH, OUTPUT);
  digitalWrite(PIN_FLASH, LOW);

  if (!iniciarCamara()) {
    delay(10000);
    ESP.restart();
  }

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Conectando al Wi-Fi");
  for (int i = 0; WiFi.status() != WL_CONNECTED; i++) {
    if (i == 60) {
      Serial.println("\nSin conexion: revisa nombre, clave y que sea 2.4 GHz.");
      delay(1000);
      ESP.restart();
    }
    delay(500);
    Serial.print(".");
  }

  MDNS.begin("medidor");
  server.on("/", [] { server.send(200, "text/html", PAGINA); });
  server.on("/foto.jpg", enviarFoto);
  server.begin();
}

void loop() {
  server.handleClient();
  // Se repite para verlo aunque el monitor se abra tarde.
  static uint32_t ultimo = 0;
  if (ultimo == 0 || millis() - ultimo > 10000) {
    ultimo = millis();
    Serial.printf("Abre http://%s/  (senal %d dBm)\n",
                  WiFi.localIP().toString().c_str(), WiFi.RSSI());
  }
  delay(2);
}
