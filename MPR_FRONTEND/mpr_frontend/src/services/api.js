import axios from 'axios'

const API_BASE_URL = 'http://127.0.0.1:8000'; // Proxy to your DRF backend (no trailing slash)

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for debugging
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', {
      url: config.url,
      method: config.method,
      data: config.data,
      headers: config.headers
    })
    const token = localStorage.getItem('authToken')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    console.error('Request Interceptor Error:', error)
    return Promise.reject(error)
  }
)

// Enhanced response interceptor for better debugging
api.interceptors.response.use(
  (response) => {
    console.log('API Response Success:', {
      url: response.config.url,
      status: response.status,
      data: response.data
    })
    return response
  },
  (error) => {
    console.error('API Error Details:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      data: error.response?.data,
      headers: error.config?.headers
    })
    return Promise.reject(error)
  }
)


export const getStockList = async () => {
  const response = await api.get(`${API_BASE_URL}/api/stocks_analyser/stocks/`)
  return response.data
}


export const getLiveMarketData = async () => {
  const response = await api.get(`${API_BASE_URL}/api/stocks_analyser/market-data/`)
  return response.data
}

export const analyzeStock = async (data) => {
  const response = await api.post(`${API_BASE_URL}/api/stocks_analyser/analyze/`, data)
  return response.data
}


export const getAnalysisHistory = async () => {
  const response = await api.get(`${API_BASE_URL}/api/stocks_analyser/analysis-history/`)
  return response.data
}


export const getStockDetail = async (symbol) => {
  const response = await api.get(`${API_BASE_URL}/api/stocks_analyser/stock/${symbol}/`)
  return response.data
}


export const bulkAnalyzeStocks = async (data) => {
  const response = await api.post(`${API_BASE_URL}/api/stocks_analyser/bulk-analyze/`, data)
  return response.data
}


export const debugScraping = async (symbol) => {
  const response = await api.get(`${API_BASE_URL}/api/stocks_analyser/debug-scraping/${symbol}/`)
  return response.data
}


export const getMarketSummary = async () => {
  const response = await api.get(`${API_BASE_URL}/api/stocks_analyser/market-summary/`)
  return response.data
}



export const generateFinancialPlan = async (formData) => {
  console.log('Sending to backend:', formData)

  const payload = {
    goal_name: formData.goal_name.trim() || "My Financial Goal",
    age: parseInt(formData.age) || 25,
    monthly_income: parseFloat(formData.income) || 0,   
    goal_amount: parseFloat(formData.goal_amount) || 1000000,
    timeframe: parseInt(formData.timeframe) || 5,
    risk_tolerance: (formData.risk_tolerance || "medium").toLowerCase()
  }

  if (payload.monthly_income <= 0 || payload.goal_amount <= 0 || payload.age <= 0) {
    throw new Error("Please fill all fields with valid numbers")
  }

  const response = await api.post('/api/financial_planner/generate-plan/', payload)
  return response.data
}


export const getFinancialPlan = async (goalId) => {
  const response = await api.get(`${API_BASE_URL}/api/financial_planner/plan/${goalId}/`)
  return response.data
}


export const getUserFinancialPlans = async (userSession) => {
  const response = await api.get(`${API_BASE_URL}/api/financial_planner/user-plans/${userSession}/`)
  return response.data
}


export const summarizeReport = async (data) => {
  console.log('summarizeReport called with data:', data)
  
  const isFormData = data instanceof FormData
  
  const config = {
    headers: {
      'Content-Type': isFormData ? 'multipart/form-data' : 'application/json'
    }
  }
  
  try {
    console.log('Sending request with config:', config)
    const response = await api.post(`${API_BASE_URL}/api/ar_summariser/summarize/`, data, config)
    console.log('summarizeReport success:', response.data)
    return response.data
  } catch (error) {
    console.error('summarizeReport FULL ERROR:', error)
    console.error('Error response data:', error.response?.data)
    console.error('Error response status:', error.response?.status)
    throw error
  }
}

export const getCompanyReports = async (symbol) => {
  const response = await api.get(`${API_BASE_URL}/api/ar_summariser/company/${symbol}/reports/`)
  return response.data
}


export const getReportSummary = async (summaryId) => {
  const response = await api.get(`${API_BASE_URL}/api/ar_summariser/company/${summaryId}/latest-summary/`)
  return response.data
}


export const getLatestSummary = async (symbol) => {
  const response = await api.get(`${API_BASE_URL}/api/ar_summariser/summary/${symbol}/`)
  return response.data
}

export const getAgentHealth = async () => {
  const response = await api.get(`${API_BASE_URL}/api/agent/health/`)
  return response.data
}

export const getRequestLogs = async () => {
  const response = await api.get(`${API_BASE_URL}/api/agent/logs/`)
  return response.data
}

export const getApiRoot = async () => {
  const response = await api.get('/')
  return response.data
}

export const getHealthCheck = async () => {
  const response = await api.get(`${API_BASE_URL}/api/health/`)
  return response.data
}

export default api