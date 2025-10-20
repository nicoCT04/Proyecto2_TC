"""
Módulo para implementar el algoritmo CYK (Cocke-Younger-Kasami)
con construcción de parse tree

El algoritmo CYK determina si una oración pertenece al lenguaje
generado por una gramática en CNF, y construye el árbol sintáctico.
"""

import time


class ParseTreeNode:
    """
    Nodo del árbol de parsing sintáctico
    
    Cada nodo representa:
    - Una variable (S, NP, VP, etc.) en nodos internos
    - Una palabra terminal en nodos hoja
    """
    
    def __init__(self, symbol, children=None, word=None):
        """
        Inicializa un nodo del árbol
        
        Args:
            symbol: Símbolo gramatical (S, NP, VP, V, etc.)
            children: Lista de nodos hijos (para nodos internos)
            word: Palabra terminal (para nodos hoja)
        """
        self.symbol = symbol
        self.children = children or []
        self.word = word
    
    def is_leaf(self):
        """
        Verifica si el nodo es una hoja (terminal)
        
        Returns:
            True si es hoja, False si es nodo interno
        """
        return self.word is not None
    
    def __repr__(self):
        """Representación en string del nodo"""
        if self.is_leaf():
            return f"{self.symbol}('{self.word}')"
        return f"{self.symbol}"


