"""
Programa principal para el Proyecto 2 - Algoritmo CYK
Teoría de la Computación

Este programa:
1. Carga una gramática CFG desde archivo
2. Verifica si está en CNF (si no, la convierte)
3. Permite analizar oraciones con el algoritmo CYK
4. Construye y visualiza parse trees
5. Mide tiempos de ejecución
"""

import sys
import os

# Importar módulos del proyecto
from src.grammar import Grammar, create_english_grammar, load_grammar_from_file
from src.cnf_converter import CNFConverter
from src.cyk_parser import CYKParser
from src.parse_tree import ParseTreeBuilder
from src.visualizer import TreeVisualizer


def print_header():
    """Imprime encabezado del programa"""
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 12 + "PROYECTO 2 - ALGORITMO CYK Y CNF" + " " * 24 + "║")
    print("║" + " " * 18 + "Teoría de la Computación" + " " * 26 + "║")
    print("╚" + "═" * 68 + "╝")
    print()


def load_examples_from_file(filename):
    """
    Carga ejemplos de frases desde un archivo de texto
    
    Args:
        filename: Ruta del archivo
    
    Returns:
        Lista de frases
    """
    examples = []
    
    if not os.path.exists(filename):
        return examples
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Ignorar comentarios y líneas vacías
                if line and not line.startswith('#'):
                    examples.append(line)
        return examples
    except Exception as e:
        print(f"⚠️  Error al leer archivo: {e}")
        return []


def process_sentence(sentence, grammar_cnf, show_table=False, show_tree=False, save_visualizations=False):
    """
    Procesa una sentencia con el algoritmo CYK
    
    Args:
        sentence: Oración a analizar
        grammar_cnf: Gramática en CNF
        show_table: Si True, muestra la tabla CYK
        show_tree: Si True, muestra el árbol sintáctico
        save_visualizations: Si True, guarda visualizaciones gráficas
    
    Returns:
        (is_accepted, parse_time)
    """
    print(f"\n{'='*70}")
    print(f"📝 Analizando: '{sentence}'")
    print('='*70)
    
    # Ejecutar CYK
    parser = CYKParser(grammar_cnf)
    is_accepted = parser.parse(sentence)
    parse_time = parser.get_parse_time()
    
    # Mostrar resultado
    if is_accepted:
        print(f"\n✅ RESULTADO: SÍ - La frase PERTENECE al lenguaje")
    else:
        print(f"\n❌ RESULTADO: NO - La frase NO pertenece al lenguaje")
    
    print(f"⏱️  Tiempo de parsing: {parse_time:.4f} ms")
    
    # Si es aceptada, mostrar detalles
    if is_accepted:
        # Mostrar tabla CYK
        if show_table:
            parser.print_table(sentence)
        
        # Construir y mostrar árbol
        if show_tree:
            print("\n" + "="*70)
            print("🌳 ÁRBOL SINTÁCTICO")
            print("="*70)
            
            tree_builder = ParseTreeBuilder(grammar_cnf, parser)
            tree = tree_builder.build_tree(sentence)
            
            if tree:
                tree_builder.print_tree(tree)
                
                # Visualización gráfica
                if save_visualizations:
                    try:
                        visualizer = TreeVisualizer()
                        
                        # Crear carpeta output si no existe
                        os.makedirs('output', exist_ok=True)
                        
                        # Generar nombre de archivo
                        safe_filename = sentence.replace(' ', '_')[:30]
                        
                        # Guardar árbol
                        tree_path = f'output/tree_{safe_filename}.png'
                        visualizer.visualize(tree, sentence, save_path=tree_path, show=False)
                        
                        # Guardar tabla
                        table_path = f'output/table_{safe_filename}.png'
                        visualizer.visualize_cyk_table(parser, sentence, save_path=table_path, show=False)
                        
                        print(f"\n📊 Visualizaciones guardadas en carpeta 'output/'")
                    except Exception as e:
                        print(f"\n⚠️  No se pudieron crear visualizaciones gráficas: {e}")
    
    return is_accepted, parse_time


