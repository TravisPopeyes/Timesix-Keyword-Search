const API_URL = import.meta.env.VITE_API_URL || "https://your-backend.example.com";

export async function search(q, page=1, per_page=20){
  const url = `${API_URL}/search?q=${encodeURIComponent(q)}&page=${page}&per_page=${per_page}`;
  const res = await fetch(url);
  if(!res.ok) throw new Error("Search failed");
  return res.json();
}
