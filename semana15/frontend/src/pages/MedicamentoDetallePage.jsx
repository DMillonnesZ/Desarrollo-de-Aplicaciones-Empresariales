import { useEffect, useState } from "react";
import api from "../api";
import { adaptarMedicamento, mensajesDeError } from "../adaptadores";

// Semana 14, Ejercicio 12 (Parte 2): pantalla de detalle (ruta prevista /medicamentos/:id).
// Pide UN registro con GET /api/medicamentos/<id>/ y muestra carga, error y 404.
function MedicamentoDetallePage({ id, onVolver }) {
  const [medicamento, setMedicamento] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelado = false;

    async function cargar() {
      setCargando(true);
      setError("");
      try {
        const respuesta = await api.get(`/medicamentos/${id}/`);
        if (!cancelado) setMedicamento(adaptarMedicamento(respuesta.data));
      } catch (err) {
        console.error("No se pudo cargar el medicamento:", err);
        if (!cancelado) setError(mensajesDeError(err).join(" "));
      } finally {
        if (!cancelado) setCargando(false);
      }
    }

    cargar();
    return () => {
      cancelado = true;
    };
  }, [id]);

  return (
    <section>
      <button className="boton boton-gris" onClick={onVolver}>
        ← Volver al listado
      </button>

      {cargando && <p>Cargando detalle...</p>}
      {error && <p className="error">{error}</p>}

      {medicamento && (
        <div className="tarjeta">
          <strong>{medicamento.nombre}</strong>
          <div>Código: #{medicamento.id}</div>
          <div>Descripción: {medicamento.descripcion || "Sin descripción"}</div>
          <div>Precio unitario: S/ {medicamento.precio_unitario.toFixed(2)}</div>
          <div>Stock disponible: {medicamento.stock}</div>
        </div>
      )}
    </section>
  );
}

export default MedicamentoDetallePage;
