"""
Programa principal para el Proyecto 2 - Algoritmo CYK
Teoría de la Computación
"""

import sys
import os
from src.grammar import create_english_grammar
from src.cnf_converter import CNFConverter
from src.cyk_parser import CYKParser
# Intentar importar ParseTreeBuilder de forma segura (manejar nombre diferente o ausencia)
try:
   from src.parse_tree import ParseTreeBuilder
except Exception:
   import importlib
   parse_tree_mod = importlib.import_module('src.parse_tree')
   if hasattr(parse_tree_mod, 'ParseTreeBuilder'):
      ParseTreeBuilder = getattr(parse_tree_mod, 'ParseTreeBuilder')
   elif hasattr(parse_tree_mod, 'ParseTree'):
      ParseTreeBuilder = getattr(parse_tree_mod, 'ParseTree')
   elif hasattr(parse_tree_mod, 'TreeBuilder'):
      ParseTreeBuilder = getattr(parse_tree_mod, 'TreeBuilder')
   else:
      # Fallback mínimo: evita errores si no hay implementación de árbol de parseo
      class ParseTreeBuilder:
         def __init__(self, *args, **kwargs):
            pass
         def build_tree(self, sentence):
            return None
         def print_tree(self, tree):
            print("No hay ParseTreeBuilder disponible en src.parse_tree; se omite impresión del árbol.")

from src.visualizer import TreeVisualizer

def print_header():
   """Imprime encabezado del programa"""
   print("=" * 70)
   print("  PROYECTO 2 - ALGORITMO CYK Y CONVERSIÓN A CNF")
   print("  Teoría de la Computación - 2025")
   print("=" * 70)
   print()

def load_examples_from_file(filename):
   """Carga ejemplos desde un archivo de texto"""
   examples = []
   try:
      with open(filename, 'r', encoding='utf-8') as f:
         for line in f:
               line = line.strip()
               if line and not line.startswith('#'):
                  examples.append(line)
      return examples
   except FileNotFoundError:
      print(f"Archivo {filename} no encontrado.")
      return []

def process_sentence(sentence, grammar_cnf, show_table=False, show_tree=False):
   """Procesa una sentencia con el algoritmo CYK"""
   print(f"\n{'='*70}")
   print(f"Analizando: '{sentence}'")
   print('='*70)
   
   # Ejecutar CYK
   parser = CYKParser(grammar_cnf)
   is_accepted = parser.parse(sentence)
   parse_time = parser.get_parse_time()
   
   # Resultados
   result = "SÍ" if is_accepted else "NO"
   print(f"\n✓ Resultado: {result}")
   print(f"✓ Tiempo de parsing: {parse_time:.4f} ms")
   
   if is_accepted:
      print(f"✓ La frase '{sentence}' PERTENECE al lenguaje")
      
      # Mostrar tabla CYK si se solicita
      if show_table:
         parser.print_table(sentence)
      
      # Construir y mostrar árbol
      if show_tree:
         print("\nÁrbol de Parsing:")
         print("-" * 50)
         tree_builder = ParseTreeBuilder(grammar_cnf, parser)
         tree = tree_builder.build_tree(sentence)
         
         if tree:
               tree_builder.print_tree(tree)
               
               # Visualización gráfica
               try:
                  visualizer = TreeVisualizer()
                  visualizer.visualize(tree, sentence)
               except Exception as e:
                  print(f"No se pudo crear visualización gráfica: {e}")
   else:
      print(f"✗ La frase '{sentence}' NO pertenece al lenguaje")
   
   return is_accepted, parse_time

def interactive_mode(grammar_cnf):
   """Modo interactivo para ingresar frases manualmente"""
   print("\n" + "="*70)
   print("MODO INTERACTIVO")
   print("="*70)
   print("Ingrese frases en inglés para analizar (o 'salir' para terminar)")
   print()
   
   while True:
      sentence = input("Frase: ").strip()
      
      if sentence.lower() in ['salir', 'exit', 'quit', 'q']:
         break
      
      if not sentence:
         continue
      
      process_sentence(sentence, grammar_cnf, show_table=True, show_tree=True)

