import { useEffect, useState } from "react";
import api from "../api";
import { mensajesDeError } from "../adaptadores";
import ProductoCard from "../components/ProductoCard";

// Semana 14, Ejercicio 7: pantalla /productos. Pide la lista a la API (GET /api/productos/)
// y dibuja un ProductoCard por cada producto. Ejercicio 8: botón "Comprar 1" que llama a
// POST /api/pedidos/crear/ (el servidor toma el precio, descuenta stock y calcula el total).
function ProductosPage() {
  const [productos, setProductos] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [buscar, setBuscar] = useState("");
  const [mensaje, setMensaje] = useState("");
  const [recarga, setRecarga] = useState(0); // al cambiar, vuelve a pedir la lista

  useEffect(() => {
    let cancelado = false;

    async function cargar() {
      setCargando(true);
      setError("");
      try {
        const respuesta = await api.get("/productos/", { params: { search: buscar } });
        if (!cancelado) {
          // DRF entrega los decimales como texto ("6.50"): se convierten a número.
          setProductos(respuesta.data.map((p) => ({ ...p, precio: Number(p.precio) })));
        }
      } catch (err) {
        console.error("No se pudo cargar el catálogo:", err);
        if (!cancelado) setError(mensajesDeError(err).join(" "));
      } finally {
        if (!cancelado) setCargando(false);
      }
    }

    cargar();
    return () => {
      cancelado = true;
    };
  }, [buscar, recarga]);

  const comprar = async (producto) => {
    setMensaje("");
    try {
      // Solo se envían producto y cantidad: el precio lo toma el servidor de la base de datos.
      const respuesta = await api.post("/pedidos/crear/", {
        cliente: 1,
        items: [{ producto: producto.id, cantidad: 1 }],
      });
      setMensaje(
        `Pedido #${respuesta.data.id} ${respuesta.data.estado}: total S/ ${respuesta.data.total}`
      );
      setRecarga((n) => n + 1); // refresca el stock
    } catch (err) {
      setMensaje(mensajesDeError(err).join(" "));
    }
  };

  return (
    <section>
      <input
        type="search"
        placeholder="Buscar producto o categoría..."
        value={buscar}
        onChange={(e) => setBuscar(e.target.value)}
      />

      {mensaje && <p className="aviso">{mensaje}</p>}
      {cargando && <p>Cargando productos...</p>}
      {error && <p className="error">{error}</p>}
      {!cargando && !error && productos.length === 0 && <p>No hay productos.</p>}

      {productos.map((p) => (
        <ProductoCard key={p.id} producto={p} onComprar={comprar} />
      ))}
    </section>
  );
}

export default ProductosPage;
