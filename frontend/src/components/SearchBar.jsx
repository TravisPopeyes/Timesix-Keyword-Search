import { useState } from "react";
export default function SearchBar({ onSearch }){
  const [q, setQ] = useState("");
  const submit = (e) => {
    e.preventDefault();
    onSearch(q);
  };
  return (
    <form onSubmit={submit} className="searchbar">
      <input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search captions..." />
      <button type="submit">Search</button>
    </form>
  );
}
