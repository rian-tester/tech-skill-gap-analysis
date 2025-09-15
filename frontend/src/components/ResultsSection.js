export default function ResultsSection({ analysisData, onNewAnalysis }) {
  return (
    <section className="results-section">
      <div className="results-header">
        <h2>Analysis Complete</h2>
        <button className="btn-secondary" onClick={onNewAnalysis}>
          <i className="fas fa-plus"></i>
          New Analysis
        </button>
      </div>
      
      <div className="results-container">
        <div className="result-card">
          <h3>Results</h3>
          <pre>{JSON.stringify(analysisData, null, 2)}</pre>
        </div>
      </div>
    </section>
  )
}
