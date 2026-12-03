import { useState } from 'react';
import api from '../api';

export default function Login({ onLogin }) {
  const [usuario, setUsuario] = useState('');
  const [clave, setClave] = useState('');
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(false);
  async function entrar(e) {
    e.preventDefault();
    setError('');
    setCargando(true);
    try {
      const { data } = await api.post('/login/', { username: usuario, password: clave });
      sessionStorage.setItem('cafe_token', data.token);
      onLogin();
    } catch (err) {
      setError(err.response?.status === 400 ? 'Usuario o contraseña incorrectos.' : 'No se pudo iniciar sesión. Revisa el servidor.');
    } finally { setCargando(false); }
  }
  return <main className="cafe-login">
    <div className="cafe-intro"><span>CAFÉ ANDINO / LAB 15</span><h1>Tu café, tus pedidos.</h1><p>Accede de forma segura a tu cuenta y consulta tus compras.</p></div>
    <form className="cafe-form" onSubmit={entrar}>
      <h2>Iniciar sesión</h2><p>Ingresa tus credenciales.</p>
      <label htmlFor="usuario">Usuario</label><input id="usuario" autoComplete="username" value={usuario} onChange={e => setUsuario(e.target.value)} required />
      <label htmlFor="clave">Contraseña</label><input id="clave" type="password" autoComplete="current-password" value={clave} onChange={e => setClave(e.target.value)} required />
      {error && <p role="alert" className="error">{error}</p>}
      <button type="submit" disabled={cargando} className="cafe-primary">{cargando ? 'Ingresando…' : 'Ingresar'}</button>
    </form>
  </main>;
}
