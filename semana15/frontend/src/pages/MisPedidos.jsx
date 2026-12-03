import { useEffect, useState } from 'react';
import api from '../api';

export default function MisPedidos() {
  const [pedidos, setPedidos] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  useEffect(() => {
    let activo = true;
    api.get('/pedidos/').then(({ data }) => {
      if (activo) setPedidos(data);
    }).catch(() => { if (activo) setError('No se pudieron obtener los pedidos.'); })
      .finally(() => { if (activo) setCargando(false); });
    return () => { activo = false; };
  }, []);
  return <section className="cafe-pedidos">
    <h2>Mis pedidos</h2><p>Historial de pedidos autorizados para tu cuenta.</p>
    {cargando && <p>Cargando pedidos...</p>}
    {error && <p role="alert" className="error">{error}</p>}
    {!cargando && !error && pedidos.length === 0 && <p>No tienes pedidos registrados.</p>}
    {pedidos.length > 0 && <div className="cafe-table"><table><thead><tr><th>Pedido</th><th>Cliente</th><th>Fecha</th><th>Estado</th><th>Productos</th><th>Total</th></tr></thead><tbody>
      {pedidos.map(p => <tr key={p.id}><td>#{p.id}</td><td>{p.cliente}</td><td>{new Date(p.fecha).toLocaleString('es-PE')}</td><td>{p.estado}</td><td>{p.detalles.map(d => `${d.producto} × ${d.cantidad}`).join(', ')}</td><td>S/ {p.total}</td></tr>)}
    </tbody></table></div>}
  </section>;
}
