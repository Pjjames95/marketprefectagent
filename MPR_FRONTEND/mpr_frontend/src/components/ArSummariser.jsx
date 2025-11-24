import React, { useState } from 'react'
import { summarizeReport } from '../services/api'


const AnnualReportSummariser = () => {
  const [file, setFile] = useState(null)
  const [text, setText] = useState('')
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [inputMethod, setInputMethod] = useState('text')
  const [companySymbol, setCompanySymbol] = useState('')
  const [fileName, setFileName] = useState('')

  const handleTextSubmit = async (e) => {
    e.preventDefault()
    if (!text.trim()) {
      setError('Please enter some text to summarize.')
      return
    }

    setLoading(true)
    setError('')
    try {
      const requestData = { 
        text: text.trim(),
        ...(companySymbol.trim() && { symbol: companySymbol.toUpperCase() })
      }
      
      console.log('Sending text request:', requestData)
      const result = await summarizeReport(requestData)
      setSummary(result.data) // Extract the data from response
    } catch (err) {
      const errorMessage = err.response?.data?.error || 
                          err.response?.data?.detail || 
                          'Failed to summarize report. Please try again.'
      setError(`Error: ${errorMessage}`)
      console.error('Report summarization error:', err.response?.data || err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleFileSubmit = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Please select a file to upload.')
      return
    }

    setLoading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('file', file)
      
      if (companySymbol.trim()) {
        formData.append('symbol', companySymbol.toUpperCase())
      }

      console.log('FormData entries:')
      for (let pair of formData.entries()) {
        console.log(pair[0] + ': ', pair[1])
      }

      const result = await summarizeReport(formData)
      setSummary(result.data) // Extract the data from response
    } catch (err) {
      const backendError = err.response?.data
      console.log('Full backend error response:', backendError)
      
      let errorMessage = 'Failed to summarize report. '
      
      if (backendError?.error) {
        errorMessage += `Backend error: ${backendError.error}`
      } else if (backendError?.detail) {
        errorMessage += `Backend error: ${backendError.detail}`
      } else {
        errorMessage += 'Please check the file format and try again.'
      }
      
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      setFile(selectedFile)
      setFileName(selectedFile.name)
      
      const allowedTypes = ['.pdf', '.doc', '.docx', '.txt', 'application/pdf']
      const fileExtension = selectedFile.name.toLowerCase().slice(selectedFile.name.lastIndexOf('.'))
      
      if (!allowedTypes.includes(fileExtension) && !allowedTypes.includes(selectedFile.type)) {
        setError(`File type ${fileExtension} (${selectedFile.type}) is not supported. Please upload PDF, DOC, DOCX, or TXT files.`)
      } else {
        setError('')
      }
    }
  }

  const testWithText = async () => {
    setLoading(true)
    setError('')
    try {
      const testData = {
        text: "This is a test annual report content. Company reported revenue of $1 million and net income of $100,000 for the fiscal year. The company shows strong growth potential in the emerging markets.",
        symbol: "TEST"
      }
      console.log('Testing with text data:', testData)
      const result = await summarizeReport(testData)
      setSummary(result.data) // Extract the data from response
    } catch (err) {
      const backendError = err.response?.data
      console.log('Text test error:', backendError)
      setError(`Text test failed: ${JSON.stringify(backendError)}`)
    } finally {
      setLoading(false)
    }
  }

  const resetForm = () => {
    setFile(null)
    setText('')
    setSummary(null)
    setError('')
    setFileName('')
    setCompanySymbol('')
  }

  // Helper function to render investment rating with color coding
  const getRatingColor = (rating) => {
    switch (rating?.toUpperCase()) {
      case 'STRONG_BUY': return '#28a745'
      case 'BUY': return '#20c997'
      case 'HOLD': return '#ffc107'
      case 'SELL': return '#fd7e14'
      case 'STRONG_SELL': return '#dc3545'
      default: return '#6c757d'
    }
  }

  // Helper function to render confidence score with color coding
  const getConfidenceColor = (score) => {
    if (score >= 80) return '#28a745'
    if (score >= 60) return '#ffc107'
    return '#dc3545'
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
      </div>
    <div className="container">
      <div className="card">
        <h1 style={{color: 'black'}}><b></b>Annual Report Summariser<b/></h1>
        <h2 style={{color: 'black'}}>AI-powered summarization of company annual reports</h2>

        {/* Reset Button */}
        {summary && (
          <button 
            onClick={resetForm}
            className="btn"
            style={{ 
              background: '#6c757d', 
              marginBottom: '20px' 
            }}
          >
            Analyze Another Report
          </button>
        )}
        {!summary && (
          <>
            <div style={{ marginBottom: '20px' }}>
              <label htmlFor="companySymbol" style={{ display: 'block', marginBottom: '8px', fontWeight: '500', color: 'black' }}>
                Company Symbol (Optional):
              </label>
              <input
                id="companySymbol"
                type="text"
                value={companySymbol}
                onChange={(e) => setCompanySymbol(e.target.value)}
                placeholder="e.g., SCOM, EQTY, KCB"
                style={{
                  width: '100%',
                  maxWidth: '300px',
                  padding: '10px',
                  border: '2px solid black',
                  borderRadius: '8px',
                  fontSize: '16px'
                }}
              />
              <small style={{ color: '#666', marginTop: '5px', display: 'block' }}>
                Providing the company symbol helps us fetch additional context
              </small>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <button
                onClick={() => { setInputMethod('text'); setError(''); }}
                className="btn"
                style={{ 
                  marginRight: '10px',
                  background: inputMethod === 'text' ? '#667eea' : '#ccc',
                  color: inputMethod === 'text' ? 'white' : '#666'
                }}
              >
                Paste Text
              </button>
              <button
                onClick={() => { setInputMethod('file'); setError(''); }}
                className="btn"
                style={{
                  background: inputMethod === 'file' ? '#667eea' : '#ccc',
                  color: inputMethod === 'file' ? 'white' : '#666'
                }}
              >
                Upload File
              </button>
            </div>

            {inputMethod === 'text' ? (
              <form onSubmit={handleTextSubmit}>
                <textarea
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Paste annual report text here..."
                  rows="10"
                  style={{
                    width: '100%',
                    padding: '15px',
                    border: '2px solid #ddd',
                    borderRadius: '8px',
                    fontSize: '16px',
                    marginBottom: '15px',
                    resize: 'vertical'
                  }}
                  required
                />
                <button type="submit" className="btn" disabled={loading}>
                  {loading ? 'Summarizing...' : 'Summarize Report'}
                </button>
              </form>
            ) : (
              <form onSubmit={handleFileSubmit}>
                <div style={{ marginBottom: '15px' }}>
                  <div style={{
                    border: '2px dashed #ddd',
                    borderRadius: '8px',
                    padding: '30px',
                    textAlign: 'center',
                    backgroundColor: '#f9f9f9',
                    marginBottom: '10px',
                    position: 'relative'
                  }}>
                    {fileName ? (
                      <div>
                        <p style={{ marginBottom: '10px' }}>Selected file:</p>
                        <p style={{ fontWeight: 'bold', color: '#667eea' }}>{fileName}</p>
                        <p style={{ fontSize: '12px', color: '#666', marginTop: '5px' }}>
                          Size: {(file?.size / 1024 / 1024).toFixed(2)} MB | Type: {file?.type}
                        </p>
                      </div>
                    ) : (
                      <p>Drag and drop a file here or click to browse</p>
                    )}
                    <input
                      type="file"
                      onChange={handleFileChange}
                      accept=".pdf,.doc,.docx,.txt"
                      style={{
                        position: 'absolute',
                        width: '100%',
                        height: '100%',
                        top: 0,
                        left: 0,
                        opacity: 0,
                        cursor: 'pointer'
                      }}
                      required
                    />
                  </div>
                  <small style={{ color: '#666', display: 'block' }}>
                    Supported formats: PDF, DOC, DOCX, TXT (Max: 10MB)
                  </small>
                </div>
                <button 
                  type="submit" 
                  className="btn" 
                  disabled={loading || !file || error.includes('File type')}
                >
                  {loading ? 'Summarizing...' : 'Summarize Report'}
                </button>
              </form>
            )}
          </>
        )}

        {error && (
          <div className="error" style={{ marginTop: '15px' }}>
            {error}
          </div>
        )}

        {loading && (
          <div className="loading" style={{ marginTop: '15px' }}>
            <p>Analyzing and summarizing report...</p>
            <p>This may take a few moments depending on the file size.</p>
          </div>
        )}

        {summary && (
          <div className="summary-result" style={{ marginTop: '30px' }}>
            <div style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              alignItems: 'center',
              marginBottom: '20px',
              paddingBottom: '15px',
              borderBottom: '2px solid #eee'
            }}>
              <h3>Report Summary: {summary.company}</h3>
              <div style={{ display: 'flex', gap: '15px', alignItems: 'center' }}>
                <div style={{ 
                  padding: '8px 16px', 
                  background: getRatingColor(summary.investment_rating),
                  color: 'white',
                  borderRadius: '20px',
                  fontWeight: 'bold',
                  fontSize: '14px'
                }}>
                  {summary.investment_rating?.replace('_', ' ') || 'N/A'}
                </div>
                <div style={{ 
                  padding: '8px 16px', 
                  background: getConfidenceColor(summary.confidence_score),
                  color: 'white',
                  borderRadius: '20px',
                  fontWeight: 'bold',
                  fontSize: '14px'
                }}>
                  Confidence: {summary.confidence_score}%
                </div>
              </div>
            </div>

            {/* Executive Summary */}
            <div style={{ marginBottom: '25px' }}>
              <h4 style={{ color: '#667eea', marginBottom: '10px' }}>Executive Summary</h4>
              <div style={{ 
                background: '#f8f9fa', 
                padding: '20px', 
                borderRadius: '8px',
                border: '1px solid #e9ecef',
                lineHeight: '1.6'
              }}>
                {summary.executive_summary || 'No executive summary available.'}
              </div>
            </div>

            {/* Key Findings */}
            {summary.key_findings && summary.key_findings.length > 0 && (
              <div style={{ marginBottom: '25px' }}>
                <h4 style={{ color: '#667eea', marginBottom: '15px' }}>Key Findings</h4>
                <div style={{ 
                  background: '#f8f9fa', 
                  padding: '20px', 
                  borderRadius: '8px',
                  border: '1px solid #e9ecef',
                  lineHeight: '1.6'
                }}>
                  <ul style={{ margin: 0, paddingLeft: '20px' }}>
                    {summary.key_findings.map((finding, index) => (
                      <li key={index} style={{ marginBottom: '10px', lineHeight: '1.5' }}>
                        {finding}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* Risk Factors */}
            {summary.risk_factors && summary.risk_factors.length > 0 && (
              <div style={{ marginBottom: '25px' }}>
                <h4 style={{ color: '#667eea', marginBottom: '15px' }}>Risk Factors</h4>
                <div style={{ 
                  background: '#fff3cd', 
                  padding: '20px', 
                  borderRadius: '8px',
                  border: '1px solid #ffeaa7'
                }}>
                  <ul style={{ margin: 0, paddingLeft: '20px' }}>
                    {summary.risk_factors.map((risk, index) => (
                      <li key={index} style={{ marginBottom: '8px', lineHeight: '1.5' }}>
                        {risk}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}

            {/* Metadata */}
            <div style={{ 
              display: 'grid', 
              gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', 
              gap: '15px',
              marginTop: '20px',
              padding: '15px',
              background: '#e8f4fd',
              borderRadius: '8px',
              border: '1px solid #b8daff'
            }}>
              <div>
                <strong>Content Length:</strong><br />
                {summary.content_length || 'N/A'}
              </div>
              <div>
                <strong>Summary Quality:</strong><br />
                {summary.summary_quality || 'N/A'}
              </div>
              <div>
                <strong>Analysis Source:</strong><br />
                {summary.analysis_source || 'N/A'}
              </div>
              <div>
                <strong>AI Model:</strong><br />
                {summary.ai_model_used || 'N/A'}
              </div>
            </div>

            {/* Additional analysis details if available */}
            {(summary.analysis_depth || summary.risk_profile || summary.time_horizon) && (
              <div style={{ 
                marginTop: '20px',
                padding: '15px',
                background: '#f8f9fa',
                borderRadius: '8px',
                border: '1px solid #e9ecef'
              }}>
                <h5 style={{ color: '#667eea', marginBottom: '10px' }}>Additional Analysis Details</h5>
                <div style={{ display: 'flex', gap: '20px', flexWrap: 'wrap' }}>
                  {summary.analysis_depth && (
                    <div><strong>Depth:</strong> {summary.analysis_depth}</div>
                  )}
                  {summary.risk_profile && (
                    <div><strong>Risk Profile:</strong> {summary.risk_profile}</div>
                  )}
                  {summary.time_horizon && (
                    <div><strong>Time Horizon:</strong> {summary.time_horizon}</div>
                  )}
                  {summary.financial_content_score && (
                    <div><strong>Financial Score:</strong> {summary.financial_content_score}</div>
                  )}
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

export default AnnualReportSummariser