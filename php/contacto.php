<?php
if ($_SERVER["REQUEST_METHOD"] == "POST") {

    $nombre = trim($_POST['nombre']);
    $email = trim($_POST['email']);
    $asunto = trim($_POST['asunto']);
    $mensaje = trim($_POST['mensaje']);

    $errores = [];

    
    if (empty($nombre)) {
        $errores[] = "El nombre es obligatorio.";
    }
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $errores[] = "El formato del correo no es válido.";
    }
    if (empty($asunto)) {
        $errores[] = "El asunto es obligatorio.";
    }
    if (empty($mensaje)) {
        $errores[] = "El mensaje no puede estar vacío.";
    }

    
    if (empty($errores)) {
        
        
        $archivo_json = '../data/contacto.json';

        
        $mensajes = [];
        if (file_exists($archivo_json)) {
            $contenido = file_get_contents($archivo_json);
            $mensajes = json_decode($contenido, true);
        }

      
        $nuevo_mensaje = [
            "id" => count($mensajes) + 1,
            "fecha" => date('Y-m-d H:i:s'),
            "nombre" => $nombre,
            "email" => $email,
            "asunto" => $asunto,
            "mensaje" => $mensaje
        ];

      
        $mensajes[] = $nuevo_mensaje;
        file_put_contents($archivo_json, json_encode($mensajes, JSON_PRETTY_PRINT));
    }
} else {
   
    header("Location: ../contacto.html");
    exit;
}
?>

<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title><?php echo empty($errores) ? 'Mensaje Enviado' : 'Error de Validación'; ?></title>
  
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lilita+One&family=Linden+Hill:ital@0;1&display=swap">
  
  <style>
   
    :root {
      --colores-principal1: #00493d;
      --colores-secundario1: #da6104;
      --colores-blanco: #ffffff;
      --colores-blanco2: #f6f2ef;
      --colores-gris1: #1f1f1f;
      --colores-gris3: #8c847d;
      --colores-rojo1: #b5402f;
      --fonts-titles: "Lilita One", system-ui, sans-serif;
      --fonts-body: "Linden Hill", Georgia, serif;
      --radius-pill: 999px;
      --radius-md: 12px;
      --shadows-header: 0 2px 8px rgba(61, 43, 26, 0.08);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: var(--fonts-body); background-color: var(--colores-blanco2); color: var(--colores-gris1); line-height: 1.6; display: flex; flex-direction: column; min-height: 100vh; }
    
    .content-container { flex: 1; width: 100%; max-width: 600px; margin: 80px auto; background-color: var(--colores-blanco); padding: 40px 50px; border-radius: var(--radius-md); box-shadow: var(--shadows-header); text-align: center; }
    
    h1 { font-family: var(--fonts-titles); color: var(--colores-principal1); font-size: 2.5rem; margin-bottom: 20px; }
    p { font-size: 1.2rem; margin-bottom: 20px; }

    .alert-error { background-color: #fce8e6; border-left: 4px solid var(--colores-rojo1); color: var(--colores-rojo1); padding: 15px 20px; border-radius: 4px; margin-bottom: 30px; text-align: left; }
    .alert-error ul { margin-left: 20px; }

    .btn-volver {
      display: inline-block; background-color: var(--colores-secundario1); color: var(--colores-blanco);
      padding: 12px 30px; text-decoration: none; border-radius: var(--radius-pill);
      font-family: var(--fonts-titles); font-size: 1.2rem; transition: background 0.3s;
    }
    .btn-volver:hover { background-color: #c25603; }

    .site-footer { background-color: var(--colores-principal1); color: var(--colores-blanco); text-align: center; padding: 40px 20px; font-family: var(--fonts-body); width: 100%; }
    .site-footer p { margin: 10px 0; font-size: 1.1rem; }
    .site-footer .hotel-name { font-size: 1.3rem; font-weight: bold; margin-bottom: 15px; letter-spacing: 1px; }
  </style>
</head>
<body>

  <main class="content-container">
    <?php if (empty($errores)): ?>
      <h1>¡Mensaje Enviado!</h1>
      <p>Gracias <strong><?php echo htmlspecialchars($nombre); ?></strong>, hemos recibido tu consulta.</p>
      <p>Te responderemos pronto al correo <strong><?php echo htmlspecialchars($email); ?></strong>.</p>
      <br>
      <a href="../contacto.html" class="btn-volver">Volver al inicio</a>
    <?php else: ?>
      <h1>Revisa tu mensaje</h1>
      <div class="alert-error">
        <ul>
          <?php foreach ($errores as $error): ?>
            <li><?php echo htmlspecialchars($error); ?></li>
          <?php endforeach; ?>
        </ul>
      </div>
      <p>Por favor, corrige los errores e inténtalo de nuevo.</p>
      <br>
      <a href="../contacto.html" class="btn-volver">Volver al formulario</a>
    <?php endif; ?>
  </main>

  <footer class="site-footer">
    <p class="hotel-name">Paraíso Tico Hotel & Spa</p>
    <p>La Fortuna, Costa Rica</p>
    <p>&copy; 2026 Paraíso Tico</p>
  </footer>

</body>
</html>