# src/lexer.py
# ============================================================
# Analizador léxico para mini-lenguaje tipo Java
# ------------------------------------------------------------
# - Reconoce: INT, READ, PRINT, ID, NUM y símbolos: + - * / % = ( ) , ;
# - Usa un AFD sencillo para el token NUM (enteros).
# ============================================================

from dataclasses import dataclass
from typing import List, Optional, Dict


@dataclass
class Token:
    tipo: str
    lexema: str
    linea: int
    columna: int

    def __repr__(self) -> str:
        return f"{self.tipo}('{self.lexema}', linea={self.linea}, col={self.columna})"


# Palabras reservadas
PALABRAS_RESERVADAS: Dict[str, str] = {
    "int": "INT",
    "read": "READ",
    "print": "PRINT",
}

# Símbolos simples
SIMBOLOS: Dict[str, str] = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "%": "PERCENT",
    "=": "EQUAL",
    "(": "LPAREN",
    ")": "RPAREN",
    ",": "COMMA",
    ";": "SEMI",
}


class AnalizadorLexico:
    """
    Analizador léxico con:
      - Manejo de espacios en blanco y comentarios tipo // ...
      - Tokens: INT, READ, PRINT, ID, NUM, símbolos, EOF
      - AFD para NUM (secuencia de dígitos 0-9)+
    """

    def __init__(self, codigo_fuente: str) -> None:
        self.texto = codigo_fuente
        self.posicion = 0
        self.linea = 1
        self.columna = 1

    # --------------- Utilidades básicas ---------------------

    def _caracter_actual(self) -> Optional[str]:
        if self.posicion >= len(self.texto):
            return None
        return self.texto[self.posicion]

    def _avanzar(self) -> Optional[str]:
        ch = self._caracter_actual()
        if ch is None:
            return None
        self.posicion += 1
        if ch == "\n":
            self.linea += 1
            self.columna = 1
        else:
            self.columna += 1
        return ch

    def _omitir_espacios_y_comentarios(self) -> None:
        while True:
            ch = self._caracter_actual()
            if ch is None:
                return

            # Espacios en blanco
            if ch.isspace():
                self._avanzar()
                continue

            # Comentarios tipo //
            if ch == "/" and self.posicion + 1 < len(self.texto) and self.texto[self.posicion + 1] == "/":
                # Consumir hasta fin de línea
                while self._caracter_actual() not in (None, "\n"):
                    self._avanzar()
                continue

            break

    # --------------- Lectura de tokens ----------------------

    def _leer_identificador_o_reservada(self) -> Token:
        linea_ini = self.linea
        col_ini = self.columna
        lexema = ""

        ch = self._caracter_actual()
        while ch is not None and (ch.isalpha() or ch.isdigit() or ch == "_"):
            lexema += self._avanzar()
            ch = self._caracter_actual()

        tipo = PALABRAS_RESERVADAS.get(lexema, "ID")
        return Token(tipo, lexema, linea_ini, col_ini)

    def _leer_numero(self) -> Token:
        """
        AFD para números enteros:
          - q0 (inicio) -> q1 al leer un dígito
          - q1 -> q1 mientras haya dígitos
        """
        linea_ini = self.linea
        col_ini = self.columna
        lexema = ""

        ch = self._caracter_actual()
        if ch is None or not ch.isdigit():
            raise ValueError(
                f"Error léxico en línea {self.linea}, col {self.columna}: se esperaba dígito para NUM."
            )

        # q0 -> q1, y se mantiene mientras haya dígitos
        while ch is not None and ch.isdigit():
            lexema += self._avanzar()
            ch = self._caracter_actual()

        return Token("NUM", lexema, linea_ini, col_ini)

    def siguiente_token(self) -> Token:
        self._omitir_espacios_y_comentarios()
        ch = self._caracter_actual()

        if ch is None:
            return Token("EOF", "", self.linea, self.columna)

        # Identificador o palabra reservada
        if ch.isalpha() or ch == "_":
            return self._leer_identificador_o_reservada()

        # Número
        if ch.isdigit():
            return self._leer_numero()

        # Símbolo simple
        if ch in SIMBOLOS:
            linea_ini = self.linea
            col_ini = self.columna
            lexema = self._avanzar()
            tipo = SIMBOLOS[lexema]
            return Token(tipo, lexema, linea_ini, col_ini)

        # Cualquier otro carácter es error
        raise ValueError(
            f"Error léxico: carácter inesperado '{ch}' en línea {self.linea}, col {self.columna}"
        )

    def tokenizar(self) -> List[Token]:
        tokens: List[Token] = []
        while True:
            token = self.siguiente_token()
            tokens.append(token)
            if token.tipo == "EOF":
                break
        return tokens
