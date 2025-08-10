import { useState } from "react";
import SearchBar from "./components/SearchBar";
import ResultsList from "./components/ResultsList";
import { search } from "./api";

export default function App(){
  const [results, setResults] = useState([]);
  const [meta, setMeta] = useState(null);
  const [loading, setLoading] = useState(false);

  async function doSearch(q){
    if(!q) return;
    setLoading(true);
    const res = await search(q, 1, 20);
    setResults(res.results || []);
    setMeta({ total: res.total, page: res.page, per_page: res.per_page });
    setLoading(false);
  }

  return (
    <div className="container">
      <h1>YouTube Transcript Search</h1>
      <SearchBar onSearch={doSearch} />
      {loading ? <p>Searching…</p> : <ResultsList results={results} />}
      {meta && <p>Found {meta.total} matches</p>}
    </div>
  );
}
