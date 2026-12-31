# Guía de uso

Los ejemplos completos y probados están en [../ejemplos/demo.ppl](../ejemplos/demo.ppl). Cada función `GD...`
de ese archivo es una receta que puede copiar.

## 1. Armar el programa

1. Cree un archivo `MIPROG.hpprgm` con su código PPL. **No** pegue la librería a mano.
2. Ponga las funciones auxiliares antes del `EXPORT` principal.
3. Llame a `QGHR();` al empezar cada análisis (borra el historial de "página atrás").
4. Desde la carpeta `GRAFLIB`:

```powershell
python tools/graflib.py add MIPROG.hpprgm -o MIPROG_listo.hpprgm
```

`-o` deja su archivo original intacto, lo que se recomienda. Sin `-o` la librería se escribe dentro del mismo
archivo; al repetir el comando los bloques anteriores se reemplazan, no se duplican.

Con `--partes ABD` se eligen las partes a mano. `python tools/graflib.py list` muestra qué función está en cada una.

## 2. Teclas en la calculadora

| Tecla | Efecto |
|---|---|
| Derecha (o casi cualquier otra) | Página siguiente |
| Izquierda o Arriba | Página anterior (hasta 9 atrás) |

El programa espera en cada pantalla. No necesita escribir `WAIT`.

## 3. Fórmulas y texto

`QGPAG(titulo, lista_de_lineas)` dibuja una línea por elemento y abre otra página si no caben.

El **primer carácter** de cada línea define el estilo:

| Prefijo | Estilo | Uso habitual |
|---|---|---|
| `#` | azul, grande | fórmula |
| `&` | azul, mediana | fórmula larga |
| `%` | negro, mediana | sustitución con números |
| `!` | rojo, grande | resultado |
| `*` | gris, mediana | nota |
| (ninguno) | negro, grande | texto |

Dentro del texto:

| Escriba | Se ve |
|---|---|
| `{a|b}` | fracción a sobre b |
| `x_i`, `x^2` | subíndice y exponente |
| `x_(ab)` | subíndice agrupado |
| `$q...` | raíz cuadrada de todo lo que sigue |
| `x$o` | x con raya encima |
| `$m $s $c $d $a $b $r $l $t $E $G` | μ σ χ δ α β ρ λ τ ε γ |
| `$S $I $F` | Σ ∫ Φ |
| `$p $n $g $e` | ± ≠ ≥ ≤ |

```ppl
QGPAG("Formulas", {"#x$o = {$S x_i|n}", "&s = $q{$S (x_i - x$o)^2|n - 1}", "!x$o = 8"});
```

Límites: las llaves `{ }` solo sirven para fracciones, así que no se puede escribir `min{a,b}`; no use `~`;
no ponga `|x|` como valor absoluto dentro de una fracción (use `abs(x)`); no anide fracciones; coloque `$q` al final.

## 4. Tablas

```ppl
QGTAB("Tabla corta", {"Fuente", "SC", "gl"}, {{"Trat", "120.5", "2"}, {"Error", "60.0", "12"}}, {"*Nota"});
QGTBL("Tabla paginada", {"k", "k^2"}, filas, 1, "25 filas");
```

* Todas las celdas son **texto**. Convierta con `QGFD(valor, decimales)`.
* `QGTAB` es para tablas cortas. El último argumento son líneas bajo la tabla (mismos prefijos).
* `QGTBL` es para tablas grandes: 11 filas por página y, si faltan columnas, repite las primeras `fx`.

## 5. Gráficos

| Quiero | Función |
|---|---|
| Región de rechazo de una prueba | `QGGRC` / `QGGRAF` |
| Intervalo de confianza | `QGIC` |
| Errores tipo I y II | `QGERR` |
| Barras de una distribución discreta | `QGBAR` |
| Dispersión con recta o curva | `QGSC2` / `QGSCA` |
| Barras con nombres | `QGBR` |
| Dos curvas | `QG2C` |
| Programación lineal de 2 variables | `QGLP` |
| Matrices de regresión | `QGMAT` |

Ejemplo de regla de decisión (cola derecha, t con 12 grados de libertad):

```ppl
st := 2.3;
cr := STUDENT_ICDF(12, 0.95);
pv := 1 - STUDENT_CDF(12, st);
QGGRC(1, 12, 0, st, -cr, cr, 1, "tc", "Regla de decision", QGHA(1, "m", "8"), pv, 0.05, st >= cr, "Hay evidencia de que la media supera 8.");
```

Los parámetros de cada función están en [API.md](API.md).

## 6. Revisar antes de instalar

```powershell
python tools/lint.py MIPROG_listo.hpprgm
```

```powershell
python tools/lint2.py MIPROG_listo.hpprgm
```

```powershell
python tools/lint3.py MIPROG_listo.hpprgm
```

Los linters no reemplazan a la calculadora: compile siempre con el botón **Compr** del editor de programas.

## 7. Problemas comunes

| Síntoma | Causa probable |
|---|---|
| "Error de sintaxis" al compilar | Más de 8 nombres en un `LOCAL`; variable llamada `i`, `sub`, `mu`, `f1`; función definida después de usarla; tildes |
| "Entrada no válida" al dibujar | Grados de libertad con decimales en χ² o F (t sí los admite) |
| La pantalla no avanza | El programa espera una tecla: pulse Derecha |
| "Página atrás" muestra algo viejo | Falta `QGHR();` al inicio del análisis |
| Se perdieron datos en `L0` o `G1`–`G9` | La librería los usa (ver abajo) |

## 8. Variables que la librería ocupa

`G0` (pantalla), `G1` a `G9` (páginas anteriores) y la lista `L0` (contador de páginas). Si su programa
guarda datos en ellas, se sobrescriben.
