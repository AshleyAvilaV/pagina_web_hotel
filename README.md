# Proyecto Final — Página Web de un Hotel

Proyecto final del curso **Programación 3**: diseño y desarrollo de la página web de un hotel ficticio que integra HTML5, CSS3, Bootstrap, JavaScript, AJAX con jQuery, PHP y un dashboard con AdminLTE.

> **Estado:** en planificación (semana 5). La temática y el nombre del hotel se definen esta semana.

## Equipo

| Integrante | Páginas propias | Área transversal |
|---|---|---|
| Dorian | Login y Dashboard | Repositorio, integración y versión final |
| Denisse | Inicio y Servicios | Identidad visual y CSS global |
| Ashley | Habitaciones y Ubicación | Documentación y control de calidad responsivo |
| Yojan | Reserva/Contacto | Validaciones JS, AJAX y PHP |

El reparto es una propuesta y se detalla en el plan de ejecución.

## Documentación

- 📋 [**Plan de ejecución**](docs/PLAN_DE_EJECUCION.md): requisitos del proyecto, reparto de responsabilidades, cronograma de la semana 5 a la 15, flujo de trabajo en GitHub, riesgos y próximos pasos.
- 📌 [**Tablero de tareas**](https://github.com/users/dorianprogrammer/projects/1): quién hace qué y en qué estado va cada tarea (Por hacer, En curso, En revisión, Hecho). Cada tarea es un [issue](https://github.com/AshleyAvilaV/pagina_web_hotel/issues) de este repositorio.

## Cómo ejecutarlo

> Por completar cuando exista la primera versión del sitio.

El proyecto usa PHP y AJAX, por lo que **no se debe abrir el HTML con doble clic**; hay que servirlo desde un servidor local:

1. Instalar [XAMPP](https://www.apachefriends.org/) e iniciar **Apache**.
2. Clonar este repositorio dentro de la carpeta `htdocs` de XAMPP.
3. Abrir `http://localhost/<nombre-de-la-carpeta>/` en el navegador.

Alternativa sin XAMPP: `php -S localhost:8000` desde la raíz del proyecto.

### Credenciales de demostración

El login es simulado (no hay autenticación real). Para entrar al dashboard:

| Correo | Contraseña |
|---|---|
| `admin@paraisotico.cr` | `Paraiso2026` |

## Estructura del proyecto

> Estructura planeada; se irá completando con el propósito de cada archivo.

```
├── index.html          # Inicio
├── servicios.html
├── habitaciones.html
├── reserva.html        # Reserva / Contacto
├── ubicacion.html
├── login.html          # Login → dashboard
├── dashboard/          # AdminLTE
├── assets/             # css, js, img, vendor
├── data/               # JSON simulados
├── php/                # contacto.php
└── docs/               # plan de ejecución y material de apoyo
```

### Propósito de cada archivo

| Archivo / carpeta | Propósito |
|---|---|
| `index.html` | Página de inicio. Por ahora solo tiene el header compartido. |
| `servicios.html` | Servicios del hotel (restaurante, spa, tours…). Por ahora es un marcador de posición. |
| `habitaciones.html` | Tipos de habitación, galería y precios simulados. Por ahora es un marcador de posición. |
| `reserva.html` | Formulario de reserva y contacto. Por ahora es un marcador de posición. |
| `ubicacion.html` | Mapa interactivo y cómo llegar. Por ahora es un marcador de posición. |
| `login.html` | Login simulado según el Figma: valida los campos con JavaScript, compara con las credenciales de demostración y redirige al dashboard. |
| `dashboard/index.html` | Panel de administración con AdminLTE, ChartJS y DataTables. Por ahora es un marcador de posición. |
| `assets/css/` | Hojas de estilo propias (`estilos.css` con variables en `:root`, Flexbox y Grid). |
| `assets/css/estilos.css` | Estilos globales que cargan todas las páginas: paleta y tipografías en variables (`:root`), base tipográfica y el header compartido (navbar + menú lateral). |
| `assets/css/inicio.css` | Estilos propios de la página de Inicio. |
| `assets/css/login.css` | Estilos del login: panel con foto, formulario, estados de los campos (válido, error, foco) y versión móvil. |
| `assets/img/hojas-decorativas.png` | Hojas decorativas de las esquinas del header. |
| `assets/img/login-panel.jpg` | Foto del panel izquierdo del login (volcán y piscina). |
| `assets/js/` | Scripts propios (`showMenu.js`, `validaciones.js`, `ajax.js`, `dashboard.js`). |
| `assets/js/login.js` | Login simulado: validación de correo y contraseña, mostrar/ocultar contraseña, "Recordarme" (guarda el correo en `localStorage`), aviso de funciones no disponibles y redirección al dashboard. |
| `assets/js/showMenu.js` | Abre y cierra el menú del header en móvil (agrega o quita la clase `is-open`). El header está escrito directamente en cada página, así que un cambio en él se hace en todas. |
| `assets/img/` | Imágenes optimizadas, organizadas por sección. |
| `assets/vendor/` | Librerías externas (Bootstrap, jQuery, ChartJS, DataTables) si se usan en local en lugar de CDN. |
| `assets/vendor/bootstrap/` | Bootstrap 5.3.8 en local: `css/bootstrap.min.css` (estilos y rejilla) y `js/bootstrap.bundle.min.js` (componentes interactivos, incluye Popper). Los `.map` solo sirven para depurar en el navegador. |
| `assets/vendor/jquery/` | jQuery 3.7.1 en local (AJAX y manipulación del DOM). |
| `data/` | Archivos JSON simulados (habitaciones, servicios, estadísticas) y reservas guardadas por PHP. |
| `php/` | Scripts de servidor; aquí irá `contacto.php`. |
| `docs/` | Plan de ejecución y material de apoyo. |
| `.github/workflows/revision-ia.yml` | Pipeline de GitHub Actions: en cada Pull Request ejecuta `revision_ia.py` y publica el resultado como comentario del PR. Los umbrales se cambian con `UMBRAL_ALTO` y `UMBRAL_AMBIGUO`; con `FALLAR_SI_ALTO: "true"` el check falla si el índice es alto. |
| `.github/scripts/revision_ia.py` | Calcula un índice (0–100 %) de posible código generado con IA a partir de señales en las líneas añadidas y en los commits del PR. Es un indicador para el revisor, no una prueba. Se puede probar en local con `python3 .github/scripts/revision_ia.py --base origin/main`. |
| `.gitignore` | Excluye archivos del sistema, de editores y los datos generados por el formulario (`data/reservas.json`). |
| `.gitkeep` | Archivo vacío para que Git guarde las carpetas que todavía no tienen contenido; se borra cuando la carpeta tenga archivos reales. |

## Créditos

> Por completar: fuentes y licencias de imágenes, y librerías utilizadas.

| Recurso | Uso | Fuente | Licencia |
|---|---|---|---|
| Lilita One y Linden Hill | Tipografías de títulos y texto | [Google Fonts](https://fonts.google.com/) | SIL Open Font License 1.1 |
| Material Symbols Rounded | Íconos | [Google Fonts — Icons](https://fonts.google.com/icons) | Apache 2.0 |
| Bootstrap 5.3.8 | Rejilla y componentes | [getbootstrap.com](https://getbootstrap.com/) | MIT |
| jQuery 3.7.1 | AJAX y DOM | [jquery.com](https://jquery.com/) | MIT |
| Bootstrap Icons (Instagram, Facebook, WhatsApp) | Íconos de redes en el header, como SVG en línea | [icons.getbootstrap.com](https://icons.getbootstrap.com/) | MIT |
| Hojas decorativas (`hojas-decorativas.png`) | Adorno del header | Exportada del Figma del equipo — **pendiente: confirmar el origen de la imagen** | Por confirmar |
| Foto del login (`login-panel.jpg`) | Panel izquierdo del login | Exportada del Figma del equipo — **pendiente: confirmar el origen de la imagen** | Por confirmar |
| Foto (`hero-hotel.jpg`) | Fondo del inicio | [Polina Kuzovkova en Unsplash](https://unsplash.com/es/fotos/TqUyvdsUAIQ) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`sobre-hotel.jpg`) | Sección sobre el hotel (inicio) | [You Le en Unsplash](https://unsplash.com/es/fotos/H8PPg2wnvJA) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`naturaleza.jpg`) | Tarjeta de naturaleza (inicio) | [Rikin Katyal en Unsplash](https://unsplash.com/es/fotos/IPa-v6Bir1E) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`spa.jpg`) | Tarjeta de spa (inicio y servicios) | [engin akyurt en Unsplash](https://unsplash.com/es/fotos/ZbzYDboN7fg) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`gastronomia.jpg`) | Tarjeta de gastronomía (inicio) | [Alfredo Burgos en Unsplash](https://unsplash.com/es/fotos/FI64E7mPW00) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`portada-habitaciones.jpg`) | Portada de habitaciones | [Ahmed Rangel en Unsplash](https://unsplash.com/es/fotos/QAzk_ceFf-w) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`volcan.jpg`) | Habitación Volcán | [visualsofdana en Unsplash](https://unsplash.com/es/fotos/T5pL6ciEn-I) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`suite.jpg`) | Suite Arenal | [@sidathkc en Unsplash](https://unsplash.com/es/fotos/ieIVupp0lpY) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`Catarata.jpg`) | Habitación Familiar Catarata | [Tran Vinh en Unsplash](https://unsplash.com/es/fotos/T0pcSrFn9Qo) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`bosque.jpg`) | Habitación Bosque | [Marc Wieland en Unsplash](https://unsplash.com/es/fotos/RAXD1BlJmSs) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`servicio-piscina.jpg`) | Servicio de piscina | [The Anam en Unsplash](https://unsplash.com/es/fotos/J9O3WcJ5N74) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`servicio-restaurante.jpg`) | Servicio de restaurante | [Brands&People en Unsplash](https://unsplash.com/es/fotos/iFyLBKmCrmQ) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Foto (`portada-ubicacion.jpg`) | Portada de ubicación | [J. Amill Santiago en Unsplash](https://unsplash.com/es/fotos/Tll9Wx9QZwE) | [Licencia de Unsplash](https://unsplash.com/es/licencia) |
| Mapa (`mapa-ubicacion.png`) | Mapa de La Fortuna (ubicación) | Datos y teselas de [OpenStreetMap](https://www.openstreetmap.org/copyright); el marcador del hotel se agregó encima | [ODbL](https://opendatacommons.org/licenses/odbl/) — © OpenStreetMap contributors |
