import { useCallback, useEffect, useState } from "react";
import { api, price, total, rupees } from "./api";
import { AddProduct, EditProduct, Login } from "./Forms.jsx";

export default function App() {
  const [token, setToken] = useState(() => sessionStorage.getItem("token"));
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [cart, setCart] = useState({});
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [page, setPage] = useState("shop");
  const [isAdmin, setIsAdmin] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  const logout = useCallback(() => {
    sessionStorage.removeItem("token");
    setToken(null);
    setOrders([]);
    setCart({});
    setPage("shop");
    setIsAdmin(false);
  }, []);

  const fail = useCallback((err) => {
    if (err.status === 401) logout();
    setMessage(err.message);
  }, [logout]);

  const refresh = useCallback(async () => {
  try {
    setProducts(await api("/products?limit=100"));
    if (token) {
      setOrders(await api("/orders", { token }));
      setIsAdmin((await api("/auth/me", { token })).is_admin);
    }
  } catch (err) {
    fail(err);
  }
}, [token, fail]);

  useEffect(() => { refresh(); }, [refresh]);

  function login(value) {
    sessionStorage.setItem("token", value);
    setToken(value);
  }

  const setQty = (id, qty) =>
    setCart((c) => {
      const next = { ...c, [id]: qty };
      if (qty <= 0) delete next[id];
      return next;
    });

  async function send(path, options, done) {
    setBusy(true);
    try {
      await api(path, { token, method: "POST", ...options });
      if (!options.keepCart) setCart({});
      setMessage(done);
    } catch (err) {
      fail(err);
    }
    await refresh();
    setBusy(false);
  }

  const find = (id) => products.find((p) => p.id === Number(id));
  const lines = Object.entries(cart).filter(([id]) => find(id));
  const cartTotal = lines.reduce((sum, [id, q]) => sum + price(find(id)) * q, 0);


  if (!token) {
  return (
    <div className="login-page">
      <h1>Techkart</h1>
      <Login onLogin={login} notify={setMessage} />
      <p className="message" role="status">{message}</p>
    </div>
  );
}


  return (
    <>
      <header>
  <h1>TechKart</h1>
  <button className="menu-toggle" aria-label="Open menu" aria-expanded={menuOpen}
    onClick={() => setMenuOpen(true)}>☰</button>

  {menuOpen && <div className="backdrop" onClick={() => setMenuOpen(false)} />}

  <nav className={menuOpen ? "open" : ""} onClick={() => setMenuOpen(false)}>
    <button className="menu-close" aria-label="Close menu">✕</button>
    <button className="plain" onClick={() => setPage("shop")}>Products</button>
    <button className="plain" onClick={() => setPage("cart")}>
      Cart ({Object.values(cart).reduce((a, b) => a + b, 0)})
    </button>
    <button className="plain" onClick={() => setPage("orders")}>Orders</button>
    {isAdmin && <button className="plain" onClick={() => setPage("admin")}>Add product</button>}
    <button className="plain" onClick={() => { logout(); setMessage(""); }}>Log out</button>
  </nav>
</header>
      <p className="message" role="status">{message}</p>
      <main>
        {page === "admin" && isAdmin && (
  <section>
    <AddProduct token={token} onAdded={refresh} notify={setMessage} />
  </section>
)}


        {page === "shop" && (
        <section>
          <h2>Products</h2>
          {!products.length && <p>No products yet. Log in as an admin to add one.</p>}
          
          <ul className="grid">
  {products.map((p) => (
    <li key={p.id} className="product">
      <h3>{p.name}</h3>
      <span className="tag">{rupees(price(p))}</span>
      <p>{p.stock ? `${p.stock} in stock` : "Sold out"}</p>
      <button disabled={(cart[p.id] || 0) >= Math.min(p.stock, 1000)}
        onClick={() => setQty(p.id, (cart[p.id] || 0) + 1)}>Add to cart</button>

      {isAdmin && <EditProduct token={token} product={p} onSaved={refresh} notify={setMessage} />}

      {isAdmin && (
        <button className="plain" disabled={busy}
          onClick={() => {
            if (window.confirm(`Delete ${p.name}?`)) {
              setQty(p.id, 0);
              send(`/products/${p.id}`, { method: "DELETE", keepCart: true }, "Product deleted.");
            }
          }}>
          Delete
        </button>
      )}
    </li>
  ))}
</ul>
</section>
        )}



{page === "cart" && (
  <section className="cart-page">
    <h2>Cart</h2>
    {!lines.length && <p>Your cart is empty.</p>}
    {lines.map(([id, q]) => (
      <div className="row" key={id}>
        <span>{find(id).name} × {q}, {rupees(price(find(id)) * q)}</span>
        <button className="plain" onClick={() => setQty(id, q - 1)}>Remove one</button>
      </div>
    ))}
    {lines.length > 0 && (
      <button disabled={busy} onClick={() => send("/orders", {
        json: { items: lines.map(([id, q]) => ({ product_id: Number(id), quantity: q })) },
      }, "Order placed.")}>
        Place order for {rupees(cartTotal)}
      </button>
    )}
  </section>
)}

        {page === "orders" && (
  <aside>
    <h2>Your orders</h2>
    {!orders.length && <p>No orders yet.</p>}
    {[...orders].reverse().map((o) => (
      <div className="order" key={o.id}>
        <div className="row">
          <strong>Order {o.id}, {rupees(total(o))}</strong>
          <span>{o.status}</span>
        </div>
        <p>{o.items.map((i) => `${find(i.product_id)?.name ?? `Product ${i.product_id}`} × ${i.quantity}`).join(", ")}</p>
        {o.status === "placed" && (
          <button className="plain" disabled={busy}
            onClick={() => send(`/orders/${o.id}/cancel`, { keepCart: true }, "Order cancelled.")}>
            Cancel order
          </button>
        )}
      </div>
    ))}
  </aside>
)}
      </main>
    </>
  );
}
