# Huawei OptiXstar ONT para Home Assistant

Este proyecto adapta [Telekom Huawei ONT](https://github.com/krcha/home-assistant-telekom-huawei-ont) para consultar la fibra desde tu red local. Conserva la licencia MIT y el dominio `huawei_ont`. Instala una sola versión a la vez.

## Compatibilidad

| Modelo | Funciones | Validación |
| --- | --- | --- |
| HG8145X6-12 de Telesur | Solo lectura | Formato óptico comprobado con V5R022C00S418. La autenticación y la identificación automática del equipo se probaron únicamente en un simulador. |
| HG8145X6-6Te de Telekom Srbija | Monitorización, controles Wi-Fi y reinicios | El proyecto original se probó con V5R022C10S650. Consulta la [guía en inglés](README.md). |

## Instalación de la rama de prueba

1. Descarga el código de esta rama. Si tienes otra versión, haz una copia de seguridad antes de sustituirla.
2. Copia la carpeta `custom_components/huawei_ont` a `config/custom_components/huawei_ont` y reinicia Home Assistant.
3. Ve a **Ajustes → Dispositivos y servicios → Añadir integración → Huawei OptiXstar ONT**.
4. Cierra otras sesiones del panel del Huawei. Introduce su dirección local y tus credenciales del panel. Comprueba que Home Assistant pueda llegar al equipo desde su red. Una IP sin protocolo usa HTTP sin cifrar. Utiliza HTTPS con certificado de confianza cuando esté disponible. Mantén el panel dentro de tu red local.

Si falla la autenticación, verifica el firmware y las credenciales antes de repetir el intento. Evita compartir contraseñas, cookies, tokens, números de serie o el HTML completo del equipo.

## Cómo verificar las lecturas del HG8145X6-12

Compara la potencia RX y TX (dBm), el voltaje (mV), la temperatura (°C) y la corriente del láser (mA) con **Optical Information**. El panel también puede indicar el estado del enlace, el registro GPON y el uso de CPU y memoria.

El intervalo inicial es de 15 minutos. En **Configurar** puedes seleccionar 5, 10, 15, 30 o 60 minutos. **Actualizar diagnósticos** solicita una lectura inmediata. Es posible que un corte breve ocurra entre dos consultas.

- **Pérdida de señal óptica** depende del indicador LOS del equipo. Un valor desconocido deja el sensor sin disponibilidad.
- Si la sesión está ocupada o falla una consulta, revisa la hora de la última lectura. La ausencia de RX por sí sola no activa la alarma.
- El porcentaje de paquetes perdidos corresponde al recorrido entre Home Assistant y el Huawei. Para investigar la salida a Internet, compáralo con mediciones externas tomadas a la misma hora.
