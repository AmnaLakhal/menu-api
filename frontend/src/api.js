const API_URL = import.meta.env.VITE_API_URL || "https://menu-api-y4al.onrender.com";

export async function fetchMenu() {
  const res = await fetch(`${API_URL}/menu`);
  if (!res.ok) throw new Error(`Erreur GET /menu (${res.status})`);
  return res.json();
}

export async function createDish(dish) {
  const res = await fetch(`${API_URL}/menu`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(dish),
  });
  if (!res.ok) throw new Error(`Erreur POST /menu (${res.status})`);
  return res.json();
}
