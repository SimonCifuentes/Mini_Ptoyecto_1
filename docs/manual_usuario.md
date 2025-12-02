# Manual de Usuario – Analizador LL(1) para Mini-Lenguaje Tipo Java

## 1. Descripción General

Esta herramienta permite analizar programas escritos en un mini-lenguaje similar a Java, que incluye:

- Declaración de variables enteras (`int a, b, c;`).
- Lectura de datos (`read(a);`).
- Asignaciones con expresiones aritméticas (`c = a + b * 2 % 3;`).
- Impresión de resultados (`print(c);`).

El sistema realiza:

1. **Análisis léxico**: convierte el código fuente en una secuencia de tokens.
2. **Análisis sintáctico LL(1)**: verifica si la secuencia de tokens es válida de acuerdo con la gramática propuesta.

---

## 2. Requisitos del Sistema

- Python **3.10 o superior** instalado.
- Sistema operativo: Windows, Linux o macOS.
- Opcional: Visual Studio Code u otro editor de texto.

No se requieren librerías externas.

---

## 3. Estructura del Proyecto

```text
proyecto1-info1148/
├─ src/
│  ├─ lexer.py          # Analizador léxico
│  ├─ parser_ll1.py     # Parser LL(1) por tabla y pila
│  └─ main.py           # Punto de entrada
├─ ejemplos/
│  ├─ programa1.java    # Programa correcto
│  └─ programa_error.java # Programa con error sintáctico
├─ doc/
│  └─ manual_usuario.md # Este manual
├─ README.md
└─ requirements.txt
