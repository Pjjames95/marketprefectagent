import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import './Header.css'

const Header = () => {
  const location = useLocation()

  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <Link to="/" className="logo">
            <div className="logo-icon">
              <span></span>
              <span></span>
              <span></span>
              <span></span>
              <span></span>
            </div>
            <div className="logo-text">
              <h1>MarketPrefect</h1>
              <p className="tagline" style={{ fontFamily: 'TeX Gyre Chorus'}}><b><i>...your Wealth Partner</i></b></p>
            </div>
          </Link>
        </div>
      </div>
    </header>
  )
}

export default Header