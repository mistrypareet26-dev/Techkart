import { useState } from "react";
import { api, price } from "./api";

export function Login({ onLogin, notify }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  async function submit(e) {
    e.preventDefault();
    const register = e.nativeEvent.submitter.value === "register";
    try {
      if (register) await api("/auth/register", { json: { email, password } });
      const data = await api("/auth/token", { form: { username: email, password } });
      onLogin(data.access_token);
      notify(register ? "Account created. You are logged in." : "Logged in.");
    } catch (err) {
      notify(err.message);
    }
  }

  return (
    <form onSubmit={submit}>
      <h2>Log in or register</h2>
      <label>Email<input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></label>
      <label>Password<input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} /></label>
      <button value="login">Log in</button>
      <button value="register" className="plain">Create account</button>
    </form>
  );
}

export function AddProduct({ token, onAdded, notify }) {
  async function submit(e) {
    e.preventDefault();
    const form = e.target;
    const { name, amount, stock } = Object.fromEntries(new FormData(form));
    try {
      // The API ignores whichever price field it does not use.
      await api("/products", {
        token,
        json: { name, price_rupees: +amount, price_cents: +amount, stock: +stock },
      });
      form.reset();
      notify("Product added.");
      onAdded();
    } catch (err) {
      notify(err.message);
    }
  }

  return (
    <div>
      <h2>Add a product</h2>
      <form onSubmit={submit}>
        <label>Name<input name="name" required maxLength={100} /></label>
        <label>Price in ₹<input name="amount" type="number" min="1" step="1" required /></label>
        <label>Stock<input name="stock" type="number" min="0" step="1" required /></label>
        <button>Add product</button>
      </form>
    </div>
  );
}

export function EditProduct({ token, product, onSaved, notify }) {
  async function submit(e) {
    e.preventDefault();
    const { name, amount, stock } = Object.fromEntries(new FormData(e.target));
    try {
      await api(`/products/${product.id}`, {
        token,
        method: "PUT",
        json: { name, price_rupees: +amount, price_cents: +amount, stock: +stock },
      });
      notify("Product updated.");
      onSaved();
    } catch (err) {
      notify(err.message);
    }
  }

  return (
    <details>
      <summary>Edit</summary>
      {/* The key reloads the fields when the product changes */}
      <form key={`${product.name}-${price(product)}-${product.stock}`} onSubmit={submit}>
        <label>Name<input name="name" defaultValue={product.name} required maxLength={100} /></label>
        <label>Price in ₹<input name="amount" type="number" min="1" defaultValue={price(product)} required /></label>
        <label>Stock<input name="stock" type="number" min="0" defaultValue={product.stock} required /></label>
        <button>Save changes</button>
      </form>
    </details>
  );
}