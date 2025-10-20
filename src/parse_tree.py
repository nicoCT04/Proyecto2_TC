# """
# Módulo para visualizar árboles de parsing usando matplotlib
# """

# import matplotlib.pyplot as plt
# import matplotlib.patches as patches

# class TreeVisualizer:
#    """Visualiza árboles de parsing de forma gráfica"""
   
#    def __init__(self):
#       self.fig = None
#       self.ax = None
   
#    def visualize(self, tree, sentence, save_path=None):
#       """Crea visualización gráfica del árbol"""
#       if not tree:
#          print("No hay árbol para visualizar")
#          return
      
#       # Configurar figura
#       self.fig, self.ax = plt.subplots(figsize=(14, 8))
#       self.ax.set_xlim(0, 10)
#       self.ax.set_ylim(0, 10)
#       self.ax.axis('off')
      
#       # Título
#       self.ax.set_title(f'Parse Tree: "{sentence}"', fontsize=14, fontweight='bold')
      
#       # Calcular posiciones de nodos
#       self.positions = {}
#       self.node_counter = 0
#       width = self._calculate_width(tree)
      
#       # Dibujar árbol
#       self._draw_tree(tree, x=5, y=9, width=width)
      
#       plt.tight_layout()
      
#       if save_path:
#          plt.savefig(save_path, dpi=300, bbox_inches='tight')
#          print(f"Árbol guardado en: {save_path}")
      
#       plt.show()
   
#    def _calculate_width(self, node):
#       """Calcula el ancho necesario para el subárbol"""
#       if node.is_leaf():
#          return 1
      
#       return sum(self._calculate_width(child) for child in node.children)
   
#    def _draw_tree(self, node, x, y, width, parent_pos=None):
#       """Dibuja el árbol recursivamente"""
#       # Dibujar nodo actual
#       circle = patches.Circle((x, y), 0.3, 
#                               facecolor='lightblue' if not node.is_leaf() else 'lightgreen',
#                               edgecolor='black', linewidth=2)
#       self.ax.add_patch(circle)
      
#       # Etiqueta del nodo
#       self.ax.text(x, y, node.symbol, ha='center', va='center',
#                   fontsize=10, fontweight='bold')
      
#       # Dibujar línea al padre
#       if parent_pos:
#          self.ax.plot([parent_pos[0], x], [parent_pos[1], y],
#                      'k-', linewidth=1.5)
      
#       # Dibujar hijos
#       if not node.is_leaf():
#          num_children = len(node.children)
#          child_widths = [self._calculate_width(child) for child in node.children]
#          total_width = sum(child_widths)
         
#          # Calcular espaciado
#          spacing = width / max(total_width, 1)
#          current_x = x - (width * spacing) / 2
         
#          for i, child in enumerate(node.children):
#                child_width = child_widths[i]
#                child_x = current_x + (child_width * spacing) / 2
#                child_y = y - 1.5
               
#                self._draw_tree(child, child_x, child_y,
#                               child_width * spacing, (x, y))
               
#                current_x += child_width * spacing
   
#    def visualize_cyk_table(self, cyk_parser, sentence):
#       """Visualiza la tabla CYK como matriz"""
#       words = sentence.lower().split()
#       n = len(words)
#       table = cyk_parser.get_table()
      
#       # Crear figura
#       fig, ax = plt.subplots(figsize=(12, 8))
      
#       # Crear matriz para visualización
#       ax.set_xlim(-0.5, n - 0.5)
#       ax.set_ylim(-0.5, n - 0.5)
#       ax.set_aspect('equal')
#       ax.invert_yaxis()
      
#       # Título
#       ax.set_title(f'CYK Table: "{sentence}"', fontsize=14, fontweight='bold')
      
#       # Dibujar celdas
#       for i in range(n):
#          for j in range(i, n):
#                length = j - i
#                cell_vars = table[i][j]
               
#                # Dibujar rectángulo
#                rect = patches.Rectangle((i - 0.4, length - 0.4), 0.8, 0.8,
#                                        linewidth=1, edgecolor='black',
#                                        facecolor='lightblue' if cell_vars else 'white')
#                ax.add_patch(rect)
               
#                # Texto de variables
#                if cell_vars:
#                   text = '\n'.join(sorted(cell_vars))
#                   ax.text(i, length, text, ha='center', va='center',
#                         fontsize=8, fontweight='bold')
      
#       # Etiquetas de palabras
#       for i, word in enumerate(words):
#          ax.text(i, n - 0.2, word, ha='center', va='top',
#                   fontsize=10, fontweight='bold', color='darkred')
      
#       ax.axis('off')
#       plt.tight_layout()
#       plt.show()

"""
Módulo para construir y visualizar árboles de parsing
"""


class ParseTreeBuilder:
    """
    Constructor y visualizador de árboles de parsing
    """
    
    def __init__(self, grammar, cyk_parser):
        """
        Inicializa el constructor
        
        Args:
            grammar: Gramática usada
            cyk_parser: Parser CYK que generó el árbol
        """
        self.grammar = grammar
        self.parser = cyk_parser
    
    def build_tree(self, sentence):
        """
        Obtiene el árbol de parsing del parser CYK
        
        Args:
            sentence: Oración que fue parseada
        
        Returns:
            ParseTreeNode raíz del árbol
        """
        return self.parser.get_parse_tree()
    
    def print_tree(self, tree, prefix="", is_last=True):
        """
        Imprime el árbol en formato texto con líneas
        
        Args:
            tree: Nodo raíz del árbol
            prefix: Prefijo para indentación (uso interno)
            is_last: Si es el último hijo (uso interno)
        """
        if tree is None:
            print("❌ No hay árbol para mostrar")
            return
        
        # Conector visual
        connector = "└── " if is_last else "├── "
        
        # Imprimir nodo actual
        if tree.is_leaf():
            # Nodo hoja: mostrar símbolo → palabra
            print(f"{prefix}{connector}{tree.symbol} → '{tree.word}'")
        else:
            # Nodo interno: mostrar símbolo
            print(f"{prefix}{connector}{tree.symbol}")
            
            # Imprimir hijos
            extension = "    " if is_last else "│   "
            
            for i, child in enumerate(tree.children):
                is_last_child = (i == len(tree.children) - 1)
                self.print_tree(child, prefix + extension, is_last_child)