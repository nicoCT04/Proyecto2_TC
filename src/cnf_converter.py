"""
Módulo para convertir gramáticas a Forma Normal de Chomsky (CNF)
"""

# Usar import relativo para que funcione cuando se importa como paquete (ej. from src.cnf_converter import ...)
from .grammar import Grammar

class CNFConverter:
   """Convierte una CFG a Forma Normal de Chomsky"""
   
   def __init__(self, grammar):
      self.grammar = grammar
      self.new_var_counter = 0
   
   def convert(self):
      """Convierte la gramática a CNF siguiendo los pasos del algoritmo"""
      print("Iniciando conversión a CNF...")
      
      # Paso 0: Agregar nuevo símbolo inicial
      self._add_new_start()
      
      # Paso 1: Eliminar producciones épsilon
      self._eliminate_epsilon()
      
      # Paso 2: Eliminar producciones unitarias
      self._eliminate_unit_productions()
      
      # Paso 3: Convertir terminales en producciones largas
      self._convert_terminals()
      
      # Paso 4: Dividir producciones largas
      self._break_long_productions()
      
      print("Conversión a CNF completada\n")
      return self.grammar
   
   def _add_new_start(self):
      """Paso 0: Añadir nuevo símbolo inicial S0 -> S"""
      old_start = self.grammar.start_symbol
      new_start = 'S0'
      
      self.grammar.set_start_symbol(new_start)
      self.grammar.add_production(new_start, [old_start])
   
   def _eliminate_epsilon(self):
      """Paso 1: Eliminar producciones épsilon"""
      # Encontrar variables anulables
      nullable = self._find_nullable()
      
      # Nueva lista de producciones
      new_productions = {}
      
      for var in self.grammar.productions:
         new_productions[var] = []
         
         for prod in self.grammar.productions[var]:
               # No añadir producciones epsilon directas
               if prod == [''] or prod == []:
                  continue
               
               # Generar todas las combinaciones sin variables anulables
               combinations = self._generate_combinations(prod, nullable)
               for combo in combinations:
                  if combo and combo not in new_productions[var]:
                     new_productions[var].append(combo)
      
      self.grammar.productions = new_productions
   
   def _find_nullable(self):
      """Encuentra variables anulables (que derivan épsilon)"""
      nullable = set()
      
      # Variables con producción épsilon directa
      for var in self.grammar.productions:
         for prod in self.grammar.productions[var]:
               if not prod or prod == ['']:
                  nullable.add(var)
      
      # Iteración hasta punto fijo
      changed = True
      while changed:
         changed = False
         for var in self.grammar.productions:
               if var not in nullable:
                  for prod in self.grammar.productions[var]:
                     if all(symbol in nullable for symbol in prod if symbol):
                           nullable.add(var)
                           changed = True
      
      return nullable
   
   def _generate_combinations(self, prod, nullable):
      """Genera combinaciones eliminando variables anulables"""
      if not prod:
         return [[]]
      
      combinations = [[]]
      
      for symbol in prod:
         new_combinations = []
         for combo in combinations:
               # Siempre incluir el símbolo
               new_combinations.append(combo + [symbol])
               # Si es anulable, también sin el símbolo
               if symbol in nullable:
                  new_combinations.append(combo)
         combinations = new_combinations
      
      # Filtrar combinación vacía si no es la original
      return [c for c in combinations if c]
   
   def _eliminate_unit_productions(self):
      """Paso 2: Eliminar producciones unitarias A -> B"""
      # Encontrar pares (A, B) donde A =>* B por producciones unitarias
      unit_pairs = self._find_unit_pairs()
      
      new_productions = {}
      
      for var in self.grammar.productions:
         new_productions[var] = []
         
         # Añadir producciones no-unitarias de var
         for prod in self.grammar.productions[var]:
               if len(prod) != 1 or not prod[0].isupper():
                  if prod not in new_productions[var]:
                     new_productions[var].append(prod)
         
         # Para cada B alcanzable desde var, añadir producciones no-unitarias de B
         for other_var in unit_pairs.get(var, set()):
               for prod in self.grammar.productions.get(other_var, []):
                  if len(prod) != 1 or not prod[0].isupper():
                     if prod not in new_productions[var]:
                           new_productions[var].append(prod)
      
      self.grammar.productions = new_productions
   
   def _find_unit_pairs(self):
      """Encuentra pares (A, B) donde A =>* B por producciones unitarias"""
      pairs = {}
      
      # Base: (A, A) para toda variable
      for var in self.grammar.productions:
         pairs[var] = {var}
      
      # Inducción
      changed = True
      while changed:
         changed = False
         for var in self.grammar.productions:
               for prod in self.grammar.productions[var]:
                  # Si es producción unitaria A -> B
                  if len(prod) == 1 and prod[0].isupper():
                     target = prod[0]
                     # Añadir todas las variables alcanzables desde target
                     if target in pairs:
                           old_size = len(pairs[var])
                           pairs[var].update(pairs[target])
                           if len(pairs[var]) > old_size:
                              changed = True
      
      return pairs
   
   def _convert_terminals(self):
      """Paso 3: Reemplazar terminales en producciones largas"""
      terminal_vars = {}  # {terminal: variable}
      
      new_productions = {}
      
      for var in self.grammar.productions:
         new_productions[var] = []
         
         for prod in self.grammar.productions[var]:
               if len(prod) == 1:
                  # Producción A -> a (terminal): dejar como está
                  new_productions[var].append(prod)
               else:
                  # Producción larga: reemplazar terminales
                  new_prod = []
                  for symbol in prod:
                     if symbol.isupper():
                           new_prod.append(symbol)
                     else:
                           # Terminal: crear variable si no existe
                           if symbol not in terminal_vars:
                              new_var = f'T_{symbol}'
                              terminal_vars[symbol] = new_var
                              self.grammar.variables.add(new_var)
                              new_productions[new_var] = [[symbol]]
                           new_prod.append(terminal_vars[symbol])
                  new_productions[var].append(new_prod)
      
      self.grammar.productions = new_productions
   
   def _break_long_productions(self):
      """Paso 4: Dividir producciones de longitud > 2"""
      new_productions = {}
      
      for var in self.grammar.productions:
         new_productions[var] = []
         
         for prod in self.grammar.productions[var]:
               if len(prod) <= 2:
                  new_productions[var].append(prod)
               else:
                  # Dividir: A -> B1B2B3...Bk se convierte en
                  # A -> B1X1, X1 -> B2X2, ..., Xk-2 -> Bk-1Bk
                  current_left = var
                  
                  for i in range(len(prod) - 2):
                     new_var = self._get_new_var()
                     self.grammar.variables.add(new_var)
                     
                     new_productions[current_left].append([prod[i], new_var])
                     
                     if new_var not in new_productions:
                           new_productions[new_var] = []
                     
                     current_left = new_var
                  
                  # Última producción
                  new_productions[current_left].append([prod[-2], prod[-1]])
      
      self.grammar.productions = new_productions
   
   def _get_new_var(self):
      """Genera una nueva variable única"""
      self.new_var_counter += 1
      return f'X{self.new_var_counter}'