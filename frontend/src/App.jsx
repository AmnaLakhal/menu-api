import { useEffect, useState } from "react";
import { createDish, fetchMenu } from "./api";

export default function App() {
  const [menu, setMenu] = useState([]);
  const [id, setId] = useState("");
  const [name, setName] = useState("");
  const [price, setPrice] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadMenu() {
    try {
      setError("");
      const data = await fetchMenu();
      setMenu(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadMenu();
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      setError("");
      await createDish({
        id: Number(id),
        name,
        price: Number(price),
        available: true,
      });
      setId("");
      setName("");
      setPrice("");
      await loadMenu();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main style={{ maxWidth: 600, margin: "2rem auto", fontFamily: "sans-serif" }}>
      <h1>Menu</h1>
      {loading && <p>Chargement...</p>}
      {error && <p style={{ color: "crimson" }}>{error}</p>}

      <form onSubmit={handleSubmit} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <input type="number" placeholder="ID" value={id} onChange={(e) => setId(e.target.value)} required />
        <input placeholder="Nom" value={name} onChange={(e) => setName(e.target.value)} required />
        <input type="number" step="0.5" placeholder="Prix" value={price} onChange={(e) => setPrice(e.target.value)} required />
        <button type="submit">Ajouter</button>
      </form>

      <ul>
        {menu.map((item) => (
          <li key={item.id}>
            #{item.id} — {item.name} ({item.price})
          </li>
        ))}
      </ul>
    </main>
  );
}
