"""
Módulo para visualizar árboles de parsing usando matplotlib
Crea visualizaciones gráficas de alta calidad de los parse trees
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import os


class TreeVisualizer:
    """
    Visualiza árboles de parsing de forma gráfica usando matplotlib
    """
    
    def __init__(self):
        self.fig = None
        self.ax = None
    
    def visualize(self, tree, sentence, save_path=None, show=True):
        """
        Crea visualización gráfica del árbol
        
        Args:
            tree: Raíz del ParseTreeNode
            sentence: Oración que se parseó
            save_path: Ruta para guardar imagen (opcional)
            show: Si True, muestra la ventana interactiva
        """
        if not tree:
            print("❌ No hay árbol para visualizar")
            return
        
        # Configurar figura
        self.fig, self.ax = plt.subplots(figsize=(16, 10))
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 10)
        self.ax.axis('off')
        
        # Título
        title = f'Parse Tree: "{sentence}"'
        self.ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        # Calcular ancho del árbol
        width = self._calculate_width(tree)
        
        # Dibujar árbol
        self._draw_tree(tree, x=5, y=8.5, width=width * 0.8)
        
        plt.tight_layout()
        
        # Guardar si se especificó ruta
        if save_path:
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else '.', exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
            print(f"✅ Árbol guardado en: {save_path}")
        
        # Mostrar ventana
        if show:
            plt.show()
        else:
            plt.close()
    
    def _calculate_width(self, node):
        """
        Calcula el ancho necesario para el subárbol
        
        Args:
            node: Nodo del árbol
        
        Returns:
            Ancho necesario (número de hojas)
        """
        if node.is_leaf():
            return 1.0
        
        return sum(self._calculate_width(child) for child in node.children)
    
    def _draw_tree(self, node, x, y, width, parent_pos=None):
        """
        Dibuja el árbol recursivamente
        
        Args:
            node: Nodo actual
            x, y: Posición del nodo
            width: Ancho disponible
            parent_pos: Posición del padre (para dibujar línea)
        """
        # Configuración de colores
        if node.is_leaf():
            # Hojas (terminales) - verde claro
            box_color = '#90EE90'
            text_color = '#006400'
            box_style = 'round,pad=0.3'
        else:
            # Nodos internos (variables) - azul claro
            box_color = '#87CEEB'
            text_color = '#00008B'
            box_style = 'round,pad=0.3'
        
        # Dibujar cuadro del nodo
        bbox_props = dict(
            boxstyle=box_style,
            facecolor=box_color,
            edgecolor='black',
            linewidth=2
        )
        
        # Texto del nodo
        if node.is_leaf():
            label = f"{node.symbol}\n'{node.word}'"
            fontsize = 10
        else:
            label = node.symbol
            fontsize = 12
        
        self.ax.text(
            x, y, label,
            ha='center', va='center',
            fontsize=fontsize,
            fontweight='bold',
            color=text_color,
            bbox=bbox_props,
            zorder=2
        )
        
        # Dibujar línea al padre
        if parent_pos:
            self.ax.plot(
                [parent_pos[0], x],
                [parent_pos[1], y],
                'k-',
                linewidth=2,
                zorder=1
            )
        
        # Dibujar hijos
        if not node.is_leaf():
            num_children = len(node.children)
            
            # Calcular anchos de cada hijo
            child_widths = [self._calculate_width(child) for child in node.children]
            total_width = sum(child_widths)
            
            # Calcular espaciado
            if total_width > 0:
                spacing = width / total_width
            else:
                spacing = width / num_children
            
            # Posición inicial
            current_x = x - width / 2
            
            # Dibujar cada hijo
            for i, child in enumerate(node.children):
                child_width = child_widths[i]
                child_x = current_x + (child_width * spacing) / 2
                child_y = y - 1.2
                
                # Recursión
                self._draw_tree(
                    child,
                    child_x,
                    child_y,
                    child_width * spacing * 0.9,
                    (x, y)
                )
                
                current_x += child_width * spacing
    
    def visualize_cyk_table(self, cyk_parser, sentence, save_path=None, show=True):
        """
        Visualiza la tabla CYK como matriz triangular
        
        Args:
            cyk_parser: Parser CYK que ejecutó el algoritmo
            sentence: Oración que se parseó
            save_path: Ruta para guardar imagen (opcional)
            show: Si True, muestra la ventana interactiva
        """
        words = sentence.lower().split()
        n = len(words)
        table = cyk_parser.get_table()
        
        if not table:
            print("❌ No hay tabla CYK para visualizar")
            return
        
        # Crear figura
        fig, ax = plt.subplots(figsize=(max(12, n * 2), max(8, n * 1.5)))
        
        # Configurar límites
        ax.set_xlim(-0.5, n)
        ax.set_ylim(-0.5, n + 0.5)
        ax.set_aspect('equal')
        ax.invert_yaxis()
        ax.axis('off')
        
        # Título
        ax.set_title(
            f'Tabla CYK: "{sentence}"',
            fontsize=16,
            fontweight='bold',
            pad=20
        )
        
        # Dibujar celdas
        for i in range(n):
            for j in range(i, n):
                length = j - i
                cell = table[i][j]
                
                # Extraer variables
                if isinstance(cell, dict):
                    vars_in_cell = set(cell.keys())
                else:
                    vars_in_cell = cell
                
                # Color según contenido
                if vars_in_cell:
                    facecolor = '#ADD8E6'  # Azul claro
                else:
                    facecolor = 'white'
                
                # Dibujar rectángulo
                rect = patches.FancyBboxPatch(
                    (i - 0.4, length - 0.4),
                    0.8, 0.8,
                    boxstyle='round,pad=0.05',
                    linewidth=2,
                    edgecolor='black',
                    facecolor=facecolor
                )
                ax.add_patch(rect)
                
                # Texto de variables
                if vars_in_cell:
                    text = '\n'.join(sorted(vars_in_cell))
                    ax.text(
                        i, length, text,
                        ha='center', va='center',
                        fontsize=9,
                        fontweight='bold',
                        color='darkblue'
                    )
        
        # Etiquetas de palabras (abajo)
        for i, word in enumerate(words):
            ax.text(
                i, n + 0.2, word,
                ha='center', va='top',
                fontsize=11,
                fontweight='bold',
                color='darkred'
            )
        
        # Etiquetas de longitud (izquierda)
        for length in range(n):
            ax.text(
                -0.6, length, f"L={length + 1}",
                ha='right', va='center',
                fontsize=10,
                fontweight='bold',
                color='darkgreen'
            )
        
        plt.tight_layout()
        
        # Guardar si se especificó ruta
        if save_path:
            os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else '.', exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
            print(f"✅ Tabla guardada en: {save_path}")
        
        # Mostrar ventana
        if show:
            plt.show()
        else:
            plt.close()