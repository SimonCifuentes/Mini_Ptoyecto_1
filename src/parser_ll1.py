# src/parser_ll1.py
# ============================================================
# Parser LL(1) por tabla y pila para el mini-lenguaje
# ------------------------------------------------------------
# Gramática:
#   Prog      -> DeclList StmtList
#   DeclList  -> INT IdList ; DeclList | ε
#   IdList    -> ID IdListP
#   IdListP   -> , ID IdListP | ε
#   StmtList  -> Stmt StmtList | ε
#   Stmt      -> Assign ; | Read ; | Print ;
#   Assign    -> ID = Expr
#   Read      -> READ ( ID )
#   Print     -> PRINT ( Expr )
#   Expr      -> Term ExprP
#   ExprP     -> + Term ExprP | - Term ExprP | ε
#   Term      -> Factor TermP
#   TermP     -> * Factor TermP | / Factor TermP | % Factor TermP | ε
#   Factor    -> ( Expr ) | ID | NUM
# ============================================================

from typing import Dict, List, Tuple
from src.lexer import Token


# Conjunto de no terminales
NO_TERMINALES = {
    "Prog",
    "DeclList",
    "IdList",
    "IdListP",
    "StmtList",
    "Stmt",
    "Assign",
    "Read",
    "Print",
    "Expr",
    "ExprP",
    "Term",
    "TermP",
    "Factor",
}

# Tabla LL(1): (no_terminal, lookahead) -> producción (lista de símbolos)
TABLA_LL1: Dict[Tuple[str, str], List[str]] = {}


def _agregar_entrada(no_terminal: str, lookaheads: List[str], produccion: List[str]) -> None:
    """
    Registra en la tabla LL(1) la producción:
      no_terminal -> produccion
    para todos los símbolos lookahead indicados.
    """
    for la in lookaheads:
        TABLA_LL1[(no_terminal, la)] = produccion


# ------------------------------------------------------------
# Construcción de la tabla LL(1)
# ------------------------------------------------------------

# Prog → DeclList StmtList
_agregar_entrada("Prog", ["INT", "ID", "READ", "PRINT", "EOF_SYMBOL"], ["DeclList", "StmtList"])

# DeclList → INT IdList ; DeclList | ε
_agregar_entrada("DeclList", ["INT"], ["INT", "IdList", "SEMI", "DeclList"])
_agregar_entrada("DeclList", ["ID", "READ", "PRINT", "EOF_SYMBOL"], [])  # ε

# IdList → ID IdListP
_agregar_entrada("IdList", ["ID"], ["ID", "IdListP"])

# IdListP → , ID IdListP | ε
_agregar_entrada("IdListP", ["COMMA"], ["COMMA", "ID", "IdListP"])
_agregar_entrada("IdListP", ["SEMI"], [])  # ε

# StmtList → Stmt StmtList | ε
_agregar_entrada("StmtList", ["ID", "READ", "PRINT"], ["Stmt", "StmtList"])
_agregar_entrada("StmtList", ["EOF_SYMBOL"], [])  # ε

# Stmt → Assign ; | Read ; | Print ;
_agregar_entrada("Stmt", ["ID"], ["Assign", "SEMI"])
_agregar_entrada("Stmt", ["READ"], ["Read", "SEMI"])
_agregar_entrada("Stmt", ["PRINT"], ["Print", "SEMI"])

# Assign → ID = Expr
_agregar_entrada("Assign", ["ID"], ["ID", "EQUAL", "Expr"])

# Read → READ ( ID )
_agregar_entrada("Read", ["READ"], ["READ", "LPAREN", "ID", "RPAREN"])

# Print → PRINT ( Expr )
_agregar_entrada("Print", ["PRINT"], ["PRINT", "LPAREN", "Expr", "RPAREN"])

# Expr → Term ExprP
_agregar_entrada("Expr", ["LPAREN", "ID", "NUM"], ["Term", "ExprP"])

# ExprP → + Term ExprP | - Term ExprP | ε
_agregar_entrada("ExprP", ["PLUS"], ["PLUS", "Term", "ExprP"])
_agregar_entrada("ExprP", ["MINUS"], ["MINUS", "Term", "ExprP"])
_agregar_entrada("ExprP", ["RPAREN", "SEMI"], [])  # ε

