import { useEffect, useState } from "react";
import api from "../api";
import { adaptarMedicamento, mensajesDeError } from "../adaptadores";

function MedicamentosPage({ onVerDetalle }) {
  const [medicamentos, setMedicamentos] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [buscar, setBuscar] = useState("");

  useEffect(() => {
    let cancelado = false;

    async function cargar() {
      setCargando(true);
      setError("");
      try {
        const respuesta = await api.get("/medicamentos/", { params: { search: buscar } });
        if (!cancelado) setMedicamentos(respuesta.data.map(adaptarMedicamento));
      } catch (err) {
        console.error("No se pudo cargar la lista de medicamentos:", err);
        if (!cancelado) setError(mensajesDeError(err).join(" "));
      } finally {
        if (!cancelado) setCargando(false);
      }
    }

    cargar();
    return () => {
      cancelado = true;
    };
  }, [buscar]);

  return (
    <section>
      <input
        type="search"
        placeholder="Buscar medicamento..."
        value={buscar}
        onChange={(e) => setBuscar(e.target.value)}
      />

      {cargando && <p>Cargando medicamentos...</p>}
      {error && <p className="error">{error}</p>}
      {!cargando && !error && medicamentos.length === 0 && <p>No hay medicamentos.</p>}

      {medicamentos.map((m) => (
        <div className="tarjeta" key={m.id}>
          <strong>{m.nombre}</strong>
          <div>Precio: S/ {m.precio_unitario.toFixed(2)}</div>
          <div>Stock: {m.stock}</div>
          <button className="boton" onClick={() => onVerDetalle(m.id)}>
            Ver detalle
          </button>
        </div>
      ))}
    </section>
  );
}

export default MedicamentosPage;