def interactive_mode(grammar_cnf):
    """
    Modo interactivo para ingresar frases manualmente
    
    Args:
        grammar_cnf: Gramática en CNF
    """
    print("\n" + "="*70)
    print("MODO INTERACTIVO")
    print("="*70)
    print("Ingrese frases en inglés para analizar")
    print("Comandos especiales:")
    print("  'salir' o 'exit' - Salir del modo interactivo")
    print("  'tabla' - Activar/desactivar visualización de tabla CYK")
    print("  'arbol' - Activar/desactivar visualización de árbol")
    print("  'guardar' - Activar/desactivar guardado de imágenes")
    print()
    
    show_table = False
    show_tree = True
    save_viz = False
    
    while True:
        sentence = input("\n💬 Frase: ").strip()
        
        if not sentence:
            continue
        
        # Comandos especiales
        if sentence.lower() in ['salir', 'exit', 'quit', 'q']:
            print("👋 Saliendo del modo interactivo...")
            break
        
        if sentence.lower() == 'tabla':
            show_table = not show_table
            print(f"{'✅ Tabla CYK activada' if show_table else '❌ Tabla CYK desactivada'}")
            continue
        
        if sentence.lower() == 'arbol':
            show_tree = not show_tree
            print(f"{'✅ Árbol activado' if show_tree else '❌ Árbol desactivado'}")
            continue
        
        if sentence.lower() == 'guardar':
            save_viz = not save_viz
            print(f"{'✅ Guardado de imágenes activado' if save_viz else '❌ Guardado de imágenes desactivado'}")
            continue
        
        # Procesar oración
        process_sentence(sentence, grammar_cnf, show_table, show_tree, save_viz)


def batch_mode(grammar_cnf, examples):
    """
    Procesa múltiples ejemplos en lote
    
    Args:
        grammar_cnf: Gramática en CNF
        examples: Lista de oraciones
    """
    print("\n" + "="*70)
    print("MODO BATCH - PROCESANDO EJEMPLOS")
    print("="*70)
    
    results = []
    total_time = 0
    
    for sentence in examples:
        accepted, parse_time = process_sentence(
            sentence, 
            grammar_cnf,
            show_table=False,
            show_tree=False,
            save_visualizations=False
        )
        results.append((sentence, accepted, parse_time))
        total_time += parse_time
    
    # Resumen
    print("\n" + "="*70)
    print("📊 RESUMEN DE RESULTADOS")
    print("="*70)
    
    accepted_count = sum(1 for _, accepted, _ in results if accepted)
    rejected_count = len(results) - accepted_count
    
    print(f"\n📈 Estadísticas:")
    print(f"  Total de frases analizadas: {len(results)}")
    print(f"  ✅ Aceptadas: {accepted_count} ({accepted_count/len(results)*100:.1f}%)")
    print(f"  ❌ Rechazadas: {rejected_count} ({rejected_count/len(results)*100:.1f}%)")
    print(f"  ⏱️  Tiempo total: {total_time:.4f} ms")
    print(f"  ⏱️  Tiempo promedio: {total_time/len(results):.4f} ms")
    
    print(f"\n📋 Detalle:")
    print(f"{'Estado':<8} {'Tiempo (ms)':<12} {'Frase':<50}")
    print("-" * 70)
    
    for sentence, accepted, time in results:
        status = "✅ SÍ" if accepted else "❌ NO"
        sentence_display = sentence[:47] + "..." if len(sentence) > 50 else sentence
        print(f"{status:<8} {time:<12.4f} {sentence_display:<50}")


