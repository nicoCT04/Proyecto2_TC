"""
Módulo para representar y cargar gramáticas libres del contexto (CFG)
"""
import os


class Grammar:
    """Representa una gramática libre del contexto"""
    
    def __init__(self):
        """Inicializa una gramática vacía"""
        self.variables = set()
        self.terminals = set()
        self.productions = {}
        self.start_symbol = None
    
    def add_production(self, left, right):
        """
        Añade una producción a la gramática
        
        Args:
            left: Lado izquierdo (variable)
            right: Lado derecho (lista de símbolos)
        """
        # Añadir la variable
        self.variables.add(left)
        
        # Inicializar producciones
        if left not in self.productions:
            self.productions[left] = []
        
        # Añadir la producción
        self.productions[left].append(right)
        
        # NO intentar identificar terminales aquí
        # Se identificarán después cuando tengamos todas las variables
    
    def _identify_terminals(self):
        """
        Identifica los terminales basándose en las producciones
        
        Un símbolo es terminal si:
        - Aparece en el lado derecho de producciones
        - NO está en el conjunto de variables
        """
        self.terminals.clear()
        
        for var, prods in self.productions.items():
            for prod in prods:
                for symbol in prod:
                    # Si NO es variable, es terminal
                    if symbol and symbol not in self.variables:
                        self.terminals.add(symbol)
    
    def set_start_symbol(self, symbol):
        """Define el símbolo inicial"""
        self.start_symbol = symbol
        self.variables.add(symbol)
    
    def is_in_cnf(self):
        """
        Verifica si la gramática está en CNF
        
        Returns:
            True si está en CNF, False en caso contrario
        """
        for var in self.productions:
            for prod in self.productions[var]:
                if len(prod) == 1:
                    # Debe ser terminal
                    if prod[0] in self.variables:
                        return False
                elif len(prod) == 2:
                    # Ambos deben ser variables
                    if prod[0] not in self.variables or prod[1] not in self.variables:
                        return False
                else:
                    # Longitud incorrecta
                    return False
        return True
    
    def __str__(self):
        """Representación en string"""
        lines = []
        lines.append(f"Símbolo inicial: {self.start_symbol}")
        lines.append(f"Variables ({len(self.variables)}): {', '.join(sorted(self.variables))}")
        lines.append(f"Terminales ({len(self.terminals)}): {', '.join(sorted(self.terminals))}")
        lines.append(f"En CNF: {'Sí ✓' if self.is_in_cnf() else 'No ✗'}")
        lines.append("\nProducciones:")
        
        for var in sorted(self.productions.keys()):
            prods_str = " | ".join([" ".join(p) for p in self.productions[var]])
            lines.append(f"  {var} -> {prods_str}")
        
        return "\n".join(lines)


def load_grammar_from_file(filename="grammar.txt"):
    """
    Carga una gramática desde un archivo de texto
    """
    if not os.path.exists(filename):
        raise FileNotFoundError(f"❌ El archivo '{filename}' no existe")
    
    grammar = Grammar()
    mode = None
    
    print(f"📖 Leyendo archivo '{filename}'...")
    
    with open(filename, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            
            if not line or line.startswith('#'):
                continue
            
            if line == "[VARIABLES]":
                mode = "variables"
                continue
            elif line == "[TERMINALS]":
                mode = "terminals"
                continue
            elif line == "[RULES]":
                mode = "rules"
                continue
            elif line == "[START_SYMBOL]":
                mode = "start"
                continue
            
            try:
                if mode == "variables":
                    # IMPORTANTE: Declarar todas las variables primero
                    for var in line.split():
                        grammar.variables.add(var)
                
                elif mode == "terminals":
                    # Declarar todos los terminales
                    for term in line.split():
                        grammar.terminals.add(term)
                
                elif mode == "rules":
                    if '->' not in line:
                        continue
                    
                    left, right = line.split('->', 1)
                    left = left.strip()
                    
                    for prod_str in right.split('|'):
                        prod = prod_str.strip().split()
                        if prod:
                            grammar.add_production(left, prod)
                
                elif mode == "start":
                    grammar.set_start_symbol(line.strip())
            
            except Exception as e:
                print(f"⚠️  Advertencia en línea {line_num}: {e}")
    
    # CRÍTICO: Identificar terminales después de cargar todo
    grammar._identify_terminals()
    
    print(f"✓ Gramática cargada: {len(grammar.variables)} variables, "
          f"{len(grammar.terminals)} terminales, "
          f"{sum(len(p) for p in grammar.productions.values())} producciones")
    
    return grammar


def create_english_grammar():
    """Crea la gramática de ejemplo del proyecto"""
    g = Grammar()
    g.set_start_symbol('S')
    
    # Declarar todas las variables primero
    g.variables = {'S', 'VP', 'PP', 'NP', 'V', 'P', 'N', 'Det'}
    
    # Producciones
    g.add_production('S', ['NP', 'VP'])
    g.add_production('VP', ['VP', 'PP'])
    g.add_production('VP', ['V', 'NP'])
    g.add_production('VP', ['cooks'])
    g.add_production('VP', ['drinks'])
    g.add_production('VP', ['eats'])
    g.add_production('VP', ['cuts'])
    g.add_production('PP', ['P', 'NP'])
    g.add_production('NP', ['Det', 'N'])
    g.add_production('NP', ['he'])
    g.add_production('NP', ['she'])
    g.add_production('V', ['cooks'])
    g.add_production('V', ['drinks'])
    g.add_production('V', ['eats'])
    g.add_production('V', ['cuts'])
    g.add_production('P', ['in'])
    g.add_production('P', ['with'])
    g.add_production('N', ['cat'])
    g.add_production('N', ['dog'])
    g.add_production('N', ['beer'])
    g.add_production('N', ['cake'])
    g.add_production('N', ['juice'])
    g.add_production('N', ['meat'])
    g.add_production('N', ['soup'])
    g.add_production('N', ['fork'])
    g.add_production('N', ['knife'])
    g.add_production('N', ['oven'])
    g.add_production('N', ['spoon'])
    g.add_production('Det', ['a'])
    g.add_production('Det', ['the'])
    
    # Identificar terminales
    g._identify_terminals()
    
    return g