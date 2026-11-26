# Ubuntu 24.04 y Android

1. Instala Docker Engine con el complemento Compose y clona el repositorio. Comprueba el puerto con `ss -ltn 'sport = :8000'`. Si está ocupado, elige otro y usa el mismo puerto en el túnel.
2. Copia `.env.example` a `.env`. Configura PUBLIC_URL con el origen HTTPS de tu dominio, sin /api/v2/. Ajusta PORT, CPUS y MEMORY. Ejecuta `docker compose up -d --build`, `docker compose ps` y `curl -f http://127.0.0.1:8000/health`.
3. Añade el dominio a Cloudflare y configura sus servidores DNS. Instala el paquete oficial cloudflared para Ubuntu desde su repositorio de paquetes. Ejecuta `cloudflared tunnel login`, `cloudflared tunnel create atlas` y `cloudflared tunnel route dns atlas api.tudominio.com`. Guarda el UUID y su archivo de credenciales fuera del repositorio.
4. Sustituye los valores de cloudflared.example.yml y ubica la configuración y las credenciales en un directorio legible solo por el usuario del servicio. Valida con `cloudflared tunnel --config /ruta/config.yml ingress validate`. Si ya existe un servicio de túnel, coordina la incorporación del hostname con su administrador. Para una instalación nueva ejecuta `sudo cloudflared --config /ruta/config.yml service install` y `sudo systemctl enable --now cloudflared`. Activa la redirección obligatoria a HTTPS en el borde. [Guía oficial](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/local-management/create-local-tunnel/)
5. Desde datos móviles abre /health, /version, /api/v2/creature/albebris/ y uno de los enlaces de audio. Verifica el certificado y que las URLs del JSON tengan el hostname público.
6. En el proyecto Android configura `API_BASE_URL=https://api.tudominio.com/api/v2/` en las propiedades de Gradle. Compila con `./gradlew :app:assembleDebug`. Prueba búsqueda, dos tipos, familia, audio, variante cromática, medallas y pérdida de conexión.

## Actualización y recuperación

SQLite y los medios forman parte de la imagen de solo lectura. Conserva una copia externa del repositorio, del archivo .env y de las credenciales del túnel con acceso restringido. Para respaldar cada noche el historial y sus archivos, programa `git -C /ruta/atlas bundle create /ruta/respaldos/atlas.bundle --all` con cron y copia el resultado a otro equipo. Para recuperar, clona el bundle, selecciona el commit probado, restaura la configuración del host y reconstruye con Compose. Ensaya la restauración y el reinicio completo antes de anunciar disponibilidad.

Los cortes eléctricos y de Internet interrumpen el servicio doméstico. Mide el ancho de banda ascendente y el consumo del túnel. Revisa las condiciones del plan de Cloudflare antes de distribuir multimedia a escala. El dominio configurable permite trasladar el origen a un VPS.

## Antes de Google Play

- Verificar en un dispositivo real la pantalla de créditos, los gráficos de la ficha, los nombres y los iconos. [Propiedad intelectual](https://support.google.com/googleplay/android-developer/answer/9888072)
- Revisar la identidad de la ficha y el editor. [Suplantación](https://support.google.com/googleplay/android-developer/answer/9888374)
- Documentar los datos tratados por el juego, el servidor, el túnel y los SDK. Completar la sección de seguridad de datos y la política de privacidad según el tratamiento real. [Políticas del programa](https://support.google.com/googleplay/android-developer/answer/18265346)
- Revisar derechos y posibles patentes en los mercados de distribución con asesoramiento especializado antes de monetizar.
