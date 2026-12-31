# GRAFLIB: instrucciones para Claude

Librería de pantallas gráficas en PPL para HP Prime. Antes de escribir código con ella lea `docs/API.md`;
los ejemplos probados están en `ejemplos/demo.ppl`.

## Cómo usarla

1. Escriba el programa del usuario en PPL llamando a `QG...`. **No copie ni edite la librería dentro del programa.**
2. Insértela con `python -I tools/graflib.py add PROG.hpprgm -o PROG_listo.hpprgm` (detecta las partes solo).
3. Pase `tools/lint.py`, `lint2.py`, `lint3.py` sobre el resultado.
4. Compile en el emulador o pida al usuario que pulse **Compr**. Diga siempre qué se probó y dónde
   (simulador, emulador, calculadora física); no son equivalentes.

Para cambiar la librería, edite `src/graflib_X.txt` y vuelva a insertar en todos los programas que la usen:
cada uno guarda su propia copia.

## Reglas de PPL medidas en el emulador

* Archivos en ASCII puro. Primera línea: `#pragma mode( separator(.,;) integer(h32) )`.
* Máximo 8 nombres por línea `LOCAL` (use 6).
* Funciones auxiliares definidas antes de usarse; `EXPORT` solo en la principal.
* No sirven como nombres: `i`, `e`, `z` (como parámetro), `sub`, `mu`, `f1`, `f2`, `m1`, `m2`, `pos` y `ln` (como parámetro).
* No se puede indexar el resultado de una llamada (`SIZE(m)[1]`): asigne primero a una variable.
* `FOR ... STEP -1` no ejecuta: use `DOWNTO`.
* No se pueden crear variables globales con nombres inventados.
* `CHISQUARE_*` y `FISHER_*` no aceptan grados de libertad con decimales; `STUDENT_*` sí.
* `MOD` es operador (`a MOD b`). Un `CHOOSE` con 20 opciones dio error de sintaxis: use menús de dos niveles.
* El Terminal solo queda visible si la última acción es un `PRINT`.

## Trampas de la librería

* Usa `G1`–`G9` y `L0`. Llame a `QGHR()` al empezar cada análisis.
* El prefijo `QG` está reservado.
* Las funciones gráficas solo dibujan: estadísticos, críticos, p y decisión se calculan fuera.
* En `pplsim.py` los gráficos no se dibujan: solo registra el texto de cada página (`s.pages`) y lo que se sale
  de la pantalla (`s.over`). Requiere `scipy`.

```python
from pplsim import Sim          # ejecutar con tools/ en sys.path
s = Sim('ejemplos/GRAFDEMO.hpprgm'); s.choose = [1, 0]; s.run('GRAFDEMO'); print(ascii(s.pages), s.over)   # ascii(): la consola de Windows no imprime los simbolos griegos
```

## Cargar en el emulador sin pegar (Windows)

`python -I tools/mkbin.py PROG_listo.hpprgm stub.hpprgm salida.hpprgm NOMBRE`, donde `stub` es un programa vacío de
1152 bytes guardado por el emulador. Con el emulador cerrado, copie `salida.hpprgm` como `NOMBRE.hpprgm` a
`Documentos\HP Prime\Calculators\Prime`, ábralo, busque `NOMBRE` en el catálogo, **Editar** y **Compr**.
Use un nombre nuevo: nunca sobrescriba un programa del usuario, y borre los de prueba al terminar.
