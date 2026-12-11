<?php
if ($_SERVER["REQUEST_METHOD"] == "POST") {

    $nombre = trim($_POST['nombre']);
    $email = trim($_POST['email']);
    $telefono = trim($_POST['telefono']);
    $fecha_entrada = $_POST['fecha_entrada'];
    $fecha_salida = $_POST['fecha_salida'];
    $huespedes = $_POST['huespedes'];
    $comentarios = trim($_POST['comentarios']);

    $errores = [];

    if (empty($nombre)) {
        $errores[] = "El nombre es obligatorio.";
    }

    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $errores[] = "El formato del correo no es válido.";
    }

    $hoy = date('Y-m-d');
    if ($fecha_entrada < $hoy) {
        $errores[] = "La fecha de entrada no puede ser en el pasado.";
    }
    
    if ($fecha_salida <= $fecha_entrada) {
        $errores[] = "La fecha de salida debe ser posterior a la de entrada.";
    }

    if ($huespedes < 1) {
        $errores[] = "Debe haber al menos 1 huésped.";
    }

    if (empty($errores)) {
        
        $archivo_json = '../data/reservas.json';

        $reservas = [];
        if (file_exists($archivo_json)) {
            $contenido = file_get_contents($archivo_json);
            $reservas = json_decode($contenido, true);
        }

        $nueva_reserva = [
            "id" => count($reservas) + 1,
            "nombre" => $nombre,
            "email" => $email,
            "telefono" => $telefono,
            "fecha_entrada" => $fecha_entrada,
            "fecha_salida" => $fecha_salida,
            "huespedes" => (int)$huespedes,
            "comentarios" => $comentarios
        ];

        $reservas[] = $nueva_reserva;
        file_put_contents($archivo_json, json_encode($reservas, JSON_PRETTY_PRINT));
    }
} else {
   
    header("Location: ../reserva.html");
    exit;
}
?>

