# Tus Recetas Chef

Aplicación de escritorio sencilla e intuitiva para **buscar, guardar y cocinar recetas del mundo** (de la búsqueda a la realización).

- **Idioma principal:** castellano (español), con opción para cambiar a **English**.
- **Búsqueda en la red (en castellano):** busca recetas en fuentes españolas (Recetas El Periódico) y añade respaldo web.
- **Niveles de chef:** Principiante, Amateur, Profesional, Experto.
- **Interfaz simple:** lista de recetas, editor, modo claro/oscuro, guardado local automático.
- **Sin dependencias externas:** solo Python estándar (Tkinter incluido en la instalación habitual de Python en Windows).

## Uso

1. Instala Python 3 (en Windows, desde python.org).
2. Ejecuta:

```bash
python recetario.pyw
```

3. Escribe un plato (ej. `tortilla de patatas`, `pollo`, `paella`) y pulsa **“Buscar recetas en la red”**.
4. Selecciona una receta, edítala si quieres y pulsa **Guardar receta**.

Las recetas se guardan en `~/recetario.json`.

## Donaciones

Gracias por las donaciones para seguir mejorando.

Donación Bitcoin (Electrum): escanea el QR `donaciones_electrum_qr.png` o usa la dirección indicada en la app.

> Nota: reemplaza la dirección de donación en `recetario.pyw` (`DIRECCION_DONACION`) por tu dirección real de Electrum antes de publicar.

## Licencia

MIT
