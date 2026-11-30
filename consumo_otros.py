"""consumo_otros.py - Consumo semanal estimado POR PERSONA de productos "otros".

Son SUPUESTOS DE DEMOSTRACION (igual que los consumos de catalogo.py), no
recomendaciones nutricionales. Cambia los numeros a lo que quieras.

Formato:  'Nombre exacto de precios_otros.py': [bajo, medio, alto]   (en kg o unidades,
segun el final del nombre: (kg) o (unid.)).

Para que la app estime otro producto, agrega una linea aqui. El nombre debe existir
en precios_otros.py (de ahi sale el precio).
"""

CONSUMO_OTROS = {
    'Cebolla blanca (kg)': [0.1, 0.2, 0.3],
    'Cebolla morada (kg)': [0.05, 0.1, 0.15],
}