def main():
    """Función principal del programa"""
    print_header()
    
    # ========================================
    # PASO 1: CARGAR GRAMÁTICA
    # ========================================
    print("="*70)
    print("PASO 1: CARGANDO GRAMÁTICA")
    print("="*70)
    
    # Intentar cargar desde archivo
    grammar = None
    
    if os.path.exists("grammar.txt"):
        print("\n📖 Archivo 'grammar.txt' encontrado")
        try:
            grammar = load_grammar_from_file("grammar.txt")
            print("✅ Gramática cargada desde archivo")
        except Exception as e:
            print(f"❌ Error al cargar archivo: {e}")
            print("   Usando gramática predefinida...")
            grammar = create_english_grammar()
    else:
        print("\n⚠️  Archivo 'grammar.txt' no encontrado")
        print("   Usando gramática predefinida del proyecto...")
        grammar = create_english_grammar()
    
    # Mostrar información de la gramática
    print(f"\n📊 Información de la gramática:")
    print(f"   Variables: {len(grammar.variables)}")
    print(f"   Terminales: {len(grammar.terminals)}")
    print(f"   Producciones: {sum(len(prods) for prods in grammar.productions.values())}")
    print(f"   Símbolo inicial: {grammar.start_symbol}")
    
    # ========================================
    # PASO 2: VERIFICAR/CONVERTIR A CNF
    # ========================================
    print("\n" + "="*70)
    print("PASO 2: VERIFICACIÓN Y CONVERSIÓN A CNF")
    print("="*70)
    
    if grammar.is_in_cnf():
        print("\n✅ La gramática YA está en Forma Normal de Chomsky")
        grammar_cnf = grammar
    else:
        print("\n⚠️  La gramática NO está en CNF")
        print("   Iniciando conversión...")
        
        converter = CNFConverter(grammar)
        grammar_cnf = converter.convert()
        
        if grammar_cnf.is_in_cnf():
            print("\n✅ Conversión exitosa - Gramática ahora en CNF")
        else:
            print("\n❌ ADVERTENCIA: La conversión puede tener problemas")
    
    # ========================================
    # PASO 3: MENÚ PRINCIPAL
    # ========================================
    while True:
        print("\n" + "="*70)
        print("MENÚ PRINCIPAL")
        print("="*70)
        print("1.Modo interactivo (ingresar frases manualmente)")
        print("2.Modo batch (cargar ejemplos desde archivo)")
        print("3.Ejemplos del proyecto")
        print("4.Mostrar gramática CNF")
        print("5.Recargar gramática desde archivo")
        print("6.Salir")
        print()
        
        option = input("Seleccione una opción (1-6): ").strip()
        
        if option == '1':
            # Modo interactivo
            interactive_mode(grammar_cnf)
        
        elif option == '2':
            # Modo batch desde archivo
            filename = input("\nNombre del archivo (default: data/example.txt): ").strip()
            if not filename:
                filename = "data/example.txt"
            
            examples = load_examples_from_file(filename)
            
            if examples:
                print(f"✅ Cargadas {len(examples)} frases desde '{filename}'")
                batch_mode(grammar_cnf, examples)
            else:
                print(f"❌ No se pudieron cargar ejemplos desde '{filename}'")
        
        elif option == '3':
            # Ejemplos predefinidos del proyecto
            print("\n📝 Ejemplos del proyecto:")
            
            ejemplos = [
                # Semánticamente correctas
                "she eats a cake",
                "the cat drinks the beer",
                "he cooks the meat",
                "the dog eats the soup with a fork",
                
                # Semánticamente incorrectas pero sintácticamente correctas
                "the fork eats a dog",
                "a spoon drinks the oven",
                "the knife cooks the beer in the cake",
                
                # Sintácticamente incorrectas
                "eats she cake",
                "the cat the dog",
                "she eats cake",
                "drinks beer the",
                "a dog",
            ]
            
            batch_mode(grammar_cnf, ejemplos)
        
        elif option == '4':
            # Mostrar gramática
            print("\n" + "="*70)
            print("GRAMÁTICA EN FORMA NORMAL DE CHOMSKY")
            print("="*70)
            print(grammar_cnf)
        
        elif option == '5':
            # Recargar gramática
            if os.path.exists("grammar.txt"):
                try:
                    grammar = load_grammar_from_file("grammar.txt")
                    
                    if not grammar.is_in_cnf():
                        converter = CNFConverter(grammar)
                        grammar_cnf = converter.convert()
                    else:
                        grammar_cnf = grammar
                    
                    print("✅ Gramática recargada exitosamente")
                except Exception as e:
                    print(f"❌ Error al recargar: {e}")
            else:
                print("❌ Archivo 'grammar.txt' no encontrado")
        
        elif option == '6':
            # Salir
            print("\n" + "="*70)
            print("¡Gracias por usar el Analizador Sintáctico CYK!")
            print("="*70)
            break
        
        else:
            print("❌ Opción no válida. Intente de nuevo.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Programa interrumpido por el usuario.")
        print("¡Hasta luego!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)