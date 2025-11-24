import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Header from './components/Header'
import Dashboard from './components/Dashboard'
import StockAnalyzer from './components/StocksAnalyzer'
import AnnualReportSummariser from './components/ArSummariser'
import FinancialPlanner from './components/FinancialPlanner'
import Footer from './components/Footer'

function App() {
  return (
    <Router>
      <div className="App">
        <Header />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/stocks_analyser" element={<StockAnalyzer />} />
          <Route path="/stocks_analyzer" element={<StockAnalyzer />} />
          <Route path="/stock-analyzer" element={<StockAnalyzer />} />
          <Route path="/ar_summariser" element={<AnnualReportSummariser />} />
          <Route path="/financial_planner" element={<FinancialPlanner />} />
        </Routes>
      </div>
      <Footer />
    </Router>
  )
}

export default App