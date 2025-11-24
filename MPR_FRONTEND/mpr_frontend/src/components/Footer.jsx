import React from 'react'
import './Footer.css'

const Footer = () => {
  const year = new Date().getFullYear()

  return (
    <footer className="footer">
      <div className="footer-content">
        <div className="footer-logo">
          <span className="candle-icon"></span>
          <span>MarketPrefect</span>
        </div>
        
        <div className="footer-text">
          <div className="copyright">
            © {year} MarketPrefect. All rights reserved.
          </div>
          <div className="made-with">
            Made with <span className="heart">❤️</span> for intelligent investors by <p style={{fontFamily: 'TeX Gyre Chorus'}}>youngbillionare01</p>
          </div>
        </div>
      </div>
    </footer>
  )
}

export default Footer