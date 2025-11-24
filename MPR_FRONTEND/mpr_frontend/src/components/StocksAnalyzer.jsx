import React, { useState } from 'react'
import { analyzeStock } from '../services/api'

const StockAnalyzer = () => {
  const [symbol, setSymbol] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleAnalyze = async (e) => {
  e.preventDefault()
  if (!symbol.trim()) return

  setLoading(true)
  setError('')
  try {
    const result = await analyzeStock({
      symbol: symbol.toUpperCase(),
      analysis_type: 'comprehensive' // or 'technical', 'fundamental', etc.
    })
    setAnalysis(result)
  } catch (err) {
    setError('Failed to analyze stock. Please try again.')
    console.error('Stock analysis error:', err)
  } finally {
    setLoading(false)
  }
}

  return (
    <>
    <div className="candles-container">
      <div className="candle green"></div>
      <div className="candle red"></div>
      <div className="candle green"></div>
      <div className="candle red"></div>
      <div className="candle green"></div>
      <div className="candle red"></div>
    </div><div className="container">
        <div className="card">
          <h2>Stock Analyzer</h2>
          <p>Get comprehensive analysis for any stock symbol</p>

          <form onSubmit={handleAnalyze} style={{ marginBottom: '30px' }}>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center', flexWrap: 'wrap' }}>
              <input
                type="text"
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
                placeholder="Enter stock symbol (e.g., AAPL, TSLA)"
                style={{
                  padding: '12px',
                  border: '2px solid #ddd',
                  borderRadius: '8px',
                  fontSize: '16px',
                  minWidth: '200px',
                  flex: '1'
                }}
                required />
              <button type="submit" className="btn" disabled={loading}>
                {loading ? 'Analyzing...' : 'Analyze Stock'}
              </button>
            </div>
          </form>

          {error && <div className="error">{error}</div>}

          {loading && <div className="loading">Analyzing stock data...</div>}

          {analysis && analysis.data && (
            <div style={{ marginTop: '30px' }}>
              <h3>
                Analysis for {analysis.data.symbol} — {analysis.data.company_name}
              </h3>

        
              <div style={{
                padding: '25px',
                borderRadius: '16px',
                textAlign: 'center',
                fontSize: '2.2em',
                fontWeight: 'bold',
                margin: '20px 0',
                background: analysis.data.recommendation?.includes('BUY') ? '#d4edda' :
                  analysis.data.recommendation?.includes('SELL') ? '#f8d7da' : '#fff3cd',
                color: analysis.data.recommendation?.includes('BUY') ? '#155724' :
                  analysis.data.recommendation?.includes('SELL') ? '#721c24' : '#856404',
              }}>
                {analysis.data.recommendation}
                {' • '} {analysis.data.confidence_score}% Confidence
                {analysis.data.ai_enhanced && ' ✨ AI Enhanced'}
              </div>

            
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '20px', marginBottom: '30px' }}>
                <div style={{ background: '#f8f9fa', padding: '20px', borderRadius: '12px', textAlign: 'center' }}>
                  <strong style={{ fontSize: '1.1em', color: '#555' }}>Current Price</strong>
                  <div style={{ fontSize: '2.2em', fontWeight: 'bold', margin: '10px 0' }}>
                    KES {analysis.data.current_price}
                  </div>
                  <div style={{
                    fontSize: '1.3em',
                    color: analysis.data.percent_change >= 0 ? 'green' : 'red',
                    fontWeight: 'bold'
                  }}>
                    {analysis.data.percent_change >= 0 ? '+' : ''}{analysis.data.percent_change}%
                  </div>
                </div>

                <div style={{ background: '#e3f2fd', padding: '20px', borderRadius: '12px', textAlign: 'center' }}>
                  <strong style={{ color: '#1976d2' }}>Support Level</strong>
                  <div style={{ fontSize: '1.8em', fontWeight: 'bold', marginTop: '8px' }}>
                    KES {analysis.data.support_level}
                  </div>
                </div>

                <div style={{ background: '#fff3e0', padding: '20px', borderRadius: '12px', textAlign: 'center' }}>
                  <strong style={{ color: '#ff9800' }}>Resistance Level</strong>
                  <div style={{ fontSize: '1.8em', fontWeight: 'bold', marginTop: '8px' }}>
                    KES {analysis.data.resistance_level}
                  </div>
                </div>
              </div>

              {/* AI Analysis */}
              {analysis.data.technical_analysis && (
                <div style={{
                  background: 'linear-gradient(135deg, #f0f8ff, #e6f7ff)',
                  padding: '25px',
                  borderRadius: '16px',
                  borderLeft: '6px solid #1890ff',
                  lineHeight: '1.8'
                }}>
                  <strong style={{ fontSize: '1.3em', color: '#1890ff' }}>AI Technical Analysis</strong>
                  <p style={{ margin: '15px 0', whiteSpace: 'pre-wrap', fontSize: '1.05em' }}>
                    {analysis.data.technical_analysis}
                  </p>
                  <div style={{ color: '#666', fontSize: '0.9em' }}>
                    Source: {analysis.data.analysis_source} • {new Date(analysis.timestamp).toLocaleString()}
                  </div>
                </div>
              )}
            </div>
          )}     
           </div>
      </div></>
  )
}


export default StockAnalyzer