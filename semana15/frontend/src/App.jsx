import { useEffect, useState } from 'react';
import Login from './pages/Login';
import MisPedidos from './pages/MisPedidos';
import ProductosPage from './pages/ProductosPage';
import './App.css';
import './cafe.css';

export default function App() {
  const [sesion, setSesion] = useState(() => Boolean(sessionStorage.getItem('cafe_token')));
  const [vista, setVista] = useState('pedidos');
  function salir() {
    sessionStorage.removeItem('cafe_token');
    setSesion(false);
    setVista('pedidos');
  }
  useEffect(() => {
    window.addEventListener('cafe:logout', salir);
    return () => window.removeEventListener('cafe:logout', salir);
  }, []);
  if (!sesion) return <Login onLogin={() => setSesion(true)} />;
  return <main className="cafe-app">
    <header className="cafe-header"><strong>Café Andino</strong><span>LABORATORIO 15</span><button onClick={salir}>Cerrar sesión</button></header>
    <nav className="cafe-nav"><button aria-pressed={vista === 'pedidos'} onClick={() => setVista('pedidos')}>Mis pedidos</button><button aria-pressed={vista === 'productos'} onClick={() => setVista('productos')}>Catálogo</button></nav>
    {vista === 'pedidos' ? <MisPedidos /> : <section><h2>Catálogo de productos</h2><ProductosPage /></section>}
  </main>;
}
