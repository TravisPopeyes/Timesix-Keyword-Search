export default function ResultsList({ results }){
  if(!results || results.length===0) return <p>No results</p>;
  return (
    <ul className="results">
      {results.map(r => (
        <li key={r.id}>
          <img src={r.thumbnail} alt="" width="160" />
          <div>
            <a href={`https://youtu.be/${r.id}`} target="_blank" rel="noreferrer"><h3>{r.title}</h3></a>
            <p dangerouslySetInnerHTML={{__html: r.snippet ? r.snippet.replace(/</g,'&lt;') : ''}} />
          </div>
        </li>
      ))}
    </ul>
  );
}
