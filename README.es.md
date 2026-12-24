<p align="center"><img src="banner.jpg" alt="DriftChat · ZealousP Labs" width="100%"></p>

<p align="center"><a href="README.md">English</a> &nbsp; · &nbsp; <a href="README.ar.md">العربية</a> &nbsp; · &nbsp; <strong>Español</strong> &nbsp; · &nbsp; <a href="README.fr.md">Français</a></p>

<h1 align="center">Sigue el chat de Discord mientras juegas o ves un vídeo.</h1>
<p align="center">Lee hasta cuatro canales en una ventana transparente. Los clics pasan directamente al juego o al vídeo.</p>

<p align="center">
  <a href="https://github.com/zealousplabs/DriftChat/releases/tag/v0.9.1"><strong>v0.9.1 · Beta</strong></a> &nbsp; · &nbsp;
  <a href="#demo">Demo</a> &nbsp; · &nbsp;
  <a href="#start">Primeros pasos</a> &nbsp; · &nbsp;
  <a href="#faq">Ayuda</a> &nbsp; · &nbsp;
  <a href="docs/USAGE.md">Guía de uso</a>
</p>

> [!IMPORTANT]
> **Acceso a la beta** — Cualquiera puede probar la demo sin conexión. Para ver mensajes en directo necesitas Discord de escritorio y haber aceptado una invitación de prueba. [Solicitar una invitación](mailto:zealousplabs@gmail.com?subject=DriftChat%20beta)

<p align="center">
  <a href="https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/DriftChat-0.9.1-Windows-x64-Setup.exe"><img src="docs/media/get-windows.svg" width="225" alt="Descargar · Windows x64 (.exe)"></a>
  &nbsp;
  <a href="https://github.com/zealousplabs/DriftChat/releases/download/v0.9.1/DriftChat-0.9.1-Linux-x64.AppImage"><img src="docs/media/get-linux.svg" width="225" alt="Descargar · Linux x64 (.AppImage)"></a>
</p>

<p align="center">Ambos archivos se distribuyen sin firma digital. <a href="docs/USAGE.md#installation-and-display-troubleshooting">Verificar la descarga</a> · <a href="CHANGELOG.md">Notas de la versión</a></p>

<a name="demo"></a>

## Demo

![Mensajes de ejemplo en Linux. Mira cómo llegan los mensajes, explora los ajustes y borra el chat.](docs/media/DriftChat-demo.gif)

Mensajes de ejemplo en Linux. Mira cómo llegan los mensajes, explora los ajustes y borra el chat. [Captura de pantalla](docs/media/overlay.jpg)

<a name="start"></a>

## Primeros pasos

1. En Windows, ejecuta el instalador. Necesitas WebView2. En Linux, guarda la AppImage en una carpeta permanente, permite su ejecución en Propiedades → Permisos y ábrela.
2. Selecciona **Probar demo** para ver el chat sin Discord. Para usarlo en directo, inicia sesión en Discord de escritorio con la cuenta invitada, pulsa **Conectar a Discord** y elige un servidor y un canal de texto.
3. Desactiva **Pasar clics** para mover la ventana y cambiar su tamaño. Vuelve a activarlo y minimiza el panel en la bandeja del sistema. Al cerrar el panel, DriftChat sigue activo si hay una bandeja disponible. Elige Salir en la bandeja para cerrarlo.

**Novedades de 0.9.1** · Los GIF de Discord están activados. Los enlaces externos GIF y AVIF se activan por separado en Ajustes → Herramientas de chat → Mensajes. Los sitios externos pueden ver tu IP y la URL solicitada si los activas. En Escritorio puedes desactivar la minimización al cerrar o activar el ajuste del ancho al aumentar el texto.

## Personalización

| Herramientas de chat | Perfiles de juego |
| --- | --- |
| [![Herramientas de chat](docs/media/tools.png)](docs/media/tools.png) | [![Perfiles de juego](docs/media/gaming.png)](docs/media/gaming.png) |
| Filtra bots y palabras clave, resalta menciones y ajusta el tamaño, el espaciado y la opacidad del texto. | Guarda una configuración por juego, cambia de perfil o asigna un atajo al Stream Deck. |

**Combina canales.** Pulsa ＋ para fijar hasta tres canales junto al actual. La estrella guarda un favorito sin suscribirte al canal.

**Elige tu estilo.** Cambia entre el modo claro y oscuro, elige un color de acento y baja la opacidad del fondo a cero para dejar solo el texto.

| Atajo predeterminado | Acción |
| --- | --- |
| <kbd>Ctrl + Alt + O</kbd> | Mostrar u ocultar la ventana flotante |
| <kbd>Ctrl + Alt + L</kbd> | Activar o desactivar el paso de clics |
| <kbd>Ctrl + Alt + H</kbd> | Ocultar y borrar el chat |
| <kbd>Ctrl + Alt + P</kbd> | Pausar o reanudar la recepción de mensajes |

<a name="faq"></a>

## Preguntas frecuentes

<details>
<summary><strong>¿Necesito añadir un bot al servidor?</strong></summary>

No. DriftChat se conecta a Discord de escritorio en tu equipo. La versión web por sí sola no basta.

</details>

<details>
<summary><strong>¿Por qué aparece invalid_scope en Discord?</strong></summary>

Comprueba que la cuenta activa en Discord de escritorio haya aceptado la invitación de prueba. Descargar la aplicación no habilita el acceso en directo.

</details>

<details>
<summary><strong>¿Por qué no veo el chat en el juego?</strong></summary>

Prueba el modo ventana o sin bordes. En Linux, Wayland puede limitar la posición y los atajos globales. Prueba X11 o XWayland.

</details>

<details>
<summary><strong>¿Pueden ver mis mensajes los espectadores?</strong></summary>

La captura de pantalla puede incluir el chat. Comprueba la vista previa antes de emitir. Ctrl + Alt + H oculta y borra el chat, pero el panel de control sigue visible.

</details>

## Privacidad

DriftChat procesa los mensajes localmente. No envía conversaciones ni estadísticas de uso a ZealousP Labs. Discord gestiona la autorización y los archivos multimedia solicitados. Las comprobaciones opcionales de actualizaciones consultan GitHub. Las preferencias y los favoritos se guardan en tu dispositivo.

[Política de privacidad](PRIVACY.md) · [Condiciones](https://zealousp.com/driftchat-terms.html) · [Revisión de seguridad](docs/REVIEW.md) · [Informar de un problema de seguridad en privado](SECURITY.md)

---

[Informar de un error](https://github.com/zealousplabs/DriftChat/issues/new?template=bug.yml) · [Sugerir una función](https://github.com/zealousplabs/DriftChat/issues/new?template=feature.yml) · [Contribuir](CONTRIBUTING.md) · [Compilar](docs/BUILD.md)

<p align="center"><a href="https://zealousp.com/#driftchat">ZealousP Labs</a> &nbsp; · &nbsp; <a href="mailto:zealousplabs@gmail.com">Ayuda</a> &nbsp; · &nbsp; <a href="https://ko-fi.com/zealousplabs">Ko-fi</a></p>
<p align="center"><sub>Proyecto independiente de ZealousP Labs, sin afiliación ni respaldo de Discord.</sub></p>
