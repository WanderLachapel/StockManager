# StockManager

Sistema de control de inventario - Proyecto final de Programación III.

## Autor

- Wander Lachapel
- Instituto Tecnológico de Las Américas (ITLA)
- Asignatura: Programación III
- Versión: 1.0

## Descripción

StockManager es una aplicación web que desarrollé para facilitar el control de productos dentro de un inventario. El sistema permite registrar productos, controlar las cantidades disponibles y consultar el valor total del inventario.

## Funcionalidades

- Registrar productos.
- Listar productos registrados.
- Buscar productos por nombre.
- Modificar productos.
- Eliminar productos.
- Registrar entradas de inventario.
- Registrar salidas de inventario.
- Consultar productos con bajo stock.
- Validar los datos ingresados.
- Consultar el valor total del inventario.

## Tecnologías utilizadas

- Python
- Flask
- SQLite
- HTML
- CSS
- Pytest
- Git y GitHub
- Jira

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/WanderLachapel/StockManager.git
```

2. Entrar a la carpeta del proyecto:

```bash
cd StockManager
```

3. Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

4. Ejecutar la aplicación:

```bash
python app.py
```

5. Abrir la siguiente dirección en el navegador:

http://127.0.0.1:5000

La base de datos se crea automáticamente al iniciar la aplicación.

## Pruebas automatizadas

Para ejecutar las pruebas del sistema:

```bash
python -m pytest -v
```

El proyecto cuenta con diez pruebas automatizadas que verifican las funcionalidades principales del sistema.

Las diez pruebas fueron aprobadas en las ramas dev, qa y main.

## Control de versiones

Para el desarrollo del proyecto utilicé tres ramas:

- dev: desarrollo de las funcionalidades.
- qa: integración y pruebas del sistema.
- main: versión final del proyecto.

## Gestión del proyecto

Utilicé Jira para organizar el desarrollo mediante Scrum.

El proyecto cuenta con diez historias de usuario, con un total de 25 puntos de historia, completadas durante el sprint.

## Estado del proyecto

- 10 historias de usuario completadas.
- 25 puntos de historia completados.
- 10 pruebas automatizadas aprobadas.
- Integración de las ramas dev, qa y main completada.
- Versión 1.0 preparada.