def batch_mode(grammar_cnf, examples):
   """Procesa múltiples ejemplos en lote"""
   print("\n" + "="*70)
   print("MODO BATCH - PROCESANDO EJEMPLOS")
   print("="*70)
   
   results = []
   total_time = 0
   
   for sentence in examples:
      accepted, parse_time = process_sentence(sentence, grammar_cnf, 
                                             show_table=False, show_tree=False)
      results.append((sentence, accepted, parse_time))
      total_time += parse_time
   
   # Resumen
   print("\n" + "="*70)
   print("RESUMEN DE RESULTADOS")
   print("="*70)
   
   accepted_count = sum(1 for _, accepted, _ in results if accepted)
   rejected_count = len(results) - accepted_count
   
   print(f"\nTotal de frases: {len(results)}")
   print(f"Aceptadas: {accepted_count}")
   print(f"Rechazadas: {rejected_count}")
   print(f"Tiempo total: {total_time:.4f} ms")
   print(f"Tiempo promedio: {total_time/len(results):.4f} ms")
   
   print("\nDetalle:")
   for sentence, accepted, time in results:
      status = "✓ SÍ" if accepted else "✗ NO"
      print(f"  {status:6} - {sentence:40} ({time:.4f} ms)")

def main():
   """Función principal"""
   print_header()
   
   # Crear gramática original
   print("Creando gramática CFG...")
   grammar = create_english_grammar()
   print("✓ Gramática creada")
   print(f"  Variables: {len(grammar.variables)}")
   print(f"  Terminales: {len(grammar.terminals)}")
   print(f"  Producciones: {sum(len(prods) for prods in grammar.productions.values())}")
   
   # Convertir a CNF
   print("\n" + "-"*70)
   converter = CNFConverter(grammar)
   grammar_cnf = converter.convert()
   print("✓ Gramática convertida a CNF")
   
   # Verificar CNF
   if grammar_cnf.is_in_cnf():
      print("✓ Verificación: La gramática está en CNF")
   else:
      print("✗ Advertencia: La gramática NO está completamente en CNF")
   
   # Menú principal
   while True:
      print("\n" + "="*70)
      print("MENÚ PRINCIPAL")
      print("="*70)
      print("1. Modo interactivo (ingresar frases manualmente)")
      print("2. Modo batch (cargar ejemplos desde archivo)")
      print("3. Ejemplos del proyecto")
      print("4. Mostrar gramática CNF")
      print("5. Salir")
      print()
      
      option = input("Seleccione una opción: ").strip()
      
      if option == '1':
         interactive_mode(grammar_cnf)
      
      elif option == '2':
         filename = input("Nombre del archivo (ej: data/examples.txt): ").strip()
         if not filename:
               filename = "data/examples.txt"
         
         examples = load_examples_from_file(filename)
         if examples:
               batch_mode(grammar_cnf, examples)
         else:
               print("No se cargaron ejemplos.")
      
      elif option == '3':
         # Ejemplos del proyecto
         ejemplos = [
               # Semánticamente correctas
               "she eats a cake",
               "the cat drinks the beer",
               
               # Semánticamente incorrectas pero sintácticamente correctas
               "the fork eats a dog",
               "a spoon drinks the oven",
               
               # No aceptadas
               "eats she cake",
               "the cat the dog",
         ]
         batch_mode(grammar_cnf, ejemplos)
      
      elif option == '4':
         print("\n" + "="*70)
         print("GRAMÁTICA EN CNF")
         print("="*70)
         print(grammar_cnf)
      
      elif option == '5':
         print("\n¡Hasta luego!")
         break
      
      else:
         print("Opción no válida")

if __name__ == "__main__":
   try:
      main()
   except KeyboardInterrupt:
      print("\n\nPrograma interrumpido por el usuario.")
      sys.exit(0)