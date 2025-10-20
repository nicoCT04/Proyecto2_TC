"""
Módulo para convertir gramáticas CFG a Forma Normal de Chomsky (CNF)

Conversión a CNF:
1. Eliminar producciones unitarias (A -> B)
2. Convertir producciones largas (A -> B C D)
3. Convertir producciones mixtas (A -> a B)
"""

class CNFConverter:
    """Convierte una gramática CFG a su Forma Normal de Chomsky"""
    
    def __init__(self, grammar):
        """
        Inicializa el convertidor
        
        Args:
            grammar: Objeto Grammar a convertir
        """
        self.original_grammar = grammar
        self.new_var_counter = 0
    
    def convert(self):
        """
        Convierte la gramática a CNF
        
        Returns:
            Nueva gramática en CNF
        """
        from src.grammar import Grammar
        
        # Verificar si ya está en CNF
        if self.original_grammar.is_in_cnf():
            print("✓ La gramática ya está en CNF")
            print("  No se requiere conversión")
            return self._copy_grammar()
        
        print("\n" + "="*60)
        print("INICIANDO CONVERSIÓN A CNF")
        print("="*60)
        
        # Crear copia de la gramática para trabajar
        grammar = self._copy_grammar()
        
        # PASO 1: Eliminar producciones unitarias (A -> B)
        print("\n📌 Paso 1: Eliminando producciones unitarias (A -> B)...")
        grammar = self._eliminate_unit_productions(grammar)
        
        # PASO 2: Convertir producciones largas (A -> B C D)
        print("\n📌 Paso 2: Convirtiendo producciones largas (A -> B C D)...")
        grammar = self._convert_long_productions(grammar)
        
        # PASO 3: Convertir producciones mixtas (A -> a B)
        print("\n📌 Paso 3: Convirtiendo producciones mixtas (A -> a B)...")
        grammar = self._convert_mixed_productions(grammar)
        
        print("\n" + "="*60)
        print("✓ CONVERSIÓN COMPLETADA")
        print("="*60)
        
        return grammar
    
    def _copy_grammar(self):
        """
        Crea una copia profunda de la gramática
        
        Returns:
            Nueva gramática idéntica a la original
        """
        from src.grammar import Grammar
        
        new_grammar = Grammar()
        new_grammar.start_symbol = self.original_grammar.start_symbol
        new_grammar.variables = self.original_grammar.variables.copy()
        new_grammar.terminals = self.original_grammar.terminals.copy()
        
        # Copiar producciones (copia profunda)
        new_grammar.productions = {}
        for var, prods in self.original_grammar.productions.items():
            new_grammar.productions[var] = [prod.copy() for prod in prods]
        
        return new_grammar
    
    def _eliminate_unit_productions(self, grammar):
        """
        Elimina producciones unitarias (A -> B donde B es variable)
        
        Estrategia:
        - Si A -> B y B -> x, entonces añadir A -> x
        - Calcular clausura transitiva de producciones unitarias
        
        Args:
            grammar: Gramática a procesar
        
        Returns:
            Nueva gramática sin producciones unitarias
        """
        from src.grammar import Grammar
        
        # 1. Encontrar todas las producciones unitarias
        unit_pairs = {}
        
        for var in grammar.variables:
            unit_pairs[var] = set()
            
            if var in grammar.productions:
                for prod in grammar.productions[var]:
                    # ¿Es unitaria? (un símbolo Y es variable)
                    if len(prod) == 1 and prod[0] in grammar.variables:
                        unit_pairs[var].add(prod[0])
        
        # 2. Calcular clausura transitiva
        changed = True
        iterations = 0
        while changed:
            changed = False
            iterations += 1
            
            for var in grammar.variables:
                current_size = len(unit_pairs[var])
                
                # Para cada variable que var alcanza
                for target in list(unit_pairs[var]):
                    # Añadir las variables que target alcanza
                    if target in unit_pairs:
                        unit_pairs[var].update(unit_pairs[target])
                
                # ¿Cambió el tamaño?
                if len(unit_pairs[var]) > current_size:
                    changed = True
            
            # Prevenir loops infinitos
            if iterations > 100:
                print("  ⚠️  Advertencia: Muchas iteraciones en clausura transitiva")
                break
        
        # 3. Crear nueva gramática sin producciones unitarias
        new_grammar = Grammar()
        new_grammar.start_symbol = grammar.start_symbol
        new_grammar.variables = grammar.variables.copy()
        new_grammar.terminals = grammar.terminals.copy()
        new_grammar.productions = {}
        
        # Para cada variable
        for var in grammar.variables:
            new_grammar.productions[var] = []
            
            # Añadir producciones NO unitarias directas
            if var in grammar.productions:
                for prod in grammar.productions[var]:
                    # Si NO es unitaria, añadir
                    if not (len(prod) == 1 and prod[0] in grammar.variables):
                        if prod not in new_grammar.productions[var]:
                            new_grammar.productions[var].append(prod)
            
            # Añadir producciones de las variables alcanzables
            for target in unit_pairs.get(var, []):
                if target in grammar.productions:
                    for prod in grammar.productions[target]:
                        # Solo producciones NO unitarias
                        if not (len(prod) == 1 and prod[0] in grammar.variables):
                            if prod not in new_grammar.productions[var]:
                                new_grammar.productions[var].append(prod)
        
        # Estadísticas
        original_count = sum(len(grammar.productions.get(v, [])) for v in grammar.variables)
        new_count = sum(len(p) for p in new_grammar.productions.values())
        
        print(f"  Producciones antes: {original_count}")
        print(f"  Producciones después: {new_count}")
        
        return new_grammar
    
    def _convert_long_productions(self, grammar):
        """
        Convierte producciones con más de 2 símbolos
        
        Args:
            grammar: Gramática a procesar
        
        Returns:
            Nueva gramática sin producciones largas
        """
        from src.grammar import Grammar
        
        new_grammar = Grammar()
        new_grammar.start_symbol = grammar.start_symbol
        new_grammar.variables = grammar.variables.copy()
        new_grammar.terminals = grammar.terminals.copy()
        new_grammar.productions = {}
        
        long_count = 0
        
        for var in grammar.productions:
            new_grammar.productions[var] = []
            
            for prod in grammar.productions[var]:
                if len(prod) <= 2:
                    # Ya está bien, copiar
                    new_grammar.productions[var].append(prod)
                else:
                    # Producción larga: descomponerla
                    long_count += 1
                    
                    current_var = var
                    remaining = prod.copy()
                    
                    while len(remaining) > 2:
                        # Tomar primer símbolo
                        first = remaining[0]
                        rest = remaining[1:]
                        
                        # Crear nueva variable
                        new_var = self._get_new_variable()
                        new_grammar.variables.add(new_var)
                        
                        # Añadir producción: current_var -> first new_var
                        new_grammar.productions[current_var].append([first, new_var])
                        
                        # Continuar con el resto
                        current_var = new_var
                        remaining = rest
                        new_grammar.productions[new_var] = []
                    
                    # Última producción
                    new_grammar.productions[current_var].append(remaining)
        
        if long_count > 0:
            print(f"  Convertidas {long_count} producciones largas")
        else:
            print(f"  No había producciones largas")
        
        return new_grammar
    
    def _convert_mixed_productions(self, grammar):
        """
        Convierte producciones mixtas (terminales mezclados con variables)
        
        CRÍTICO: Solo reemplaza TERMINALES, no variables
        
        Args:
            grammar: Gramática a procesar
        
        Returns:
            Nueva gramática sin producciones mixtas
        """
        from src.grammar import Grammar
        
        new_grammar = Grammar()
        new_grammar.start_symbol = grammar.start_symbol
        new_grammar.variables = grammar.variables.copy()
        new_grammar.terminals = grammar.terminals.copy()
        new_grammar.productions = {}
        
        # Mapeo de terminales a nuevas variables
        terminal_vars = {}
        
        for var in grammar.productions:
            new_grammar.productions[var] = []
            
            for prod in grammar.productions[var]:
                if len(prod) == 1:
                    # A -> a (solo terminal) o A -> B (solo variable)
                    # Ambos están bien en este punto
                    new_grammar.productions[var].append(prod)
                
                elif len(prod) == 2:
                    # Contar cuántos terminales y variables hay
                    terminal_count = sum(1 for sym in prod if sym in grammar.terminals)
                    variable_count = sum(1 for sym in prod if sym in grammar.variables)
                    
                    # ¿Es producción mixta?
                    if terminal_count > 0 and variable_count > 0:
                        # SÍ es mixta: reemplazar SOLO los terminales
                        new_prod = []
                        
                        for symbol in prod:
                            if symbol in grammar.terminals:
                                # Es terminal: reemplazar con variable
                                if symbol not in terminal_vars:
                                    new_var = f"T_{symbol}"
                                    terminal_vars[symbol] = new_var
                                    new_grammar.variables.add(new_var)
                                    
                                    # Crear producción T_a -> a
                                    new_grammar.productions[new_var] = [[symbol]]
                                
                                new_prod.append(terminal_vars[symbol])
                            else:
                                # Es variable: dejar como está
                                new_prod.append(symbol)
                        
                        new_grammar.productions[var].append(new_prod)
                    
                    elif terminal_count == 2:
                        # Ambos son terminales: reemplazar ambos
                        new_prod = []
                        
                        for symbol in prod:
                            if symbol not in terminal_vars:
                                new_var = f"T_{symbol}"
                                terminal_vars[symbol] = new_var
                                new_grammar.variables.add(new_var)
                                new_grammar.productions[new_var] = [[symbol]]
                            
                            new_prod.append(terminal_vars[symbol])
                        
                        new_grammar.productions[var].append(new_prod)
                    
                    else:
                        # Ambos son variables o algún otro caso: copiar
                        new_grammar.productions[var].append(prod)
                
                else:
                    # Más de 2 símbolos (no debería pasar)
                    new_grammar.productions[var].append(prod)
        
        if terminal_vars:
            print(f"  Creadas {len(terminal_vars)} variables para terminales")
            if len(terminal_vars) <= 5:
                print(f"  Variables: {list(terminal_vars.items())}")
        else:
            print(f"  No había producciones mixtas")
        
        return new_grammar
    
    def _get_new_variable(self):
        """
        Genera un nombre único para una nueva variable
        
        Returns:
            String con nombre de variable (ej: 'X1', 'X2', ...)
        """
        self.new_var_counter += 1
        return f"X{self.new_var_counter}"