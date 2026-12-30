# Game Dev Skills

Colección de skills para agentes que desarrollan y depuran videojuegos. Cada carpeta contiene las instrucciones, las referencias y las herramientas de una skill independiente.

[English](README.md) · [Cómo contribuir](CONTRIBUTING.md)

## Catálogo

| Skill | Cuándo usarla | Recursos |
| --- | --- | --- |
| [hand-anatomy](docs/hand-anatomy/README.es.md) | Corregir manos invertidas, dedos deformados, giros de muñeca y agarres que se deslizan en primera o tercera persona | [Instrucciones](skills/hand-anatomy/SKILL.md) · [Guía visual](skills/hand-anatomy/references/landmarks.svg) · [Validador](skills/hand-anatomy/scripts/check_hand.py) |

## Instalación

Para instalar una skill en el proyecto actual con Codex, indica su nombre.

```sh
npx skills add words-with-agents/game-dev-skills --skill hand-anatomy -a codex
```

Añade `-g` si la quieres utilizar en todos tus proyectos. Para otros agentes, omite `-a codex` y elige el cliente. También puedes copiar una carpeta completa de [skills](skills) al directorio de skills del agente.

## Ejemplo

> Usa $hand-anatomy para averiguar por qué la mano de apoyo se gira al levantar una caja. Compara la cámara del jugador con una vista lateral. Conserva el esqueleto y comprueba la animación al soltar la caja.

![Palma y dorso de las manos izquierda y derecha](skills/hand-anatomy/references/sides.svg)

Hand Anatomy incluye un exportador para Blender, un adaptador de JavaScript y [notas de integración](skills/hand-anatomy/references/coordinate-systems.md) para s&box, Unity, Unreal, Godot, Three.js y Blender. El [ejemplo guiado](docs/hand-anatomy/README.es.md) reproduce un giro de 180° sin abrir un motor de juego.

## Comprobar la colección

Desde la raíz del repositorio, con Python 3.10 o posterior:

```sh
python scripts/check_repo.py
```

El comando comprueba la estructura, los enlaces locales, los archivos JSON y SVG y las pruebas de Python de cada skill. Las guías individuales explican cómo ejecutar las pruebas de integración opcionales.
