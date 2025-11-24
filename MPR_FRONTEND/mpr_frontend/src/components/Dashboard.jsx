import React from 'react'
import { Link } from 'react-router-dom'
import './Dashboard.css'

const Dashboard = () => {
  return (
    <div className="dashboard">
      {/* Animated Candles */}
      <div className="candles-container">
        <div className="candle green"></div>
        <div className="candle red"></div>
        <div className="candle green"></div>
        <div className="candle red"></div>
        <div className="candle green"></div>
        <div className="candle red"></div>
      </div>

      <div className="container">
        <div className="hero-section">
          <h1>the ultimate Partner in Wealth Creation...</h1>
          <p>Advanced tools for intelligent investing and financial planning</p>
        </div>
        
        <div className="features-grid">
          <div className="feature-card">
            <h3>Stock Analyzer</h3>
            <p>Comprehensive stock analysis with real-time data and AI-powered insights</p>
            <Link to="/stocks_analyser" className="btn">Analyze Stocks</Link>
          </div>
          
          <div className="feature-card">
            <h3>Annual Report Summariser</h3>
            <p>AI-powered summarization of company annual reports and financial statements</p>
            <Link to="/ar_summariser" className="btn">Summarize Reports</Link>
          </div>
          
          <div className="feature-card">
            <h3>Financial Planner</h3>
            <p>Personalized financial planning and investment strategy development</p>
            <Link to="/financial_planner" className="btn">Plan Finances</Link>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard