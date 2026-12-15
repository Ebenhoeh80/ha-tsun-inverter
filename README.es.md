<p align="center">
  <img src="custom_components/tsun/brand/icon@2x.png" alt="TSUN Inverter" width="128">
</p>

<h1 align="center">TSUN Inverter para Home Assistant</h1>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Abrir en Marketplace"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/v/release/Ebenhoeh80/ha-tsun-inverter?style=for-the-badge" alt="GitHub Release"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/downloads/Ebenhoeh80/ha-tsun-inverter/total?style=for-the-badge&label=Descargas" alt="Descargas de releases"></a>
</p>


[![Patrocinar en GitHub](https://img.shields.io/badge/%E2%9D%A4%20Patrocinar%20en%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/Ebenhoeh80)
[![Donar con PayPal](https://img.shields.io/badge/%E2%9D%A4%20Donar%20con%20PayPal-00457C.svg?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/pool/9p84qTHCFr?sr=wccr)
[![Buy Me a Coffee](https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00.svg?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/daneben)

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · Español


[![Repositorio personalizado de HACS](https://img.shields.io/badge/HACS-custom-orange.svg)](https://hacs.xyz/docs/repositories)

Integración de Home Assistant para inversores y baterías TSUN Gen3/Gen3+. Admite el
[proxy TSUN Gen3](https://github.com/s-allius/tsun-gen3-proxy) local mediante MQTT y la API de TSUN Smart en modo solo lectura.

## Requisitos previos

### Fuente MQTT
- Home Assistant 2024.11.0 o posterior (necesario por `ConfigFlowResult` y la entrada de configuración del coordinador)
- La integración MQTT de Home Assistant debe estar configurada
- Un proxy TSUN Gen3 que publique sus datos en el mismo broker

### Fuente de nube TSUN Smart
- Una cuenta válida de la aplicación TSUN Smart
- Una planta y un inversor visibles en esa cuenta
- Acceso de red a `pro.talent-monitoring.com`

La contraseña no se guarda en texto plano: se transforma en una huella SHA-256 antes de almacenarla en la entrada de configuración de Home Assistant.

## Instalación mediante HACS

1. HACS → **Integraciones** → menú (⋮) → **Repositorios personalizados**.
2. Añade `https://github.com/Ebenhoeh80/ha-tsun-inverter` con el tipo **Integration**.
3. Busca «TSUN Inverter», instálalo y reinicia Home Assistant.
4. **Ajustes → Dispositivos y servicios → Añadir integración** → selecciona «TSUN Inverter».
5. Elige la fuente de datos:
   - **Proxy MQTT**: confirma la configuración; la integración MQTT existente detecta los inversores automáticamente.
   - **Nube TSUN Smart**: introduce las credenciales de la aplicación, selecciona la planta si hace falta y elige un intervalo de 10 a 180 segundos.

## Instalación manual

Copia `custom_components/tsun/` en el directorio `config/custom_components/` de tu instalación de Home Assistant y reinicia HA.

## Entidades proporcionadas

| Plataforma | Entidad |
|---|---|
| Sensor | Potencia nominal, generación diaria, generación total |
| Sensor (nube) | Potencia PV, producción PV hoy/mes/año/total, MPPT 1/2 potencia/tensión/corriente/generación, temperatura, batería SOC/potencia, energía restante, consumo doméstico, potencia de red |
| Sensor (diagnóstico) | Errores de software, comandos AT bloqueados, contadores MQTT |
| Binary sensor | Estado en línea |
| Number | Frecuencia de comandos AT |
| Select | Modo de acceso AT |
| Update | Versión conocida de la integración |

Los nodos nuevos se detectan automáticamente en cuanto el proxy publica datos. Se adoptan como máximo 16 nodos; el nodo configurado tiene prioridad.

> **Nota sobre Number/Select:** Los dos controles envían los topics `set_at_rate_limit` y `set_acl_mode` al proxy. Para la versión upstream utilizada actualmente, no hay documentado un efecto fiable de estos comandos. Mientras el proxy no los confirme, las entidades solo sirven como valores recordados localmente y no pueden cambiar la configuración real del inversor. Un error de publicación se registra en el log y el valor no se acepta de forma optimista.

## Nota sobre entidades duplicadas

El proxy puede publicar por sí mismo mensajes de descubrimiento MQTT. Si ambos mecanismos están activos, se crean entidades duplicadas. Desactiva el descubrimiento en el proxy (establece `ha.discovery_prefix` a un valor no utilizado) o ignora las entidades MQTT creadas automáticamente en Home Assistant.

## Casos de uso

- Mostrar valores PV, batería, contador y MPPT en el panel de energía o en una vista personalizada.
- Alertar cuando un inversor deja de estar disponible o informa un error de software.
- Comparar generación diaria y total, estado de la batería y consumo doméstico.

## Ejemplo de automatización

```yaml
automation:
  - alias: "Avisar si el inversor TSUN está sin conexión"
    triggers:
      - trigger: state
        entity_id: binary_sensor.tsun_inv_1_online
        to: "off"
        for:
          minutes: 10
    actions:
      - action: persistent_notification.create
        data:
          title: "Inversor TSUN sin conexión"
          message: "El inversor TSUN no está disponible desde hace 10 minutos."
```

La ID de entidad es un ejemplo; usa la ID real de **Configuración → Dispositivos y servicios**.

## Solución de problemas

- **No aparecen entidades:** verifica los topics MQTT `tsun/#` o el inicio de sesión cloud, la planta y el acceso a la cuenta.
- **Se rechaza el acceso cloud:** usa Reconfigurar o el flujo de reautenticación.
- **Valores obsoletos:** espera el intervalo cloud o revisa el proxy MQTT y el broker.
- **Entidades duplicadas:** desactiva la detección MQTT del proxy.
- **Number/Select no cambia el inversor:** la versión upstream actual no confirma ningún efecto.

## Desinstalación

Elimina la integración en **Configuración → Dispositivos y servicios** y elimina su config entry. No se elimina automáticamente ninguna cuenta cloud, broker o dispositivo.

## Desarrollo

Las comprobaciones locales y la CI de GitHub usan las mismas herramientas fijadas (Ruff 0.17.6, MyPy 2.4.1, pytest 9.0.3, Home Assistant 2026.11.2). Home Assistant 2026.11 requiere Python ≥ 3.14.2. El `pyproject.toml` raíz contiene las reglas de Ruff, las opciones de formato y `asyncio_mode = "auto"` para `pytest-homeassistant`.

```bash
python -m pip install \
  coverage==7.17.4 \
  pytest==9.0.3 \
  pytest-asyncio==1.4.0 \
  ruff==0.17.6 \
  mypy==2.4.1 \
  homeassistant==2026.11.2 \
  pytest-homeassistant==2026.11.2 \
  probatio==0.13.0 \
  voluptuous==0.16.0
```

```bash
ruff check custom_components/tsun
ruff format --check custom_components/tsun
mypy custom_components/tsun --ignore-missing-imports --explicit-package-bases
coverage run --source=custom_components/tsun --omit=*/tests/* \
  -m pytest custom_components/tsun/tests -q --tb=short
coverage report -m
```

Los tests importan clases reales de Home Assistant y se ejecutan con `pytest-homeassistant` (2026.11.2). Deliberadamente no hay módulos falsos globales en `sys.modules`; los objetos de HA se sustituyen con `unittest.mock` cuando es necesario. `--source` se indica como ruta de archivo: como nombre de paquete, coverage importaría `custom_components.tsun` antes de empezar la medición e informaría incorrectamente un 0 %.

## ❤️ Apoyar este proyecto

<div align="center">

**Desarrollo y mantengo este proyecto en mi tiempo libre y asumo yo mismo los gastos corrientes: mi tiempo, la electricidad, las herramientas y el equipo informático.**

El patrocinio es voluntario y no da derecho a soporte, funciones ni tiempos de respuesta. Cada aportación, por pequeña que sea, ayuda. ¡Gracias! 🙏

<a href="https://github.com/sponsors/Ebenhoeh80">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Patrocinar%20en%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Patrocinar en GitHub" height="42">
</a>
<a href="https://www.paypal.com/pool/9p84qTHCFr?sr=wccr">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Donar%20con%20PayPal-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donar con PayPal" height="42">
</a>
<a href="https://buymeacoffee.com/daneben">
  <img src="https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee" height="42">
</a>

</div>

## Licencia

MIT. El proxy TSUN Gen3 en sí sigue bajo su licencia original.
