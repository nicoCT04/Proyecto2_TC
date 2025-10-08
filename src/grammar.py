"""
Módulo para representar gramáticas libres del contexto (CFG)
"""

class Grammar:
   """Representa una gramática libre del contexto"""
   
   def __init__(self):
      self.variables = set()
      self.terminals = set()
      self.productions = {}  # {variable: [lista de producciones]}
      self.start_symbol = None
   
   def add_production(self, left, right):
      """Añade una producción A -> alpha"""
      self.variables.add(left)
      
      if left not in self.productions:
         self.productions[left] = []
      
      self.productions[left].append(right)
      
      # Identificar terminales en el lado derecho
      for symbol in right:
         if symbol and not symbol.isupper():
               self.terminals.add(symbol)
   
   def set_start_symbol(self, symbol):
      """Define el símbolo inicial"""
      self.start_symbol = symbol
      self.variables.add(symbol)
   
   def is_in_cnf(self):
      """Verifica si la gramática está en CNF"""
      for var in self.productions:
         for prod in self.productions[var]:
               # CNF: A -> BC o A -> a
               if len(prod) == 1:
                  if prod[0].isupper():  # Producción unitaria
                     return False
               elif len(prod) == 2:
                  if not (prod[0].isupper() and prod[1].isupper()):
                     return False
               else:
                  return False
      return True
   
   def __str__(self):
      """Representación en string de la gramática"""
      result = f"Start: {self.start_symbol}\n"
      result += "Productions:\n"
      for var in sorted(self.productions.keys()):
         prods = " | ".join(["".join(p) if p else "ε" for p in self.productions[var]])
         result += f"  {var} -> {prods}\n"
      return result


def create_english_grammar():
   """Crea la gramática de ejemplo del proyecto para frases en inglés"""
   g = Grammar()
   g.set_start_symbol('S')
   
   # Estructura de oraciones
   g.add_production('S', ['NP', 'VP'])
   
   # Frases verbales
   g.add_production('VP', ['VP', 'PP'])
   g.add_production('VP', ['V', 'NP'])
   g.add_production('VP', ['cooks'])
   g.add_production('VP', ['drinks'])
   g.add_production('VP', ['eats'])
   g.add_production('VP', ['cuts'])
   
   # Frases preposicionales
   g.add_production('PP', ['P', 'NP'])
   
   # Frases nominales
   g.add_production('NP', ['Det', 'N'])
   g.add_production('NP', ['he'])
   g.add_production('NP', ['she'])
   
   # Verbos
   g.add_production('V', ['cooks'])
   g.add_production('V', ['drinks'])
   g.add_production('V', ['eats'])
   g.add_production('V', ['cuts'])
   
   # Preposiciones
   g.add_production('P', ['in'])
   g.add_production('P', ['with'])
   
   # Sustantivos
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
   
   # Determinantes
   g.add_production('Det', ['a'])
   g.add_production('Det', ['the'])
   
   return g