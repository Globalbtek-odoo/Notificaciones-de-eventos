# Guía de publicación en Odoo Apps

## 1. Instala y comprueba el módulo

- Copia la carpeta `gb_business_notifications` directamente en `custom-addons`.
- Reinicia Odoo, actualiza la lista de aplicaciones e instala o actualiza el módulo.
- Entra en Ajustes → Notificaciones y sigue los ejemplos del README.
- Verifica los cuatro eventos, el correo y los permisos antes de distribuir.

## 2. Prepara el repositorio Git

Nombre recomendado: Notificaciones-de-eventos-empresariales.
Crea la rama `20.0` y sube la carpeta `gb_business_notifications` con todo su
contenido. No subas solamente el ZIP. Conserva el nombre técnico, el
manifiesto, la licencia y los recursos de `static/description`.

## 3. Registra el repositorio

1. Accede a https://apps.odoo.com/apps/upload.
2. Introduce la URL de tu repositorio con el sufijo de rama `#20.0`.
   Ejemplo: ssh://git@github.com/Globalbtek-odoo/Notificaciones-de-eventos-empresariales.git#20.0
3. Si es privado, concede el acceso de lectura que indica la guía oficial de Odoo Apps.
4. Verifica el resultado del escaneo y la ficha: versión, nombre, descripción, portada y dependencias.

El manifiesto no incluye precio, por lo que la aplicación se ofrece como gratuita.

## 4. Descripción e idioma

El README es documentación para GitHub; la tienda utiliza
`static/description/index.html` para su ficha comercial y el manifiesto
para localizar la portada. Esta edición incluye ambos en español y dos
capturas reales de Odoo. La política oficial exige descripción y capturas
en inglés para la ficha de Odoo Apps. Prepara una edición de los recursos
comerciales en inglés antes de publicar; no requiere alterar la lógica.

Consulta https://apps.odoo.com/apps/vendor-guidelines y
https://apps.odoo.com/apps/faq.
