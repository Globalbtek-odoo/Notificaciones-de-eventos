# Notificaciones de eventos empresariales | Globalbtek
**Odoo 20.0** · Versión 20.0.1.3.0 · Licencia GPL-3

![Notificaciones de eventos empresariales](static/description/portada_notificaciones.png)

## ¿Qué hace este módulo?

Centraliza la configuración de destinatarios de notificaciones automáticas por
correo electrónico. Permite elegir qué usuarios internos reciben avisos de
ventas, proyectos y nuevas referencias internas (SKU) de acuerdo con la compañía.
No requiere TOTVS ni middleware externo.

## Beneficios

- Configuración desde **Ajustes → Notificaciones**, sin una aplicación adicional
  en el selector principal.
- Cuatro eventos automáticos y destinatarios seleccionables por compañía.
- Posibilidad de añadir varios usuarios al mismo evento (un registro por usuario).
- Activación o archivado de cada destinatario.
- Cola de correo y plantillas estándar de Odoo.
- Acceso a la configuración reservado a administradores.

## Demostración con capturas reales de Odoo 20

Las imágenes corresponden a la instancia local donde se comprobó el menú,
el formulario y el registro guardado. Se recortó el espacio vacío de las
pantallas para facilitar su lectura.

### Paso 1. Accede a Notificaciones

Abre **Ajustes → Notificaciones** (menú superior, junto a Ajustes generales).

![Lista de notificaciones en Ajustes](static/description/lista_notificaciones.png)

### Paso 2. Configura un destinatario

Presiona **Nuevo** y completa los siguientes campos:

| Campo | Ejemplo |
|---|---|
| Compañía | My Company |
| Evento | Proyecto confirmado |
| Usuario | Administrator |
| Activo (Active) | Marcado |

![Formulario de destinatario](static/description/configuracion_destinatario.png)

Selecciona un usuario interno con correo electrónico configurado, guarda
el registro y verifica que aparezca en la lista. Repite los pasos por cada
usuario y evento. El registro de la captura corresponde a un proyecto confirmado.

### Paso 3. Genera un evento de prueba

Antes de probar, configura un servidor de correo saliente o un entorno de
pruebas de correo. Crea un destinatario activo para cada evento que quieras probar.

| Evento | Pasos del ejemplo | Resultado esperado |
|---|---|---|
| Venta confirmada | En Ventas, crea una cotización y confírmala. | Se encola el correo de venta confirmada. |
| Proyecto confirmado | Configura un producto de servicio para crear un proyecto al venderlo. Añádelo a una cotización y confirma. | Se encola el correo si la venta tiene un proyecto asociado. |
| Alta de SKU | Crea un producto o variante con una referencia interna, o añade la primera referencia a uno existente. | Se encola un correo de alta de SKU. |
| Venta confirmada modificada | Abre un pedido confirmado sin factura vinculada; modifica una cantidad o precio y guarda. | Se encola el correo de modificación. |

Los resultados anteriores son criterios de prueba, no confirmación de que el
correo se haya entregado en la instancia mostrada.

### Paso 4. Verifica el correo

1. Activa el modo desarrollador.
2. En Ajustes, abre el menú técnico de correo electrónico y revisa los correos
   generados por el asunto correspondiente.
3. Comprueba los destinatarios y el estado de entrega. El envío depende de la
   configuración del servidor de correo y la cola de Odoo.
4. Revisa la nota de auditoría en el pedido o producto, si se generó correctamente.

Para suspender avisos de un destinatario, desmarca **Activo** o archiva el
registro. Para volver a habilitarlo, localiza los registros archivados y actívalo.

**Ventas comerciales y de Gobierno:** esta edición puede enviar avisos de ambas,
pero no distingue los tipos de cliente ni dispone de listas de destinatarios
separadas para ellos. El proyecto se detecta mediante los vínculos estándar de
Odoo, sin aprobación propietaria de Gobierno.


## Instalación
1. Copiar esta carpeta de módulo a una ruta de addons personalizada de Odoo.
2. Reiniciar Odoo, actualizar la lista de aplicaciones e instalar
   **Notificaciones de eventos empresariales**.
3. Entrar en **Ajustes → Notificaciones** (menú superior, junto a Ajustes
   generales) con permisos de administrador. Crear una fila por evento, usuario interno y compañía.
4. Configurar el correo saliente de Odoo y comprobar la cola de correos.

## Actualización desde una versión anterior
1. Sustituir la carpeta `gb_business_notifications` por esta versión.
2. Reiniciar Odoo y actualizar la aplicación desde Aplicaciones (no desinstalar).
3. Recargar el navegador y entrar en **Ajustes → Notificaciones**.

El nuevo menú abre directamente los destinatarios. Se conserva el mismo modelo
`gb.notification.recipient`, los mismos registros y los disparadores existentes.
No hay una aplicación adicional en el selector de aplicaciones. La configuración
sigue limitada a administradores, con separación por compañía. Cada fila
corresponde a un usuario interno; se utiliza su correo configurado en Odoo.
Para varios destinatarios del mismo evento, crear varias filas.

## Cambios en 20.0.1.3.0

- README y ficha comercial ampliados en español.
- Portada y capturas reales del menú, formulario y registro de destinatarios.
- Sin cambios de lógica, modelos, seguridad, vistas o plantillas de correo
  respecto de 20.0.1.2.0.

## Cambios en 20.0.1.2.0
- Compatibilidad con el modelo de seguridad `ir.access` de Odoo 20.
- Los permisos de administrador y la restricción global por compañías activas
  se centralizan en `security/ir.access.csv`.
- Se mantiene el menú Ajustes → Notificaciones y la lógica de eventos.
- Se conserva el nombre técnico y el modelo de destinatarios.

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

## Archivos de publicación

- `static/description/index.html`: descripción comercial en español.
- `static/description/icon.png`: icono de la aplicación.
- `static/description/portada_notificaciones.png`: portada.
- `static/description/lista_notificaciones.png` y
  `configuracion_destinatario.png`: capturas reales de Odoo 20.
- `PUBLICACION.md`: instrucciones para cargar el repositorio en Odoo Apps.

La ficha y las capturas se entregan en español según lo solicitado. Las reglas
oficiales de Odoo Apps exigen que la descripción y capturas de la ficha comercial
estén en inglés; prepara esos materiales antes de la publicación si corresponde.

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
