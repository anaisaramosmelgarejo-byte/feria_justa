"""Pruebas de integración (Ana): logica.py conectando catalogo, funciones_calculo y matrices_feria."""
import os
import re
import tempfile
import unittest

import db
import logica as lg
from precios_otros import PRECIOS_OTROS


class TestIntegracion(unittest.TestCase):
    def test_lista_basica(self):
        # Ejemplo de la explicación matemática: 4 personas, medio, 3 manzanas en casa
        df, total, ev = lg.calcular_lista(["manzanas", "zanahorias"], "medio", 4,
                                          {"manzanas": 3}, {"manzanas": 300, "zanahorias": 1200}, 5000)
        self.assertEqual(total, 3420)
        self.assertTrue(ev["alcanza"])
        self.assertEqual(ev["diferencia"], 1580)
        self.assertEqual(list(df["Comprar"]), [5, 1.6])

    def test_stock_cubre_todo(self):
        df, total, ev = lg.calcular_lista(["manzanas"], "bajo", 2, {"manzanas": 50}, {"manzanas": 300}, 1000)
        self.assertEqual(total, 0)
        self.assertEqual(df["Comprar"].iloc[0], 0)

    def test_entrada_invalida(self):
        with self.assertRaises(ValueError):
            lg.calcular_lista(["manzanas"], "medio", 0, {}, {"manzanas": 300}, 1000)

    def test_comparar(self):
        base, hogar, costos = lg.comparar(2, lg.PRECIOS_BASE)
        self.assertEqual(len(costos), 3)
        self.assertLess(costos[0], costos[2])

    def test_categorias_cubren_productos(self):
        self.assertEqual(sorted(lg.productos_de(lg.CATEGORIAS)), sorted(lg.PRODUCTOS))


