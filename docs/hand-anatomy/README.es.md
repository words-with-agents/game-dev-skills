[Game Dev Skills](../../README.es.md)

# Hand Anatomy

Una skill para que los agentes de programación detecten manos invertidas, articulaciones que se doblan en sentido contrario y agarres que se deslizan. Funciona con capturas 3D de tu propio personaje. Las instrucciones para agentes están en inglés y puedes pedirle al agente que trabaje en español.

[English](README.md) · [Instrucciones](../../skills/hand-anatomy/SKILL.md) · [Formato de captura](../../skills/hand-anatomy/references/capture.md) · [Motores](../../skills/hand-anatomy/references/coordinate-systems.md)

![Vista de la palma y el dorso de las dos manos](../../skills/hand-anatomy/references/sides.svg)

## Instalación

Con Node.js instalado, ejecuta este comando desde la carpeta del juego.

```sh
npx skills add words-with-agents/game-dev-skills --skill hand-anatomy
```

Si el instalador te pide que elijas un agente, selecciona el que uses en el proyecto. Añade `-g` para instalar la skill en todos tus proyectos.

También puedes copiar la [carpeta completa de hand-anatomy](../../skills/hand-anatomy) al directorio de skills de tu agente.

## Ejemplo para un juego en primera persona

> Usa la skill hand-anatomy para corregir la mano izquierda al levantar una caja. Busca el primer fotograma que falla, comprueba los ejes locales de los huesos y mide la posición de la palma respecto al agarre. Repite la acción en primera persona y desde una cámara lateral. Compara los resultados y dime qué ha quedado sin comprobar.

El agente puede revisar código, poses y capturas. Para hacer las comprobaciones matemáticas necesita datos de tu modelo. El validador funciona con Python 3.10 o posterior sin instalar dependencias.

## Probar el detector

Desde la raíz del repositorio:

```sh
cd skills/hand-anatomy
python scripts/check_hand.py assets/examples/left.json --strict
python scripts/check_hand.py assets/examples/flipped.json --frame 1 --svg fallo.svg
```

La primera prueba pasa. La segunda devuelve el código 1 a propósito. La mano sigue siendo derecha y conserva la longitud de los huesos, pero en el segundo fotograma ha girado 180° respecto al agarre. La línea discontinua del centro apunta en sentido contrario al objetivo.

![Proyecciones calculadas de la mano girada](flipped.svg)

Con `--json` obtendrás las mediciones, los fallos por fotograma y una propuesta de giro y desplazamiento cuando haya suficiente información. El programa no modifica el personaje.

## Adaptar a tu personaje

- Exporta los [21 puntos de cada mano](../../skills/hand-anatomy/references/landmarks.svg) en reposo y durante la animación. Hay un exportador para Blender, un adaptador de JavaScript y notas para s&box, Unity, Unreal, Godot y Three.js.
- Añade una dirección de palma independiente para comprobar el lado. Para medir el agarre, proporciona la orientación esperada y puntos de contacto reales sobre la piel y el objeto.
- Revisa los [límites ajustables](../../skills/hand-anatomy/references/joint-limits.md) y la [lámina de agarres](../../skills/hand-anatomy/references/grips.svg). Comprueba la malla desde varios ángulos. El estado `partial` indica que faltan datos. Usa `--strict` si quieres que esa situación interrumpa una prueba automatizada.

Los umbrales son orientativos para videojuegos. Una imagen aislada no determina todos los ejes 3D. Las manos con otro número de dedos requieren adaptar el esquema o hacer una revisión visual.
