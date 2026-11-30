"""logica.py (Ana): adaptador entre la interfaz y los módulos del equipo.

    catalogo.py          -> productos, unidades, escenarios y consumos (compartido)
    funciones_calculo.py -> reglas de cálculo (Jazmin)
    matrices_feria.py    -> matrices y operaciones (Dafne)

Aquí solo se conectan; no se repite ningún cálculo.
"""
import pandas as pd

import catalogo
import funciones_calculo as fc
import matrices_feria as mf
from consumo_otros import CONSUMO_OTROS
from precios_otros import PRECIOS_OTROS

PRODUCTOS = catalogo.PRODUCTOS
ESCENARIOS = catalogo.ESCENARIOS
UNIDADES = catalogo.UNIDADES
PRECIOS_BASE = dict(catalogo.PRECIOS_EJEMPLO)

# Solo presentación: nombre con tilde y categoría de cada producto.
# Se leen de catalogo.py si los trae (NOMBRES y CATEGORIA_PRODUCTO, que genera generar_catalogo.py);
# si un producto no los tiene, se muestra igual (capitalizado, categoría "Otros").
NOMBRES = {"manzanas": "Manzanas", "platanos": "Plátanos", "zanahorias": "Zanahorias",
           "tomates": "Tomates", "paltas": "Paltas"}
NOMBRES.update(getattr(catalogo, "NOMBRES", {}))
_CATEGORIAS = {"manzanas": "Frutas", "platanos": "Frutas", "paltas": "Frutas",
               "zanahorias": "Raíces y bulbos", "tomates": "Frutos y otros"}
_CATEGORIAS.update(getattr(catalogo, "CATEGORIA_PRODUCTO", {}))
_ORDEN = ["Hojas y tallos", "Raíces y bulbos", "Frutos y otros", "Frutas"]


def nombre(p):
    return NOMBRES.get(p, p[:1].upper() + p[1:])


def categoria(p):
    return _CATEGORIAS.get(p, "Otros")


_cats = set(categoria(p) for p in PRODUCTOS)
CATEGORIAS = [c for c in _ORDEN if c in _cats] + sorted(_cats - set(_ORDEN))


def productos_de(categorias):
    return [p for p in PRODUCTOS if categoria(p) in categorias]


def abrev(p):
    return "kg" if UNIDADES[p] == "kg" else "unid."


def cantidad_txt(valor, p):
    """1,6 kg  /  5 unid."""
    # Los productos propios llevan la unidad al final del nombre: "Lechuga (unid.)"
    unidad = UNIDADES.get(p) or ("kg" if p.endswith("(kg)") else "unidades")
    if unidad == "kg":
        s = f"{valor:.2f}".rstrip("0").rstrip(".") or "0"
        return s.replace(".", ",") + " kg"
    return f"{valor:g} unid."


def calcular_lista(productos, escenario, integrantes, existencias, precios, presupuesto):
    """Usa generar_lista_compras (Jazmin). Devuelve (DataFrame, total, evaluación del presupuesto)."""
    r = fc.generar_lista_compras(integrantes, escenario, productos, precios,
                                 existencias=existencias, presupuesto=presupuesto)
    df = pd.DataFrame([{"Producto": i["producto"], "Unidad": i["unidad"], "Necesito": i["necesaria"],
                        "En casa": i["en_casa"], "Comprar": i["a_comprar"],
                        "Precio": i["precio_unitario"], "Subtotal": i["subtotal"]} for i in r["items"]])
    return df, r["total"], r["presupuesto"]


def agregar_extras(df, total, presupuesto, extras, existencias=None):
    """Suma a la lista los otros productos con precio (no usan matrices).

    Descuenta lo que haya en la despensa (existencias = {producto: cantidad}),
    con las mismas reglas de Jazmin que los productos del catálogo
    (descontar_existencias y redondear_compra). Si un producto viene en varias
    filas, primero se suman y después se descuenta la despensa una sola vez.
    """
    existencias = existencias or {}
    pedidos = {}
    for x in extras:
        producto = x["Producto"]
        if producto not in PRECIOS_OTROS or pd.isna(x["Cantidad"]) or x["Cantidad"] <= 0:
            raise ValueError("En Otros productos elige el producto y una cantidad mayor que 0.")
        cantidad = float(x["Cantidad"])
        if not producto.endswith("(kg)") and not cantidad.is_integer():
            raise ValueError(f"{producto}: las unidades deben ser un número entero.")
        pedidos[producto] = pedidos.get(producto, 0.0) + cantidad

    filas = []
    for producto, cantidad in pedidos.items():
        unidad = "kg" if producto.endswith("(kg)") else "unidades"
        en_casa = float(existencias.get(producto, 0))
        comprar = fc.redondear_compra(fc.descontar_existencias(cantidad, en_casa), unidad)
        precio = PRECIOS_OTROS[producto]
        filas.append({"Producto": producto, "Unidad": unidad, "Necesito": cantidad,
                      "En casa": en_casa, "Comprar": comprar,
                      "Precio": precio, "Subtotal": fc.calcular_subtotal(comprar, precio)})
    return _sumar_filas(df, total, presupuesto, filas)