class CYKParser:
    """
    Parser usando el algoritmo CYK para gramáticas en CNF
    
    El algoritmo usa programación dinámica con una tabla triangular
    para determinar si una oración es válida y construir su árbol sintáctico.
    """
    
    def __init__(self, grammar):
        """
        Inicializa el parser con una gramática
        
        Args:
            grammar: Objeto Grammar en CNF
        """
        self.grammar = grammar
        self.table = None           # Tabla CYK (se crea al parsear)
        self.parse_time = 0         # Tiempo de ejecución
        self.parse_tree = None      # Árbol sintáctico construido
        
        # Pre-procesar reglas para búsqueda eficiente
        self._preprocess_rules()
    
    def _preprocess_rules(self):
        """
        Pre-procesa las reglas de la gramática para búsqueda rápida
        
        Crea dos índices:
        1. terminal_rules: mapea terminales a variables que los producen
        2. binary_rules: mapea pares (B, C) a variables A donde A → B C
        """
        # Índice: terminal → [variables que lo producen]
        # Ejemplo: 'cat' → {'N', 'NP'}
        self.terminal_rules = {}
        
        # Índice: (B, C) → [variables A donde A → B C]
        # Ejemplo: ('NP', 'VP') → {'S'}
        self.binary_rules = {}
        
        # Procesar todas las producciones
        for lhs, productions in self.grammar.productions.items():
            for prod in productions:
                if len(prod) == 1:
                    # Regla terminal: A → a
                    terminal = prod[0]
                    if terminal not in self.terminal_rules:
                        self.terminal_rules[terminal] = set()
                    self.terminal_rules[terminal].add(lhs)
                
                elif len(prod) == 2:
                    # Regla binaria: A → B C
                    key = (prod[0], prod[1])
                    if key not in self.binary_rules:
                        self.binary_rules[key] = set()
                    self.binary_rules[key].add(lhs)
    
    def parse(self, sentence):
        """
        Ejecuta el algoritmo CYK sobre una oración
        
        Args:
            sentence: String con la oración a analizar
        
        Returns:
            True si la oración es válida, False en caso contrario
        """
        start_time = time.time()
        
        # Preprocesar la oración
        words = sentence.lower().split()
        n = len(words)
        
        if n == 0:
            self.parse_time = 0
            return False
        
        # Crear tabla CYK
        # table[i][j] = {variable: [lista_de_árboles]}
        # table[i][j] contiene las variables que pueden generar words[i:j+1]
        self.table = [[{} for _ in range(n)] for _ in range(n)]
        
        # ================================================================
        # PASO 1: Llenar la diagonal (palabras individuales)
        # ================================================================
        # Para cada palabra, encontrar qué variables pueden producirla
        
        for i in range(n):
            word = words[i]
            
            # Buscar variables que producen esta palabra
            if word in self.terminal_rules:
                for non_terminal in self.terminal_rules[word]:
                    # Crear nodo hoja del árbol
                    tree_node = ParseTreeNode(non_terminal, word=word)
                    
                    # Guardar en la tabla
                    if non_terminal not in self.table[i][i]:
                        self.table[i][i][non_terminal] = []
                    self.table[i][i][non_terminal].append(tree_node)
            else:
                # Palabra no está en el vocabulario de la gramática
                end_time = time.time()
                self.parse_time = end_time - start_time
                return False
        
        # ================================================================
        # PASO 2: Llenar tabla para subcadenas de longitud creciente
        # ================================================================
        # Usar programación dinámica para combinar subcadenas
        
        for length in range(2, n + 1):  # Longitud de la subcadena
            for i in range(n - length + 1):  # Posición inicial
                j = i + length - 1  # Posición final
                
                # Probar todas las particiones posibles de [i, j]
                for k in range(i, j):
                    # Particionar en [i, k] y [k+1, j]
                    left_cell = self.table[i][k]      # Lado izquierdo
                    right_cell = self.table[k + 1][j]  # Lado derecho
                    
                    # Buscar producciones A → B C donde:
                    # - B está en left_cell
                    # - C está en right_cell
                    
                    for B in left_cell:
                        for C in right_cell:
                            # ¿Existe una regla A → B C?
                            key = (B, C)
                            if key in self.binary_rules:
                                # Sí existe, para cada variable A
                                for A in self.binary_rules[key]:
                                    # Crear todos los árboles posibles
                                    # combinando árboles de B con árboles de C
                                    for left_tree in left_cell[B]:
                                        for right_tree in right_cell[C]:
                                            # Crear nuevo nodo con estos hijos
                                            new_tree = ParseTreeNode(
                                                A, 
                                                [left_tree, right_tree]
                                            )
                                            
                                            # Guardar en la tabla
                                            if A not in self.table[i][j]:
                                                self.table[i][j][A] = []
                                            self.table[i][j][A].append(new_tree)
        
        # ================================================================
        # PASO 3: Verificar si la oración es aceptada
        # ================================================================
        end_time = time.time()
        self.parse_time = end_time - start_time
        
        # ¿El símbolo inicial está en table[0][n-1]?
        start_symbol = self.grammar.start_symbol
        
        if start_symbol in self.table[0][n - 1]:
            # Oración aceptada - guardar el primer árbol
            self.parse_tree = self.table[0][n - 1][start_symbol][0]
            return True
        else:
            # Oración rechazada
            self.parse_tree = None
            return False
    
    def get_parse_tree(self):
        """
        Obtiene el árbol sintáctico construido
        
        Returns:
            ParseTreeNode raíz del árbol, o None si no hay árbol
        """
        return self.parse_tree
    
    def get_parse_time(self):
        """
        Obtiene el tiempo de ejecución del parsing
        
        Returns:
            Tiempo en milisegundos
        """
        return self.parse_time * 1000
    
    def get_table(self):
        """
        Obtiene la tabla CYK completa
        
        Returns:
            Tabla CYK (matriz triangular)
        """
        return self.table
    
    def print_table(self, sentence):
        """
        Imprime la tabla CYK de forma legible
        
        Args:
            sentence: Oración que fue parseada
        """
        words = sentence.lower().split()
        n = len(words)
        
        print("\n" + "=" * 70)
        print("TABLA CYK")
        print("=" * 70)
        
        # Imprimir de arriba hacia abajo (por longitud de subcadena)
        for length in range(n, 0, -1):
            row_str = f"Length {length}: "
            
            for i in range(n - length + 1):
                j = i + length - 1
                cell = self.table[i][j]
                
                # Extraer solo las variables (no los árboles)
                vars_in_cell = set(cell.keys())
                
                # Formatear celda
                if vars_in_cell:
                    cell_str = "{" + ", ".join(sorted(vars_in_cell)) + "}"
                else:
                    cell_str = "∅"
                
                row_str += f"{cell_str:20}"
            
            print(row_str)
        
        # Imprimir palabras
        words_str = "Words:      "
        for word in words:
            words_str += f"{word:20}"
        print(words_str)
        
        print("=" * 70)