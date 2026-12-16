# Jecamavi Control Center

Panel privado Mobile First. Backend Python 3.10+ sin dependencias; registro de seis aplicaciones, directorio paginado y búsqueda, fuentes faltantes visibles, sesión firmada HttpOnly/Secure/SameSite y comprobación de origen. No hay datos demo, credenciales ni cuentas reales dentro del paquete.

## Estado
- Folio: adaptador SQLite de solo lectura, basado en tablas `owners` y `authkit_identities` conocidas. No consulta contenido de agendas. Suscripciones y descargas quedan nulas hasta conectar las fuentes autorizadas.
- NERVE, RoadFlow, Rewindrive, Apordia y Pulso Club: registrados, pendientes de inspeccionar sus bases de datos y conectar adaptadores. NERVE solo acepta cuentas de médicos/clínicas/personal administrativo; nunca pacientes.
- Cada fuente entrega un JSON privado `<app>.json` en `JECAMAVI_DATA` con `app`, `updated_at` ISO UTC, `source`, `accounts`, `subscriptions`, `downloads`, `revenue_mxn`, `users` (campos permitidos: `name`, `email`, `provider`, `created_at`, `plan`, `role`, `test`). Usar `null` para datos no comprobados. No sumar cuentas como personas únicas.
- Ingresos, descargas, actividad y suscripciones necesitan sus propias integraciones. No inferir actividad a partir de sesiones ni planes a partir de cuentas.

## Despliegue previsto (VPS existente)
1. Crear usuario de servicio `jecamavi-admin` sin acceso de shell, directorio de código de solo lectura y directorio de datos privado (0750), con archivos de fuentes 0640, propiedad/grupo apropiados. No abrir permisos de Docker ni exponer las bases de datos. Usar un colector de cada app con acceso estrictamente de lectura a sus tablas administrativas; escribir los JSON atómicamente.
2. Como administrador local, `python3 server.py --configure /etc/jecamavi-admin.env` genera la configuración en un archivo 0600. No compartir contraseña ni secretos por chat. Configurar systemd `EnvironmentFile` con ese archivo, `User=jecamavi-admin`, `WorkingDirectory=/opt/jecamavi-admin`, `ExecStart=/usr/bin/python3 /opt/jecamavi-admin/server.py`, `Restart=on-failure`, `NoNewPrivileges=true`, `ProtectSystem=strict`, `ProtectHome=true`. El servicio solo escucha en 127.0.0.1:3680.
3. Folio: verificar esquema y permisos; ejecutar `collect_folio.py --db /ruta/lectura/agenda.sqlite --output /var/lib/jecamavi-admin/folio.json` bajo colector con acceso de solo lectura a SQLite incluyendo WAL/SHM; no utilizar `immutable=1` para una base activa. Configurar temporizador. Si se desea, `FOLIO_TEST_ACCOUNTS` contiene identificadores autorizados separados por comas. No utilizar datos clínicos.
4. Crear DNS A de `admin.jecamavi.com` al VPS principal solo cuando esté listo el servicio. Configurar HTTPS y Nginx en un vhost nuevo, sin alterar dominio principal ni vhosts de apps. `proxy_pass http://127.0.0.1:3680;` y `proxy_set_header Host $host;`. Proteger la clave y el directorio de snapshots; sin acceso HTTP directo. Redirigir HTTP a HTTPS.
5. Probar `/api/overview` y `/api/users` sin sesión (403), autenticación con credenciales autorizadas, cierre de sesión, filtro móvil y actualización de datos. La app instalada en iPhone se añade desde Safari. Sin servicio worker para evitar almacenar datos personales en caché.

## Pruebas locales
`python3 -m unittest -v test_admin.py`. Los datos de prueba se crean temporalmente, nunca se incluyen en producción.

## Continuidad en un proyecto independiente
Repositorio: SKRMX/jecamavi-web; rama: feature/control-center; directorio: control-center/.
Al 16 de diciembre de 2026 el código base está preparado, las tres pruebas locales pasaron, pero no se ha desplegado el panel central. El dominio principal jecamavi.com sigue en su hosting actual. Folio Admin sigue independiente en https://app.folio-agenda.com/admin/. El nuevo panel no debe modificar Folio ni las demás aplicaciones. El siguiente paso es recuperar acceso a la Mac mini/VPS principal, inspeccionar únicamente los esquemas administrativos, configurar acceso privado y realizar las pruebas de integración antes de publicar admin.jecamavi.com. Las métricas Apple Analytics están pendientes de permisos y las de RevenueCat requieren un conector de actualización real. Los valores no disponibles deben permanecer nulos. No guardar credenciales ni registros de usuarios en GitHub.

## Despliegue Docker (KVM 2)
La rama feature/control-center contiene el panel separado. Ejecutar deploy/setup-vps.sh como administrador en el VPS; solicitará una contraseña sin mostrarla ni escribirla en Git. La configuración se almacena exclusivamente en /etc/jecamavi-admin.env con modo 0600. El usuario se introduce durante la configuración. No compartir contraseñas en chat; usar una nueva contraseña exclusiva. El contenedor no tiene acceso al socket Docker ni a bases de datos; solo lee snapshots privados. El vhost inicial responde únicamente a health por HTTP. Configurar DNS y certificado antes de habilitar login HTTPS.
El colector host collect_vps.py incorpora Folio, Apordia y RoadFlow según esquemas locales y nombres de contenedores previamente observados. Debe validarse en producción; errores mantienen la fuente anterior o pendiente. NERVE requiere confirmar nombre de base y esquema de producción. Cunning Clothes, Sticki, Rewindrive y Pulso requieren identificar su fuente real. No se inventan cuentas ni descargas.
Los datos de App Store Connect y RevenueCat deben integrarse con credenciales de alcance limitado, de forma independiente a los conteos de cuentas. No mezclar periodos ni cuentas con descargas.

RevenueCat: se verificaron los proyectos asociados a las aplicaciones iOS; los proyectos duplicados de NERVE y Folio contienen solamente Test Store y se excluyen. El mapa de proyectos está en revenuecat-projects.json.example. App Store Connect está configurado en RevenueCat para NERVE, Folio y Rewindrive; Apordia y RoadFlow todavía no lo tienen configurado en RevenueCat. Esto no confirma permisos de App Analytics ni descargas disponibles.