class TestExtras(unittest.TestCase):
    def _lista(self):
        # 2 personas, consumo medio: 4 manzanas x $300 = $1.200
        return lg.calcular_lista(["manzanas"], "medio", 2, {}, {"manzanas": 300}, 10000)

    def test_extra_se_suma_al_total(self):
        df, total, ev = self._lista()
        df, total, ev = lg.agregar_extras(df, total, 10000,
                                          [{"Producto": "Cebolla blanca (kg)", "Cantidad": 2.0}])
        self.assertEqual(len(df), 2)
        self.assertEqual(total, 3200)  # 1.200 + 2 kg x $1.000
        self.assertEqual(ev["diferencia"], 6800)

    def test_solo_extras_sin_productos_normales(self):
        df, total, ev = lg.calcular_lista([], "medio", 2, {}, {}, 5000)
        df, total, ev = lg.agregar_extras(df, total, 5000,
                                          [{"Producto": "Cebolla blanca (kg)", "Cantidad": 3.0}])
        self.assertEqual(len(df), 1)
        self.assertEqual(total, 3000)

    def test_extra_descuenta_despensa(self):
        df, total, _ = lg.calcular_lista([], "medio", 2, {}, {}, 5000)
        df, total, _ = lg.agregar_extras(df, total, 5000,
                                         [{"Producto": "Cebolla blanca (kg)", "Cantidad": 3.0}],
                                         {"Cebolla blanca (kg)": 1.0})
        self.assertEqual(df["Comprar"].iloc[0], 2)
        self.assertEqual(df["En casa"].iloc[0], 1)
        self.assertEqual(total, 2000)

    def test_extra_cubierto_por_despensa(self):
        df, total, _ = lg.calcular_lista([], "medio", 2, {}, {}, 5000)
        df, total, _ = lg.agregar_extras(df, total, 5000,
                                         [{"Producto": "Acelga (unid.)", "Cantidad": 2.0}],
                                         {"Acelga (unid.)": 5.0})
        self.assertEqual(df["Comprar"].iloc[0], 0)
        self.assertEqual(total, 0)

    def test_extras_repetidos_se_suman(self):
        df, total, _ = lg.calcular_lista([], "medio", 2, {}, {}, 5000)
        df, total, _ = lg.agregar_extras(df, total, 5000,
                                         [{"Producto": "Cebolla blanca (kg)", "Cantidad": 2.0},
                                          {"Producto": "Cebolla blanca (kg)", "Cantidad": 3.0}],
                                         {"Cebolla blanca (kg)": 3.0})
        self.assertEqual(len(df), 1)
        self.assertEqual(total, 2000)

    def test_caso_del_video(self):
        # 3 personas, consumo medio. Despensa: tomate 1,5 kg, palta 6, cebolla blanca 1 kg.
        despensa = {"manzanas": 2.0, "platanos": 6.0, "zanahorias": 0.7,
                    "tomates": 1.5, "paltas": 6.0, "Cebolla blanca (kg)": 1.0}
        productos = ["manzanas", "platanos", "zanahorias", "tomates", "paltas"]
        precios = {p: lg.PRECIOS_BASE[p] for p in productos}
        df, total, ev = lg.calcular_lista(productos, "medio", 3,
                                          {p: despensa.get(p, 0.0) for p in productos}, precios, 15000)
        df, total, ev = lg.agregar_extras(df, total, 15000,
                                          [{"Producto": "Cebolla blanca (kg)", "Cantidad": 1.0},
                                           {"Producto": "Lechuga (Costina / Escarola) (unid.)", "Cantidad": 1.0}],
                                          despensa)
        self.assertEqual(total, 2980)          # antes salía 3.980 (cebolla blanca cobrada de más)
        self.assertEqual(ev["diferencia"], 12020)
        cebolla = df[df["Producto"] == "Cebolla blanca (kg)"].iloc[0]
        self.assertEqual(cebolla["Comprar"], 0)

    def test_extras_invalidos(self):
        df, total, _ = self._lista()
        for malo in ({"Producto": "Pizza", "Cantidad": 1.0},
                     {"Producto": "Cebolla blanca (kg)", "Cantidad": 0},
                     {"Producto": "Acelga (unid.)", "Cantidad": 1.5}):
            with self.assertRaises(ValueError):
                lg.agregar_extras(df, total, 10000, [malo])


class TestDespensaOtros(unittest.TestCase):
    def test_fila_borrada_queda_en_cero(self):
        actual = {"Cebolla blanca (kg)": 2.0, "manzanas": 5.0}
        self.assertEqual(lg.despensa_otros([], actual), {"Cebolla blanca (kg)": 0.0})

    def test_guarda_cantidad(self):
        r = lg.despensa_otros([{"Producto": "Acelga (unid.)", "Cantidad": 3.0}], {})
        self.assertEqual(r, {"Acelga (unid.)": 3.0})

    def test_fila_vacia_se_ignora(self):
        self.assertEqual(lg.despensa_otros([{"Producto": None, "Cantidad": float("nan")}], {}), {})

    def test_errores(self):
        casos = [
            [{"Producto": "Cebolla blanca (kg)", "Cantidad": 1.0}] * 2,       # repetido
            [{"Producto": "Acelga (unid.)", "Cantidad": 1.5}],                # unidades decimales
            [{"Producto": "Cebolla blanca (kg)", "Cantidad": float("nan")}],  # falta cantidad
            [{"Producto": "Pizza", "Cantidad": 1.0}],                         # producto desconocido
        ]
        for filas in casos:
            with self.assertRaises(ValueError):
                lg.despensa_otros(filas, {})


