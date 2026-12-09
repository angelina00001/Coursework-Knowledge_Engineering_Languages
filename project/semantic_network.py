import networkx as nx
import matplotlib.pyplot as plt
from matplotlib import font_manager
import matplotlib

matplotlib.rcParams['font.family'] = 'DejaVu Sans'


# СОЗДАНИЕ ГРАФА

G = nx.DiGraph()

# Узлы:
users = {
    'Иванов': {'type': 'user', 'status': 'vip'},
    'Петрова': {'type': 'user', 'status': 'premium'},
    'Сидоров': {'type': 'user', 'status': 'standard'},
}

cars = {
    'Bugatti Chiron': {'type': 'car', 'class': 'hypercar'},
    'Lamborghini Aventador': {'type': 'car', 'class': 'supercar'},
    'Ferrari SF90': {'type': 'car', 'class': 'supercar'},
    'Rolls-Royce Phantom': {'type': 'car', 'class': 'luxury'},
}

zones = {
    'Центр': {'type': 'zone', 'demand': 'high'},
    'Север': {'type': 'zone', 'demand': 'medium'},
    'Юг': {'type': 'zone', 'demand': 'low'},
}

# Добавляем узлы
for name, attrs in {**users, **cars, **zones}.items():
    G.add_node(name, **attrs)

# Рёбра:
G.add_edge('Иванов', 'Lamborghini Aventador', label='бронирует')
G.add_edge('Петрова', 'Ferrari SF90', label='бронирует')
G.add_edge('Сидоров', 'Rolls-Royce Phantom', label='бронирует')

G.add_edge('Bugatti Chiron', 'Центр', label='в зоне')
G.add_edge('Lamborghini Aventador', 'Центр', label='в зоне')
G.add_edge('Ferrari SF90', 'Север', label='в зоне')
G.add_edge('Rolls-Royce Phantom', 'Центр', label='в зоне')


# ВИЗУАЛИЗАЦИЯ

plt.figure(figsize=(14, 10))
plt.title('Семантическая сеть предметной области «Каршеринг»',
          fontsize=16, fontweight='bold', color='#333333')

pos = nx.spring_layout(G, k=2, iterations=50, seed=42)

node_colors = []
for node in G.nodes():
    node_type = G.nodes[node].get('type', 'unknown')
    if node_type == 'user':
        node_colors.append('#ef4444')  # красный
    elif node_type == 'car':
        node_colors.append('#3b82f6')  # синий
    elif node_type == 'zone':
        node_colors.append('#22c55e')  # зелёный
    else:
        node_colors.append('#888888')

node_sizes = []
for node in G.nodes():
    node_type = G.nodes[node].get('type', 'unknown')
    if node_type == 'user':
        node_sizes.append(2000)
    elif node_type == 'car':
        node_sizes.append(2500)
    elif node_type == 'zone':
        node_sizes.append(2200)
    else:
        node_sizes.append(1500)

# Рисуем
nx.draw_networkx_nodes(G, pos, node_color=node_colors,
                       node_size=node_sizes, alpha=0.9)

nx.draw_networkx_edges(G, pos, edge_color='#666666',
                       arrows=True, arrowsize=20, width=2)

# Подписи
nx.draw_networkx_labels(G, pos, font_size=10,
                        font_weight='bold', font_color='white')

edge_labels = nx.get_edge_attributes(G, 'label')
nx.draw_networkx_edge_labels(G, pos, edge_labels,
                              font_size=8, font_color='#333333')

# Легенда
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#ef4444', label='Пользователь'),
    Patch(facecolor='#3b82f6', label='Автомобиль'),
    Patch(facecolor='#22c55e', label='Зона'),
]
plt.legend(handles=legend_elements, loc='upper right', fontsize=11)

plt.axis('off')
plt.tight_layout()
plt.savefig('semantic_network.png', dpi=150, bbox_inches='tight',
            facecolor='white')
plt.show()

print("Семантическая сеть сохранена: semantic_network.png")


print("\n=== СТАТИСТИКА СЕМАНТИЧЕСКОЙ СЕТИ ===")
print(f"Узлов: {G.number_of_nodes()}")
print(f"Рёбер: {G.number_of_edges()}")
print(f"Типы узлов: user, car, zone")
print(f"Типы связей: бронирует, в зоне")