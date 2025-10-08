"""
Módulo para implementar el algoritmo CYK (Cocke-Younger-Kasami)
"""

import time

class CYKParser:
   """Implementa el algoritmo CYK para parsing de gramáticas en CNF"""
   
   def __init__(self, grammar):
      self.grammar = grammar
      self.table = None
      self.parse_time = 0
   
   def parse(self, sentence):
      """
      Ejecuta el algoritmo CYK sobre una sentencia
      Retorna True si la sentencia pertenece al lenguaje
      """
      start_time = time.time()
      
      words = sentence.lower().split()
      n = len(words)
      
      # Inicializar tabla CYK (tabla triangular superior)
      # table[i][j] = conjunto de variables que derivan words[i:i+j+1]
      self.table = [[set() for _ in range(n)] for _ in range(n)]
      
      # Paso 1: Llenar diagonal (subcadenas de longitud 1)
      for i in range(n):
         word = words[i]
         for var in self.grammar.productions:
               for prod in self.grammar.productions[var]:
                  if len(prod) == 1 and prod[0] == word:
                     self.table[i][i].add(var)
      
      # Paso 2: Llenar tabla para subcadenas de longitud creciente
      for length in range(2, n + 1):  # longitud de subcadena
         for i in range(n - length + 1):  # posición inicial
               j = i + length - 1  # posición final
               
               # Probar todas las particiones posibles
               for k in range(i, j):
                  # Particionar en [i,k] y [k+1,j]
                  left_vars = self.table[i][k]
                  right_vars = self.table[k+1][j]
                  
                  # Buscar producciones A -> BC
                  for var in self.grammar.productions:
                     for prod in self.grammar.productions[var]:
                           if len(prod) == 2:
                              if prod[0] in left_vars and prod[1] in right_vars:
                                 self.table[i][j].add(var)
      
      end_time = time.time()
      self.parse_time = end_time - start_time
      
      # La sentencia es aceptada si el símbolo inicial está en table[0][n-1]
      return self.grammar.start_symbol in self.table[0][n-1]
   
   def get_parse_time(self):
      """Retorna el tiempo de parsing en milisegundos"""
      return self.parse_time * 1000
   
   def get_table(self):
      """Retorna la tabla CYK para visualización"""
      return self.table
   
   def print_table(self, sentence):
      """Imprime la tabla CYK de manera legible"""
      words = sentence.lower().split()
      n = len(words)
      
      print("\nTabla CYK:")
      print("=" * 60)
      
      # Imprimir de arriba hacia abajo (filas representan longitud)
      for length in range(n, 0, -1):
         row_str = f"Length {length}: "
         for i in range(n - length + 1):
               j = i + length - 1
               cell = self.table[i][j]
               cell_str = "{" + ", ".join(sorted(cell)) + "}" if cell else "∅"
               row_str += f"{cell_str:15}"
         print(row_str)
      
      # Imprimir palabras
      words_str = "Words:     "
      for word in words:
         words_str += f"{word:15}"
      print(words_str)
      print("=" * 60)