<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title><?php echo empty($errores) ? 'Reserva Exitosa' : 'Error en la Reserva'; ?></title>
  
  
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lilita+One&family=Linden+Hill:ital@0;1&display=swap">
  
  <style>
    
    :root {
      --colores-principal1: #00493d;
      --colores-secundario1: #da6104;
      --colores-secundario2: #c25603;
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

    body { 
      font-family: var(--fonts-body); 
      background-color: var(--colores-blanco2); 
      color: var(--colores-gris1); 
      line-height: 1.6;
      display: flex;
      flex-direction: column;
      min-height: 100vh; 
    }

    .form-container { 
      flex: 1;
      width: 100%;
      max-width: 800px; 
      margin: 40px auto; 
      background-color: var(--colores-blanco); 
      padding: 40px 50px; 
      border-radius: var(--radius-md); 
      box-shadow: var(--shadows-header); 
    }

    .header-form { text-align: center; margin-bottom: 30px; }

    h1 { 
      font-family: var(--fonts-titles); 
      color: var(--colores-principal1); 
      font-size: 2.5rem;
      margin-bottom: 10px;
    }

    p.subtitle { color: var(--colores-gris3); font-size: 1.1rem; }

    
    .alert-error {
      background-color: #fce8e6;
      border-left: 4px solid var(--colores-rojo1);
      color: var(--colores-rojo1);
      padding: 15px 20px;
      border-radius: 4px;
      margin-bottom: 30px;
    }
    .alert-error ul { margin-left: 20px; }
    .alert-error li { margin-bottom: 5px; }

    .form-group { margin-bottom: 20px; display: flex; flex-direction: column; }
    label { font-weight: bold; margin-bottom: 8px; color: var(--colores-principal1); font-size: 1rem; }
    
    input, textarea { 
      padding: 12px 15px; border: 1px solid var(--colores-gris3); border-radius: var(--radius-md); 
      font-family: var(--fonts-body); font-size: 1.1rem; background-color: var(--colores-blanco); color: var(--colores-gris1);
    }

    input:focus, textarea:focus { outline: none; border-color: var(--colores-secundario1); box-shadow: 0 0 0 2px rgba(218, 97, 4, 0.2); }

    .row { display: flex; gap: 20px; }
    .row .form-group { flex: 1; }

    button { 
      background-color: var(--colores-secundario1); color: var(--colores-blanco); padding: 15px; 
      border: none; border-radius: var(--radius-pill); cursor: pointer; font-size: 1.3rem; 
      font-family: var(--fonts-titles); width: 100%; margin-top: 20px; transition: background-color 0.3s ease;
    }
    button:hover { background-color: var(--colores-secundario2); }

   
    .success-box { text-align: center; padding: 20px 0; }
    .success-box p { font-size: 1.2rem; margin-bottom: 15px; }
    .btn-volver {
      display: inline-block; background-color: var(--colores-principal1); color: var(--colores-blanco);
      padding: 12px 30px; text-decoration: none; border-radius: var(--radius-pill);
      font-family: var(--fonts-titles); font-size: 1.2rem; margin-top: 20px; transition: background 0.3s;
    }
    .btn-volver:hover { background-color: #00332a; }

   
    .site-footer {
      background-color: var(--colores-principal1); color: var(--colores-blanco);
      text-align: center; padding: 40px 20px; font-family: var(--fonts-body); width: 100%;
    }
    .site-footer p { margin: 10px 0; font-size: 1.1rem; }
    .site-footer .hotel-name { font-size: 1.3rem; font-weight: bold; margin-bottom: 15px; letter-spacing: 1px; }
  </style>
</head>
<body>

  <main class="form-container">
    
    <?php if (empty($errores)): ?>
      
      <div class="header-form">
        <h1>¡Reserva Exitosa!</h1>
      </div>
      <div class="success-box">
        <p>Gracias <strong><?php echo htmlspecialchars($nombre); ?></strong>.</p>
        <p>Tu reserva del <strong><?php echo htmlspecialchars($fecha_entrada); ?></strong> al <strong><?php echo htmlspecialchars($fecha_salida); ?></strong> para <strong><?php echo htmlspecialchars($huespedes); ?></strong> huésped(es) ha sido registrada.</p>
        <p>Te contactaremos pronto al correo <strong><?php echo htmlspecialchars($email); ?></strong>.</p>
        <a href="../reserva.html" class="btn-volver">Volver al inicio</a>
      </div>

    <?php else: ?>
      
      <div class="header-form">
        <h1>Revisa tu reserva</h1>
        <p class="subtitle">Encontramos algunos errores en el formulario.</p>
      </div>

      <div class="alert-error">
        <ul>
          <?php foreach ($errores as $error): ?>
            <li><?php echo htmlspecialchars($error); ?></li>
          <?php endforeach; ?>
        </ul>
      </div>

      <form action="procesar_reserva.php" method="POST">
        <div class="form-group">
          <label for="nombre">Nombre completo</label>
          <input type="text" id="nombre" name="nombre" value="<?php echo htmlspecialchars($nombre); ?>" required>
        </div>

        <div class="row">
          <div class="form-group">
            <label for="email">Correo electrónico</label>
            <input type="email" id="email" name="email" value="<?php echo htmlspecialchars($email); ?>" required>
          </div>
          <div class="form-group">
            <label for="telefono">Teléfono</label>
            <input type="tel" id="telefono" name="telefono" value="<?php echo htmlspecialchars($telefono); ?>" required>
          </div>
        </div>

        <div class="row">
          <div class="form-group">
            <label for="fecha_entrada">Fecha de Entrada</label>
            <input type="date" id="fecha_entrada" name="fecha_entrada" value="<?php echo htmlspecialchars($fecha_entrada); ?>" required>
          </div>
          <div class="form-group">
            <label for="fecha_salida">Fecha de Salida</label>
            <input type="date" id="fecha_salida" name="fecha_salida" value="<?php echo htmlspecialchars($fecha_salida); ?>" required>
          </div>
        </div>

        <div class="form-group">
          <label for="huespedes">Número de Huéspedes</label>
          <input type="number" id="huespedes" name="huespedes" min="1" max="10" value="<?php echo htmlspecialchars($huespedes); ?>" required>
        </div>

        <div class="form-group">
          <label for="comentarios">Peticiones especiales (Opcional)</label>
          <textarea id="comentarios" name="comentarios" rows="4"><?php echo htmlspecialchars($comentarios); ?></textarea>
        </div>

        <button type="submit">Corregir y Enviar Reserva</button>
      </form>
    <?php endif; ?>

  </main>

  <footer class="site-footer">
    <p class="hotel-name">Paraíso Tico Hotel & Spa</p>
    <p>La Fortuna, Costa Rica</p>
    <p>&copy; 2026 Paraíso Tico</p>
  </footer>

</body>
</html>