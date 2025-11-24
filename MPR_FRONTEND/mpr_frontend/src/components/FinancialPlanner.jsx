import React, { useState } from 'react'
import { generateFinancialPlan } from '../services/api'
import '../App.css'

const FinancialPlanner = () => {
  const [formData, setFormData] = useState({
    goal_name: '',
    age: '',
    income: '',
    goal_amount: '',
    timeframe: '',
    risk_tolerance: 'medium'
  })
  const [plan, setPlan] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setPlan(null)

    try {
      const result = await generateFinancialPlan(formData)
      setPlan(result.data || result) // works with or without wrapper
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate plan. Check your inputs.')
    } finally {
      setLoading(false)
    }
  }

  // Safe data extraction
  const data = plan || {}
  const calc = data.calculations || {}
  const alloc = data.portfolio_allocation || {}
  const stocks = data.recommended_stocks || {}
  const milestones = data.milestones || {}
  const recs = data.recommendations || []

  return (
    <>
      <div className="candles-container">
        <div className="candle green"></div>
        <div className="candle red"></div>
        <div className="candle green"></div>
        <div className="candle red"></div>
        <div className="candle green"></div>
        <div className="candle red"></div>
      </div>

      <div className="page-container">
      <div className="glass-card" style={{ maxWidth: '1000px', margin: '0 auto', paddingTop: '50px', paddingBottom: '50px' }}>
          <h2 style={{
            paddingTop: '10px',
            fontSize: '3.2rem',
            textAlign: 'center',
            marginBottom: '20px'
          }}>
            Financial Planner
          </h2>
          <p style={{ textAlign: 'center', fontSize: '1.3rem', color: '#0b0e1aff', marginBottom: '40px' }}>
            <i>Get a personalized investment plan powered by AI</i>
          </p>

          
          <form onSubmit={handleSubmit}>
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
              gap: '25px',
              marginBottom: '30px'
            }}>
              <div>
                <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600', color: 'black' }}>Goal Name</label>
                <input
                  type="text"
                  name="goal_name"
                  value={formData.goal_name}
                  onChange={handleChange}
                  placeholder="e.g., Buying a house"
                  required
                  className="input"
                  style={{ width: '100%', padding: '14px', borderRadius: '12px', border: '2px solid #333', background: 'rgba(255,255,255,0.05)', color: 'blue' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600', color: 'black'}}>Age</label>
                <input
                  type="number"
                  name="age"
                  value={formData.age}
                  onChange={handleChange}
                  placeholder="e.g., 25"
                  required
                  className="input"
                  style={{ width: '100%', padding: '14px', borderRadius: '12px', background: 'rgba(255,255,255,0.05)', color: 'blue', border: '2px solid #333' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600', color: 'black' }}>Monthly Income (KES)</label>
                <input
                  type="number"
                  name="income"
                  value={formData.income}
                  onChange={handleChange}
                  placeholder="e.g., 200000"
                  required
                  className="input"
                  style={{ width: '100%', padding: '14px', borderRadius: '12px', background: 'rgba(255,255,255,0.05)', color: 'blue', border: '2px solid #333' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600', color: 'black' }}>Goal Amount (KES)</label>
                <input
                  type="number"
                  name="goal_amount"
                  value={formData.goal_amount}
                  onChange={handleChange}
                  placeholder="e.g., 5000000"
                  required
                  className="input"
                  style={{ width: '100%', padding: '14px', borderRadius: '12px', background: 'rgba(255,255,255,0.05)', color: 'blue', border: '2px solid #333' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600', color: 'black' }}>Timeframe (Years)</label>
                <input
                  type="number"
                  name="timeframe"
                  value={formData.timeframe}
                  onChange={handleChange}
                  placeholder="e.g., 5"
                  min="1"
                  required
                  className="input"
                  style={{ width: '100%', padding: '14px', borderRadius: '12px', background: 'rgba(255,255,255,0.05)', color: 'blue', border: '2px solid #333' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600', color: 'black' }}>Risk Tolerance</label>
                <select
                  name="risk_tolerance"
                  value={formData.risk_tolerance}
                  onChange={handleChange}
                  style={{ width: '100%', padding: '14px', borderRadius: '12px', background: 'rgba(255,255,255,0.05)', color: 'blue', border: '2px solid #333' }}
                >
                  <option value="conservative">Conservative</option>
                  <option value="moderate">Moderate</option>
                  <option value="aggressive">Aggressive</option>
                </select>
              </div>
            </div>

            <button type="submit" className="btn-primary" disabled={loading} >
              {loading ? 'Generating Your Plan...' : 'Generate Financial Plan'}
            </button>
          </form>

          {error && <div style={{ color: '#ff6b6b', marginTop: '20px', fontSize: '1.1rem' }}>{error}</div>}

          {/* PLAN RESULT — FULLY DISPLAYED */}
          {plan && (
            <div style={{ marginTop: '50px', padding: '40px', background: 'rgba(255,255,255,0.05)', borderRadius: '24px', border: '1px solid rgba(168,237,234,0.3)' }}>
              <h3 style={{ fontSize: '2.5rem', color: 'blue', textAlign: 'center', marginBottom: '30px' }}>
                Your Personalized Financial Plan
              </h3>

              {/* Top Stats */}
              <div style={{ 
                  display: 'grid', 
                  gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
                  gap: '30px', 
                  marginBottom: '40px' 
                }}>
                  <div className="glass-card" style={{ padding: '30px', textAlign: 'center' }}>
                    <p style={{ fontSize: '1.2rem', opacity: 0.9 }}>Monthly Investment Needed</p>
                    <h2 style={{ fontSize: '3rem', color: '#00ff88', margin: '10px 0' }}>
                      KES {Math.round(calc.monthly_investment_required || 0).toLocaleString()}
                    </h2>
                  </div>
                  <div className="glass-card" style={{ padding: '30px', textAlign: 'center' }}>
                    <p style={{ fontSize: '1.2rem', opacity: 0.9 }}>Expected Annual Return</p>
                    <h2 style={{ fontSize: '3rem', color: 'blue' }}>
                      {calc.expected_annual_return || '8.0%'}
                    </h2>
                  </div>
                </div>

              {/* Inflation & Total */}
              <div style={{ textAlign: 'center', marginBottom: '40px', color: 'blue' }}>
                <p>Inflation-Adjusted Goal: <strong>KES {Math.round(calc.inflation_adjusted_goal || 0).toLocaleString()}</strong></p>
                <p>Total Investment Over Period: <strong>KES {Math.round(calc.total_investment || 0).toLocaleString()}</strong></p>
              </div>

              {/* Portfolio Allocation */}
              <h4 style={{ color: 'blue', marginBottom: '20px' }}>Portfolio Allocation</h4>
              <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: '15px', marginBottom: '40px' }}>
                {Object.entries(alloc).map(([asset, pct]) => (
                  <div key={asset} style={{
                    padding: '16px 28px',
                    background: 'rgba(168,237,234,0.15)',
                    borderRadius: '50px',
                    minWidth: '140px',
                    textAlign: 'center',
                    border: '1px solid rgba(168,237,234,0.3)'
                  }}>
                    <strong style={{ color: 'blue' }}>{asset.replace('_', ' ').toUpperCase()}</strong><br />
                    <span style={{ fontSize: '1.8rem', color: '#00ff88' }}>{pct}%</span>
                  </div>
                ))}
              </div>

              {/* Recommendations */}
              <h4 style={{ color: 'black', marginBottom: '20px' }}><b>Top Recommendations</b></h4>
              <ul style={{ color: 'black', lineHeight: '2.2', fontSize: '1.1rem', maxWidth: '800px', margin: '0 auto 40px' }}>
                {recs.map((r, i) => <li key={i}>• {r}</li>)}
              </ul>

              {/* Recommended Stocks */}
              {stocks && (
                <>
                  <h4 style={{ color: 'black', marginBottom: '20px' }}><b>Recommended NSE Stocks</b></h4>
                  <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: '12px' }}>
                    {[...new Set([
                      ...(stocks.blue_chip || []),
                      ...(stocks.banking || []),
                      ...(stocks.growth || []),
                      ...(stocks.dividend || [])
                    ])].map(stock => (
                      <span key={stock} style={{
                        padding: '12px 24px',
                        background: 'linear-gradient(135deg, blue, #00ff88)',
                        borderRadius: '50px',
                        color: 'white',
                        fontWeight: 'bold',
                        fontSize: '1.1rem',
                        boxShadow: '0 0 20px blue'
                      }}>
                        {stock}
                      </span>
                    ))}
                  </div>
                </>
              )}

              {/* Milestones */}
              {milestones && (
                <div style={{ marginTop: '50px', textAlign: 'center' }}>
                  <h4 style={{ color: 'black' }}>Milestones</h4>
                  <div style={{ display: 'inline-grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '20px', marginTop: '20px' }}>
                    {Object.entries(milestones).filter(([k]) => milestones[k] !== null).map(([year, amount]) => (
                      <div key={year} className="glass-card" style={{ padding: '20px' }}>
                        <p>{year.replace('_', ' ')}</p>
                        <strong style={{ color: '#00ff88', fontSize: '1.4rem' }}>
                          KES {Math.round(amount).toLocaleString()}
                        </strong>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </>
  )
}

export default FinancialPlanner