class TestFormato(unittest.TestCase):
    def test_cantidad_txt(self):
        self.assertEqual(lg.cantidad_txt(1.6, "zanahorias"), "1,6 kg")
        self.assertEqual(lg.cantidad_txt(5, "manzanas"), "5 unid.")
        self.assertEqual(lg.cantidad_txt(2.0, "Cebolla blanca (kg)"), "2 kg")
        self.assertEqual(lg.cantidad_txt(3, "Acelga (unid.)"), "3 unid.")

    def test_precios_otros_coherentes(self):
        for nombre, precio in PRECIOS_OTROS.items():
            self.assertTrue(nombre.endswith(("(kg)", "(unid.)")), nombre)
            self.assertGreater(precio, 0)
        self.assertFalse(set(PRECIOS_OTROS) & set(lg.PRODUCTOS))

    def test_tabla_matriz(self):
        base, _, _ = lg.comparar(1, lg.PRECIOS_BASE)
        self.assertEqual(lg.tabla_matriz(base).shape, (len(lg.ESCENARIOS), len(lg.PRODUCTOS)))


class TestBaseDeDatos(unittest.TestCase):
    def setUp(self):
        # Base temporal: no toca tu feria_justa.db real
        self.tmp = tempfile.TemporaryDirectory()
        self._original = db.DB
        db.DB = os.path.join(self.tmp.name, "prueba.db")
        db.crear_tablas()

    def tearDown(self):
        db.DB = self._original
        self.tmp.cleanup()

    def _usuario(self, nombre, clave):
        db.registrar_usuario(nombre, clave)
        return db.iniciar_sesion(nombre, clave)

    def test_registro_y_login(self):
        db.registrar_usuario("ana", "clave123")
        self.assertIsNotNone(db.iniciar_sesion("ana", "clave123"))
        self.assertIsNone(db.iniciar_sesion("ana", "otra"))
        self.assertIsNone(db.iniciar_sesion("nadie", "clave123"))

    def test_usuario_duplicado_y_clave_corta(self):
        db.registrar_usuario("ana", "clave123")
        with self.assertRaises(ValueError):
            db.registrar_usuario("ana", "clave123")
        with self.assertRaises(ValueError):
            db.registrar_usuario("beto", "abc")

    def test_guardar_despensa_no_borra_otros_productos(self):
        uid = self._usuario("ana", "clave123")
        db.guardar_despensa(uid, {"manzanas": 3.0})
        db.guardar_despensa(uid, {"platanos": 6.0})
        self.assertEqual(db.obtener_despensa(uid), {"manzanas": 3.0, "platanos": 6.0})

    def test_compra_suma_a_la_despensa(self):
        uid = self._usuario("ana", "clave123")
        db.registrar_compra(uid, [{"producto": "manzanas", "kg": 5, "subtotal": 1500}], 1500)
        db.registrar_compra(uid, [{"producto": "manzanas", "kg": 2, "subtotal": 600}], 600)
        self.assertEqual(db.obtener_despensa(uid), {"manzanas": 7.0})
        compras = db.historial(uid)
        self.assertEqual(len(compras), 2)
        self.assertEqual(len(db.detalle_compra(uid, compras[-1]["id"])), 1)

    def test_fecha_con_formato_y_hora_de_chile(self):
        uid = self._usuario("ana", "clave123")
        db.registrar_compra(uid, [{"producto": "manzanas", "kg": 1, "subtotal": 200}], 200)
        self.assertRegex(db.historial(uid)[0]["fecha"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")

    def test_usuarios_no_comparten_despensa(self):
        a, b = self._usuario("ana", "clave123"), self._usuario("beto", "clave456")
        db.guardar_despensa(a, {"manzanas": 3.0})
        self.assertEqual(db.obtener_despensa(b), {})

    def test_detalle_solo_del_dueno(self):
        a, b = self._usuario("ana", "clave123"), self._usuario("beto", "clave456")
        db.registrar_compra(a, [{"producto": "manzanas", "kg": 1, "subtotal": 200}], 200)
        compra_id = db.historial(a)[0]["id"]
        self.assertEqual(len(db.detalle_compra(a, compra_id)), 1)
        self.assertEqual(db.detalle_compra(b, compra_id), [])


if __name__ == "__main__":
    unittest.main()
