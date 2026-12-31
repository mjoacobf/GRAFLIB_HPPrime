# GRAFLIB: pantallas gráficas para programas de HP Prime (PPL)

Librería para que un programa de la HP Prime muestre fórmulas, tablas y gráficos en la pantalla de 320×240,
con navegación hacia adelante y hacia atrás.

![Las 15 pantallas del programa de ejemplo](docs/pantallas.png)

## Qué incluye

| Parte | Para qué sirve | Necesita |
|---|---|---|
| A | Fórmulas con fracciones, raíces y letras griegas; tablas; navegación | — |
| B | Curvas t, χ², F y Z con la regla de decisión | A |
| C | Intervalo de confianza, errores tipo I y II, barras de una distribución discreta | A, B |
| D | Dispersión, series, curvas, barras, región factible de programación lineal | A |
| E | Números con decimales fijos, tablas grandes paginadas, dos curvas | A |
| F | Matrices entre corchetes (regresión) | A |

No hay que elegir las partes a mano: la herramienta lee su programa y agrega solo las necesarias.

## Inicio rápido

PPL no permite "importar" un archivo, así que la librería se **copia dentro** de su programa.

1. Escriba su programa llamando a las funciones `QG...`:

   ```ppl
   #pragma mode( separator(.,;) integer(h32) )

   EXPORT HOLA()
   BEGIN
     QGHR();
     QGPAG("Mi primera pantalla", {"#x$o = {$S x_i|n}", "!x$o = 8"});
   END;
   ```

2. Guárdelo como `HOLA.hpprgm` (texto **sin tildes ni ñ**) y ejecute desde la carpeta `GRAFLIB`:

```powershell
python tools/graflib.py add HOLA.hpprgm -o HOLA_listo.hpprgm
```

3. Arrastre `HOLA_listo.hpprgm` a **Programas** en el Connectivity Kit.

Si no quiere programar nada y solo ver cómo se ve, instale `ejemplos/GRAFDEMO.hpprgm`.

## Contenido

| Ruta | Qué es |
|---|---|
| [docs/GUIA_DE_USO.md](docs/GUIA_DE_USO.md) | Paso a paso, con un ejemplo de cada pantalla |
| [docs/API.md](docs/API.md) | Todas las funciones públicas y sus parámetros |
| [CLAUDE.md](CLAUDE.md) | Instrucciones para Claude cuando use la librería en otro proyecto |
| `src/` | Código de cada parte |
| `tools/` | `graflib.py` (insertar), `lint*.py` (revisar), `pplsim.py` (simular), `mkbin.py` (cargar en el emulador) |
| `ejemplos/` | `demo.ppl` (fuente sin librería) y `GRAFDEMO.hpprgm` (listo para instalar) |

## Llevarla a otro proyecto

Copie la carpeta `GRAFLIB` completa. No depende de nada más del repositorio. Solo se necesita Python 3
(`pplsim.py` además requiere `scipy`).

## Estado de las pruebas

`GRAFDEMO.hpprgm` compila en el emulador HP Prime ("No hay errores") y sus 15 pantallas se vieron allí.
**No se ha probado en una calculadora física.**