def _sumar_filas(df, total, presupuesto, filas):
    """Agrega filas nuevas a la lista y recalcula total y presupuesto."""
    if not filas:
        return df, total, fc.evaluar_presupuesto(total, presupuesto)
    nuevas = pd.DataFrame(filas)
    df = nuevas if df.empty else pd.concat([df, nuevas], ignore_index=True)
    total = fc.calcular_total([total] + [f["Subtotal"] for f in filas])
    return df, total, fc.evaluar_presupuesto(total, presupuesto)


def agregar_estimados(df, total, presupuesto, seleccion, escenario, integrantes, existencias=None):
    """Otros productos CON consumo estimado (consumo_otros.py): calcula cuánto necesita el hogar
    igual que con los productos del catálogo (Jazmin): c * x, menos la despensa, redondeado hacia arriba."""
    existencias = existencias or {}
    if escenario not in ESCENARIOS:
        raise ValueError(f"Escenario desconocido: {escenario!r}.")
    if integrantes < 1:
        raise ValueError("El hogar debe tener al menos 1 integrante.")
    col = ESCENARIOS.index(escenario)
    filas = []
    for producto in dict.fromkeys(seleccion):  # sin repetidos
        if producto not in CONSUMO_OTROS or producto not in PRECIOS_OTROS:
            raise ValueError(f"No hay una estimación de consumo para {producto}.")
        unidad = "kg" if producto.endswith("(kg)") else "unidades"
        necesaria = round(fc.calcular_cantidad_semanal(CONSUMO_OTROS[producto][col], integrantes), 4)
        en_casa = float(existencias.get(producto, 0))
        comprar = fc.redondear_compra(fc.descontar_existencias(necesaria, en_casa), unidad)
        precio = PRECIOS_OTROS[producto]
        filas.append({"Producto": producto, "Unidad": unidad, "Necesito": necesaria,
                      "En casa": en_casa, "Comprar": comprar,
                      "Precio": precio, "Subtotal": fc.calcular_subtotal(comprar, precio)})
    return _sumar_filas(df, total, presupuesto, filas)


def despensa_otros(filas, actual):
    """Convierte la tabla de otros productos en {producto: cantidad}.
    Las filas borradas quedan en 0."""
    stock = {p: 0.0 for p in actual if p in PRECIOS_OTROS}
    vistos = set()
    for x in filas:
        p, c = x["Producto"], x["Cantidad"]
        if (pd.isna(p) or not p) and pd.isna(c):
            continue
        if p not in PRECIOS_OTROS or pd.isna(c) or c < 0:
            raise ValueError("En cada fila elige un producto y anota la cantidad.")
        if p in vistos:
            raise ValueError(f"{p} está repetido. Déjalo en una sola fila.")
        if p.endswith("(unid.)") and not float(c).is_integer():
            raise ValueError(f"{p}: las unidades deben ser un número entero.")
        vistos.add(p)
        stock[p] = float(c)
    return stock


def comparar(integrantes, precios):
    """Usa las matrices de Dafne. Devuelve (matriz por persona, matriz del hogar, costo por escenario)."""
    base = mf.crear_matriz_consumo()
    hogar = mf.matriz_del_hogar(integrantes)
    costos = mf.costo_por_escenario(hogar, precios)
    return base, hogar, costos


def tabla_matriz(matriz):
    columnas = [f"{nombre(p)} ({abrev(p)})" for p in PRODUCTOS]
    return pd.DataFrame(matriz, index=[e.capitalize() for e in ESCENARIOS], columns=columnas)
