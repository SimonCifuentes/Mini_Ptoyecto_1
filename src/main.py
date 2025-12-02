# src/main.py
# ============================================================
# Punto de entrada de la aplicación
# ------------------------------------------------------------
# Uso:
#   python -m src.main ejemplos/programa1.java
#   python -m src.main ejemplos/programa1.java --debug
# ============================================================

import sys
from src.lexer import AnalizadorLexico
from src.parser_ll1 import ParserLL1, ErrorSintactico



def analizar_archivo(ruta_archivo: str, mostrar_traza: bool = False) -> None:
    # Leer código fuente
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        codigo = f.read()

    print("========================================")
    print(f"ANÁLISIS DEL ARCHIVO: {ruta_archivo}")
    print("========================================\n")

    # ---------- ANÁLISIS LÉXICO ----------
    print("=== ANALIZADOR LÉXICO ===")
    scanner = AnalizadorLexico(codigo)

    try:
        lista_tokens = scanner.tokenizar()
    except ValueError as e:
        print("[ERROR LÉXICO]:", e)
        return

    for tk in lista_tokens:
        if tk.tipo == "EOF":
            break
        print(f"{tk.tipo:<8} '{tk.lexema}' (línea {tk.linea}, col {tk.columna})")

    # ---------- ANÁLISIS SINTÁCTICO ----------
    print("\n=== ANÁLISIS SINTÁCTICO ===")
    parser = ParserLL1(lista_tokens)

    try:
        parser.analizar(mostrar_traza=mostrar_traza)
        print("El programa es SINTÁCTICAMENTE VÁLIDO según la gramática LL(1).")
    except ErrorSintactico as e:
        print("[ERROR SINTÁCTICO]:", e)


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso:")
        print("  python -m src.main <archivo_fuente> [--debug]")
        sys.exit(1)

    archivo = sys.argv[1]
    debug = "--debug" in sys.argv[2:]

    analizar_archivo(archivo, mostrar_traza=debug)


if __name__ == "__main__":
    main()
