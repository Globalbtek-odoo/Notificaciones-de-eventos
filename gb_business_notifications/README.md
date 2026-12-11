# Notificaciones de eventos empresariales | Globalbtek
Odoo 20.0 · Versión 20.0.1.1.0 · GPL-3 · Filas 148–152 del inventario.

## Instalación
1. Copiar esta carpeta de módulo a una ruta de addons personalizada de Odoo.
2. Reiniciar Odoo, actualizar la lista de aplicaciones e instalar
   **Notificaciones de eventos empresariales**.
3. Entrar en **Ajustes → Notificaciones** (menú superior, junto a Ajustes
   generales) con permisos de administrador. Crear una fila por evento, usuario interno y compañía.
4. Configurar el correo saliente de Odoo y comprobar la cola de correos.

## Actualización desde 20.0.1.0.0
1. Sustituir la carpeta `gb_business_notifications` por esta versión.
2. Reiniciar Odoo y actualizar la aplicación desde Aplicaciones (no desinstalar).
3. Recargar el navegador y entrar en **Ajustes → Notificaciones**.

El nuevo menú abre directamente los destinatarios. Se conserva el mismo modelo
`gb.notification.recipient`, los mismos registros y los disparadores existentes.
No hay una aplicación adicional en el selector de aplicaciones. La configuración
sigue limitada a administradores, con separación por compañía. Cada fila
corresponde a un usuario interno; se utiliza su correo configurado en Odoo.
Para varios destinatarios del mismo evento, crear varias filas.

## Eventos (una sola app)
| Fila | Función | Disparador |
|---|---|---|
| 148 | Destinatarios configurables | Configuración por evento y compañía |
| 149 | Venta confirmada | Cambio de borrador/enviada a venta confirmada |
| 150 | Proyecto confirmado | Confirmación de venta con proyectos asociados mediante sale_project |
| 151 | Alta de SKU | Creación de variante con referencia interna o asignación inicial de referencia |
| 152 | Modificación de venta | Cambio real de campos comerciales o líneas de un pedido confirmado sin factura vinculada |

La modificación contempla cliente, direcciones, vendedor, equipo, lista de precios,
condiciones de pago, posición fiscal, referencia cliente, fecha compromiso,
almacén si existe y líneas comerciales (producto, cantidad, unidad, precio,
descuento, impuesto, descripción). Se excluyen notas, secciones, cambios técnicos,
confirmación y facturación. Un guard de contexto evita duplicados cuando los
cambios de línea ocurren dentro de una escritura del pedido.

El envío se encola mediante mail.template, con plantillas editables; no se envía
SMTP dentro de la transacción. Se intenta registrar una nota interna de auditoría.
Sin configuración activa para un evento no se envía nada. Venta confirmada añade
al usuario interno que confirma; alta de SKU añade al creador y al usuario que
registra la referencia, si son miembros activos de la compañía y tienen correo.
Los productos compartidos usan la compañía activa para elegir destinatarios.

## Adaptaciones para una aplicación independiente
Se extrajeron las funcionalidades de custom_crm_totvs (modelo de destinatarios,
métodos _notify_* y plantillas), eliminando las conexiones específicas de TOTVS.
No se incluye middleware, validación propietaria de Gobierno ni aprobaciones.
Proyecto confirmado se interpreta como pedido confirmado con proyecto estándar
asociado, no como alta externa. SKU se interpreta como referencia interna de
Odoo, no como alta en conexión 40. Se usa un tipo propio para modificación en
lugar de reutilizar la lista de SKU; sin separación Comercial/Gobierno.
El nuevo modelo es gb.notification.recipient: no migra automáticamente registros
de custom.notification.recipient. Instalar en una base limpia o de prueba sin
custom_crm_totvs para evitar avisos duplicados por el módulo original.

## Pruebas de aceptación priorizadas
- Configurar destinatarios por evento y confirmar un pedido sin proyecto:
  solo aviso de venta, una vez.
- Confirmar una venta de servicio con creación de proyecto: aviso de venta y
  proyecto si ambos tienen configuración.
- Crear variante con referencia; asignar por primera vez una referencia a otra:
  cada alta genera aviso; cambiar una referencia existente no genera otro.
- Editar cantidad/precio de línea confirmada sin factura: un aviso por operación;
  editar nota, confirmar, facturar o repetir el mismo valor no genera aviso.
- Desactivar destinatario y comprobar que deja de recibir; validar separación
  por empresa, permisos de usuario y que al cliente no se le añada automáticamente.
- Revisar cola de correos y nota interna; entregar correo con servidor de prueba.

Se incluyeron tests Odoo para ejecutar en una base de pruebas. La revisión
estática no sustituye la instalación, ejecución de tests ni prueba del correo
en Odoo 20. No se ha publicado en Odoo Apps.

Versión objetivo 20.0: se revisaron el formulario CRM, el modelo de ventas y
los campos estándar accesibles en la rama pública 20.0. El código del proyecto
original era de la versión 19; no implica compatibilidad certificada con 20.0.
Antes de marketplace, ejecutar las pruebas de instalación en Odoo 20.0.
