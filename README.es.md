# Game Dev Skills

Skills reutilizables para desarrollar y depurar videojuegos con agentes de IA. Cada skill incluye sus propias instrucciones, herramientas y referencias. Puedes usarlas con cualquier agente compatible con el formato [Agent Skills](https://agentskills.io/).

[English](README.md) · [Cómo contribuir](CONTRIBUTING.md)

## Catálogo

| Skill | Cuándo usarla | Recursos |
| --- | --- | --- |
| [hand-anatomy](docs/hand-anatomy/README.es.md) | Corregir manos invertidas, dedos deformados, giros de muñeca y agarres que se deslizan en primera o tercera persona | [Instrucciones](skills/hand-anatomy/SKILL.md) · [Guía visual](skills/hand-anatomy/references/landmarks.svg) · [Validador](skills/hand-anatomy/scripts/check_hand.py) |

## Instalación

Con Node.js instalado, ejecuta este comando desde la carpeta del juego.

```sh
npx skills add words-with-agents/game-dev-skills
```

Sigue las indicaciones del instalador para elegir las skills y los agentes. Para instalar solo Hand Anatomy, añade `--skill hand-anatomy`. Añade `-g` para usar las skills en todos tus proyectos.

**Instalación manual.** Copia la carpeta completa de cada skill de [skills](skills) al directorio de skills de tu agente. Si tu agente no reconoce el formato, pídele que lea el archivo `SKILL.md` de la carpeta que corresponda.

## Ejemplo

> Usa la skill hand-anatomy para averiguar por qué la mano de apoyo se gira al levantar una caja. Compara la cámara del jugador con una vista lateral. Conserva el esqueleto y comprueba la animación al soltar la caja.

![Palma y dorso de las manos izquierda y derecha](skills/hand-anatomy/references/sides.svg)

Hand Anatomy incluye un exportador para Blender, un adaptador de JavaScript y [notas de integración](skills/hand-anatomy/references/coordinate-systems.md) para s&box, Unity, Unreal, Godot, Three.js y Blender. El [ejemplo guiado](docs/hand-anatomy/README.es.md) reproduce un giro de 180° sin abrir un motor de juego.

## Comprobar la colección

Desde la raíz del repositorio, con Python 3.10 o posterior:

```sh
python scripts/check_repo.py
```

El comando comprueba la estructura, los enlaces locales, los archivos JSON y SVG y las pruebas de Python de cada skill. Las guías individuales explican cómo ejecutar las pruebas de integración opcionales.
