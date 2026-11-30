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
    'Acelga (unid.)': [0.5, 1.0, 2.0],
    'Achicoria (unid.)': [0.5, 1.0, 1.5],
    'Albahaca (unid.)': [0.25, 0.5, 1.0],
    'Apio (unid.)': [0.25, 0.5, 1.0],
    'Brócoli (unid.)': [0.5, 1.0, 1.5],
    'Cebollín (unid.)': [0.5, 1.0, 2.0],
    'Cilantro (unid.)': [0.5, 1.0, 1.5],
    'Coliflor (unid.)': [0.25, 0.5, 1.0],
    'Diente de dragón (Brote soya) (unid.)': [0.5, 1.0, 1.5],
    'Lechuga (Costina / Escarola) (unid.)': [0.5, 1.0, 1.5],
    'Lechuga (Marina / Hidropónica) (unid.)': [0.5, 1.0, 2.0],
    'Perejil (unid.)': [0.25, 0.5, 1.0],
    'Poro / Puerro (unid.)': [0.5, 1.0, 1.5],
    'Repollo (Verde / Morado) (unid.)': [0.25, 0.5, 1.0],
    'Rúcula / Berro (unid.)': [0.5, 1.0, 1.5],
    'Camote (Batata) (kg)': [0.2, 0.4, 0.6],
    'Jengibre (kg)': [0.02, 0.05, 0.1],
    'Nabo / Rabanito (unid.)': [0.5, 1.0, 1.5],
    'Papa (Desiree / Asterix / Nueva) (kg)': [0.8, 1.5, 2.5],
    'Papa Chiloé / Nativa (kg)': [0.4, 0.8, 1.2],
    'Ajo (Chileno / Chino) (unid.)': [0.5, 1.0, 2.0],
    'Alcachofa (Argentina / Chilena) (unid.)': [1.0, 2.0, 3.0],
    'Arveja verde (con vaina) (kg)': [0.15, 0.3, 0.5],
    'Choclo (Humeros / Americano) (unid.)': [1.0, 2.0, 3.0],
    'Haba (con vaina) (kg)': [0.2, 0.4, 0.6],
    'Pepino de ensalada (unid.)': [0.5, 1.0, 2.0],
    'Poroto granado (kg)': [0.25, 0.5, 0.8],
    'Poroto verde (kg)': [0.2, 0.4, 0.6],
    'Zapallo Italiano (unid.)': [1.0, 2.0, 3.0],
    'Cereza / Guinda (kg)': [0.15, 0.3, 0.5],
    'Chirimoya (kg)': [0.25, 0.5, 0.8],
    'Ciruela (Roja / Negra / Reina Claudia) (kg)': [0.25, 0.5, 0.8],
    'Clementina / Mandarina (kg)': [0.4, 0.8, 1.2],
    'Damasco (kg)': [0.25, 0.5, 0.8],
    'Durazno (Conservero / Peludo) (kg)': [0.3, 0.6, 1.0],
    'Kiwi (kg)': [0.25, 0.5, 0.8],
    'Mango (unid.)': [0.5, 1.0, 2.0],
    'Manzana Verde (Granny Smith) (kg)': [0.3, 0.6, 1.0],
    'Melón Calameño (unid.)': [0.25, 0.5, 1.0],
    'Melón Tuna (unid.)': [0.25, 0.5, 1.0],
    'Mora (unid.)': [0.5, 1.0, 1.5],
    'Naranja (kg)': [0.5, 1.0, 1.5],
    'Nectarín (Pelado) (kg)': [0.3, 0.6, 1.0],
    'Níspero (kg)': [0.2, 0.4, 0.6],
    'Papaya (Chilena) (kg)': [0.2, 0.4, 0.6],
    'Pera (Packham / Asiática / Agua) (kg)': [0.3, 0.6, 1.0],
    'Piña (unid.)': [0.25, 0.5, 1.0],
    'Pomelo (kg)': [0.25, 0.5, 0.8],
    'Sandía (unid.)': [0.15, 0.3, 0.5],
    'Uva (Verde / Rosada / Negra) (kg)': [0.3, 0.6, 1.0],
}