# Term → Factor TermP
_agregar_entrada("Term", ["LPAREN", "ID", "NUM"], ["Factor", "TermP"])

# TermP → * Factor TermP | / Factor TermP | % Factor TermP | ε
_agregar_entrada("TermP", ["STAR"], ["STAR", "Factor", "TermP"])
_agregar_entrada("TermP", ["SLASH"], ["SLASH", "Factor", "TermP"])
_agregar_entrada("TermP", ["PERCENT"], ["PERCENT", "Factor", "TermP"])
_agregar_entrada("TermP", ["PLUS", "MINUS", "RPAREN", "SEMI"], [])  # ε

# Factor → ( Expr ) | ID | NUM
_agregar_entrada("Factor", ["LPAREN"], ["LPAREN", "Expr", "RPAREN"])
_agregar_entrada("Factor", ["ID"], ["ID"])
_agregar_entrada("Factor", ["NUM"], ["NUM"])


class ErrorSintactico(Exception):
    """Excepción para errores de análisis sintáctico."""
    pass


class ParserLL1:
    """
    Parser LL(1) por tabla y pila.
      - Pila inicial: [$, Prog]
      - Lookahead: tipo de token actual (con EOF mapeado a EOF_SYMBOL)
    """

    def __init__(self, lista_tokens: List[Token]) -> None:
        self.tokens = lista_tokens
        self.indice = 0  # posición del token actual

    # ---------------- Utilidades internas -------------------

    def _token_actual(self) -> Token:
        return self.tokens[self.indice]

    def _tipo_actual(self) -> str:
        tok = self._token_actual()
        if tok.tipo == "EOF":
            return "EOF_SYMBOL"
        return tok.tipo

    # --------------------- Análisis -------------------------

    def analizar(self, mostrar_traza: bool = False) -> None:
        """
        Realiza el análisis sintáctico.
        Lanza ErrorSintactico si encuentra un error.
        """
        pila: List[str] = ["EOF_SYMBOL", "Prog"]

        while pila:
            tope = pila.pop()
            lookahead = self._tipo_actual()
            token = self._token_actual()

            if mostrar_traza:
                print(f"[DEBUG] Pila: {pila + [tope]} | Lookahead: {lookahead} ('{token.lexema}')")

            # Caso: terminal (incluye EOF_SYMBOL)
            if tope not in NO_TERMINALES:
                if tope == lookahead:
                    # Coinciden: se consume el token
                    self.indice += 1
                    continue
                else:
                    raise ErrorSintactico(
                        f"Error sintáctico en línea {token.linea}: "
                        f"se esperaba '{tope}' y se encontró '{lookahead}' "
                        f"(lexema '{token.lexema}')."
                    )

            # Caso: no terminal → usar tabla LL(1)
            clave = (tope, lookahead)
            produccion = TABLA_LL1.get(clave)

            if produccion is None:
                raise ErrorSintactico(
                    f"Error sintáctico en línea {token.linea}: "
                    f"no hay producción para ({tope}, {lookahead}) con lexema '{token.lexema}'."
                )

            # Producción ε → lista vacía: no apilamos nada
            if not produccion:
                continue

            # Como la pila es LIFO, se apila al revés
            for simbolo in reversed(produccion):
                pila.append(simbolo)

        # -----------------------------
        # Chequeo final opcional:
        # Si quedaron tokens sin consumir (antes del EOF), avisar.
        # El último token debe ser EOF, por lo que el índice máximo útil es len(tokens) - 1.
        # Si terminamos con self.indice < len(tokens) - 1 => hay basura extra.
        # -----------------------------
        if self.indice < len(self.tokens) - 1:
            tok = self.tokens[self.indice]
            raise ErrorSintactico(
                "Error sintáctico: quedan tokens extra al final, comenzando en "
                f"'{tok.lexema}' (línea {tok.linea}, col {tok.columna})."
            )
        # Si llegamos aquí, el análisis fue exitoso.
