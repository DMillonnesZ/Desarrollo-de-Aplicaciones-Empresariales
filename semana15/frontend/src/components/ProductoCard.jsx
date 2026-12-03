// Semana 14, Ejercicio 7: tarjeta de un producto de la cafetería (nombre, precio, stock y categoría).
function ProductoCard({ producto, onComprar }) {
  const sinStock = producto.stock === 0 || !producto.activo;

  return (
    <div className="tarjeta">
      <strong>{producto.nombre}</strong>
      <div>Categoría: {producto.categoria_nombre}</div>
      <div>Precio: S/ {producto.precio.toFixed(2)}</div>
      <div>Stock: {producto.stock}</div>
      {onComprar && (
        <button className="boton" disabled={sinStock} onClick={() => onComprar(producto)}>
          {sinStock ? "Agotado" : "Comprar 1"}
        </button>
      )}
    </div>
  );
}

export default ProductoCard;
