# Referencia de funciones

Pantalla: 320×240. "Lista" es `{...}`. Los argumentos de texto admiten `""` cuando no se quiere mostrar nada.
"Página" indica que la función dibuja y espera una tecla.

## Parte A: texto, tablas y navegación

| Función | Qué hace |
|---|---|
| `QGHR()` | Reinicia el historial de páginas |
| `QGNV()` | Página: espera tecla sobre lo ya dibujado en `G0` (para dibujos propios) |
| `QGTIT(tit)` | Dibuja la barra de título |
| `QGPAG(tit, lineas)` | Página de fórmulas; se parte sola |
| `QGRD(tit, regla, lineas, rj, ha)` | Página de regla de decisión en texto. `rj` = 1 rechaza Ho; `ha` = Ha en palabras |
| `QGTAB(tit, encabezados, filas, notas)` | Página con tabla corta |
| `QGRT(x, y, txt, fuente, dibujar, color)` | Escribe una fórmula en (x,y); devuelve el x final. Con `dibujar`=0 solo mide. La fracción no se parte sola |
| `QGWS(txt, n)` | Parte un texto en una lista de líneas de hasta `n` caracteres |

Ayudas para armar texto:

| Función | Devuelve |
|---|---|
| `QGF4(x)`, `QGF6(x)` | `x` redondeado a 4 o 6 decimales |
| `QGFX(x, d)` | Exactamente `d` decimales |
| `QGNB(x, d)` | Redondeado, entre paréntesis si es negativo |
| `QGSM(textos)` | `"a + b + c"` (abrevia con `...` si son más de 14) |
| `QGLS(numeros)` | Igual, a partir de números |
| `QGSQ(numeros, c)` | `"(x - c)^2 + ..."` |
| `QGPW(numeros, k)` | `"x^k + ..."` |
| `QGCC(rj, ha)` | Frase de conclusión |

## Parte B: distribuciones y regla de decisión

`tp`: 1 = t, 2 = χ², 3 = F, 4 = Z. `g1`, `g2`: grados de libertad (0 si no aplican).

| Función | Qué hace |
|---|---|
| `QGCDF(tp, g1, g2, x)` | Probabilidad acumulada |
| `QGICDF(tp, g1, g2, p)` | Inversa |
| `QGHA(lado, izq, der)` | Texto `"Ho: izq = der  Ha: izq > der"` |
| `QGCHI()` | El texto χ² |
| `QGGRC(tp, g1, g2, st, cl, cr, lado, nom, tit, hip, pv, al, rj, concl)` | Página: curva, zona de rechazo, estadístico y conclusión |
| `QGGRAF(...)` | Igual sin `concl` |

* `st`: estadístico; `cl`, `cr`: críticos izquierdo y derecho; `nom`: nombre del estadístico.
* `lado`: 1 cola derecha, 2 cola izquierda, 3 dos colas.
* `pv`: valor p; `al`: alfa; `rj`: 1 si se rechaza Ho.
* La librería **no decide**: usted calcula `cl`, `cr`, `pv` y `rj`.

## Parte C: intervalos, errores y discretas

| Función | Qué hace |
|---|---|
| `QGIC(tp, g1, g2, cl, cr, tit, t1, t2, t3)` | Página: área central de confianza. Sin cota: `-1E10` o `1E10` |
| `QGERR(tit, m0, m1, ee, xi, xs, lado, al, beta, hip)` | Página: curvas de Ho y Ha. `ee` = error estándar; `xi`, `xs` = límites de rechazo |
| `QGBAR(tit, probs, k0, l1, l2, ko, t1, t2, t3)` | Página: barras `P(X=k0)`, `P(X=k0+1)`, ... Rojas si `k<=l1` o `k>=l2`; borde azul en `ko` |

## Parte D: gráficos generales

| Función | Qué hace |
|---|---|
| `QGSC2(tit, xs, ys, xf, yf, a0, b0, modo, marca, t1, t2, t3)` | Página: puntos (`xs`,`ys`), curva roja (`xf`,`yf`, o `{}`). `modo`: 0 puntos, 1 recta `y=a0+b0*x`, 2 puntos unidos. `marca`: `{x,y}` o `{}` |
| `QGSCA(tit, xs, ys, yf, a0, b0, modo, marca, t1, t2, t3)` | Igual, la curva usa las mismas `xs` |
| `QGBR(tit, nombres, valores, ref, t1, t2, t3)` | Página: barras. `ref` = línea roja (`1000000000` = sin línea) |
| `QGLP(tit, A, b, tipos, xo, yo, c1, c2, t1, t2, t3)` | Página: región factible. `A` matriz m×2; `tipos`: 1 ≤, 2 =, 3 ≥; (`xo`,`yo`) óptimo (lo calcula usted) |

En las páginas con curvas, si `t3` contiene `decision|conclusion` (`QGBR`, `QGBAR`), la conclusión sale aparte en azul.

## Parte E: números y tablas grandes

| Función | Qué hace |
|---|---|
| `QGFD(v, d)` | Texto con `d` decimales, sin depender del formato de la calculadora |
| `QGF7(v)`, `QGF7S(v)` | 7 decimales (`QGF7S` usa 10 si el número es menor que 0.001) |
| `QGTBL(tit, encabezados, filas, fx, nota)` | Página(s): tabla grande; `fx` columnas fijas a la izquierda |
| `QGTPR(tit, encabezados, filas)` | La misma tabla como texto en el Terminal |
| `QG2C(tit, xs, y1, y2, nombre1, nombre2)` | Página: dos curvas con cuadrícula y leyenda (`xs` creciente) |

## Parte F: matrices

`QGMAT(XX, Xy, yty, XI, beta, nombres, n, nota)`: páginas con X'X, X'Y, Y'Y, (X'X)⁻¹ y β̂.
`XX` y `XI` son matrices p×p; `Xy`, `beta` y `nombres` son listas de largo p. Todo se calcula antes de llamar.
