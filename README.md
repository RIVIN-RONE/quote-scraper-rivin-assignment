# Quote Scraper - Rivin Automation Task

A robust web scraping application built with Playwright and FastAPI that extracts quotes from quotes.toscrape.com and serves them via a REST API with a beautiful web interface.

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or extract the project**
   ```bash
   cd quote_scraper_project
   ```

2. **Run the setup script**
   
   **Windows (PowerShell):**
   ```powershell
   .\setup.ps1
   ```
   
   **Windows (Command Prompt):**
   ```cmd
   setup.bat
   ```
   
   **Linux/Mac:**
   ```bash
   ./setup.sh
   ```

3. **Configure credentials**
   
   The setup script creates a `.env` file with default credentials. If needed, edit it:
   ```
   QUOTES_USERNAME=admin
   QUOTES_PASSWORD=admin
   QUOTES_URL=https://quotes.toscrape.com
   ```

4. **Run the application**
   ```bash
   # Activate virtual environment first
   # Windows:
   .\venv\Scripts\Activate.ps1
   
   # Linux/Mac:
   source venv/bin/activate
   
   # Start the server
   python main.py
   ```

5. **Access the application**
   - Web Dashboard: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## 📡 API Endpoints

### 1. Health Check
```http
GET /health
```
Returns the health status of the API.

**Response:**
```json
{
  "status": "ok"
}
```

### 2. Refresh Quotes (Scrape)
```http
POST /refresh
```
Triggers a fresh scrape of quotes from the website.

**Response:**
```json
{
  "count": 10,
  "source": "scraped"
}
```

### 3. Random Quote
```http
GET /quote/random
```
Returns a random quote from the cached collection.

**Response:**
```json
{
  "quote": "The world as we have created it is a process of our thinking...",
  "author": "Albert Einstein",
  "tags": ["change", "deep-thoughts", "thinking", "world"],
  "cached_at": "2026-01-17T10:00:00Z"
}
```

**Note:** Returns HTTP 503 if no quotes are cached. This design choice ensures predictable response times and gives users explicit control over when scraping occurs.

## 🏗️ Architecture & Design Decisions

### Project Structure

I organized the code into clear modules following object-oriented principles:

```
quote_scraper_project/
├── main.py                    # FastAPI application
├── config.py                  # Configuration management
├── models.py                  # Data models (Pydantic)
├── browser_manager.py         # Browser lifecycle management
├── login_service.py           # Authentication logic
├── quote_scraper.py           # Web scraping logic
├── storage_service.py         # JSON persistence
├── scraper_orchestrator.py   # Workflow coordination
├── static/
│   └── index.html            # Web dashboard UI
├── requirements.txt           # Dependencies
├── .env                       # Environment variables (gitignored)
└── README.md                  # This file
```

### Design Principles

**1. Separation of Concerns**

Each class has a single, well-defined responsibility:

- **BrowserManager**: Manages Playwright browser lifecycle, ensures cleanup
- **LoginService**: Handles authentication with retry logic
- **QuoteScraper**: Extracts quotes from HTML elements
- **StorageService**: Persists quotes to JSON file
- **ScraperOrchestrator**: Coordinates the entire workflow

**2. Error Handling**

I implemented comprehensive error handling at every layer:
- Login retry with exponential backoff (2s, 4s, 8s)
- Automatic screenshot capture on failures (saved to `screenshots/` directory)
- Context managers to guarantee browser cleanup
- Detailed logging throughout the application

**3. Why Return 503 Instead of Auto-Scraping?**

When `/quote/random` is called with an empty cache, I chose to return HTTP 503 rather than automatically triggering a scrape. Here's why:

- **Predictable Performance**: Response times remain consistent
- **User Control**: Developers explicitly decide when to scrape
- **Production Ready**: Avoids timeout issues from long-running scrapes
- **Clear API Contract**: Behavior is documented and transparent

In a production environment with high traffic, auto-scraping could cause cascading delays and timeout errors.

**4. Configuration Management**

I used environment variables via `.env` files to keep credentials secure:
- No hardcoded secrets in the codebase
- `.env` file is gitignored
- Clear separation between configuration and code

### Technology Choices

**Playwright over Selenium:**
- More modern and better maintained
- Built-in auto-wait mechanisms
- Better async support (though I used sync API for simplicity)
- Cleaner API design

**Pydantic for Data Models:**
- Runtime type validation
- Clear data contracts
- Better IDE support
- Automatic API documentation

**FastAPI Framework:**
- Automatic OpenAPI documentation
- Type hints integration
- Fast performance
- Modern Python async support

## 🚀 Production Improvements

If this application were to run in production for months, here's what I would improve:

### 1. Database Instead of JSON File
Replace the JSON file with PostgreSQL or MongoDB for:
- Better concurrency handling
- Query capabilities
- Data integrity
- Backup and restore support

### 2. Caching Layer
Add Redis for:
- Faster quote retrieval
- Distributed caching across multiple servers
- Session management
- Rate limiting data

### 3. Asynchronous Scraping
Convert to Playwright's async API for:
- Better resource utilization
- Concurrent scraping of multiple pages
- Improved scalability

### 4. Background Job Queue
Implement Celery or similar for:
- Scheduled scraping (e.g., every 6 hours)
- Offload heavy tasks from API requests
- Better failure recovery
- Job monitoring

### 5. Monitoring & Observability
Add:
- Prometheus metrics for scrape success rate, duration, errors
- Structured logging (JSON format)
- Distributed tracing (OpenTelemetry)
- Health check dashboard
- Alert system for failures

### 6. Rate Limiting & Throttling
Implement:
- Rate limiting on API endpoints
- Respectful scraping (delays between requests)
- Circuit breaker pattern for external dependencies

### 7. Containerization
Create Docker containers for:
- Consistent deployment environments
- Easy scaling with Kubernetes
- Simplified CI/CD pipelines

### 8. Testing Suite
Build comprehensive tests:
- Unit tests for each module
- Integration tests for the complete flow
- Mock external dependencies
- Load testing for performance benchmarks

### 9. Security Hardening
- Secret management with AWS Secrets Manager or HashiCorp Vault
- API authentication (JWT tokens)
- HTTPS enforcement
- Input validation and sanitization
- CORS configuration for specific origins

### 10. Graceful Degradation
- Return cached quotes when scraping fails
- Fallback mechanisms
- Retry queues for failed scrapes
- Status page for uptime monitoring

## ⚠️ Challenges with Real Websites

Based on my experience building this, here are the challenges I foresee when automating real websites:

### 1. Anti-Bot Detection
**Challenge:** Many websites use sophisticated bot detection:
- CAPTCHA systems (reCAPTCHA, hCaptcha)
- Browser fingerprinting
- Behavioral analysis (mouse movements, timing)
- IP-based blocking

**Mitigation:**
- Use stealth mode plugins
- Rotate user agents
- Add human-like delays between actions
- Use residential proxies
- Respect robots.txt

### 2. Dynamic Content & SPAs
**Challenge:** Modern websites heavily use JavaScript:
- Content loaded via AJAX
- Infinite scrolling
- Dynamic element IDs
- Virtual scrolling

**Mitigation:**
- Wait for specific elements rather than fixed timeouts
- Use network idle detection
- Intercept API calls directly
- Use Playwright's built-in auto-wait

### 3. Frequent Website Changes
**Challenge:** Websites update their HTML structure without notice:
- Class names change
- Layout restructuring
- Element hierarchy modifications
- Feature deprecation

**Mitigation:**
- Use multiple selector strategies (CSS, XPath, data attributes)
- Implement fallback selectors
- Add validation checks
- Monitor for scraping failures
- Build flexible extraction logic

### 4. Legal & Ethical Considerations
**Challenge:** Web scraping legal gray areas:
- Terms of Service violations
- Copyright issues
- Data privacy (GDPR)
- Intellectual property

**Best Practices:**
- Always check robots.txt
- Respect rate limits
- Use official APIs when available
- Only scrape publicly available data
- Don't overload servers

### 5. Performance & Scalability
**Challenge:** Large-scale scraping issues:
- Memory leaks from long-running browsers
- Browser resource consumption
- Network bandwidth
- Storage requirements

**Solutions:**
- Browser pooling and recycling
- Distributed scraping architecture
- Efficient data storage
- Connection pooling

### 6. Authentication Complexity
**Challenge:** Advanced authentication flows:
- OAuth 2.0 / OIDC
- Two-factor authentication
- Session expiration
- Cookie management

**Approach:**
- Save authentication state
- Handle session refresh
- Monitor for auth failures
- Implement re-authentication logic

### 7. Data Quality & Consistency
**Challenge:** Extracted data issues:
- Encoding problems
- Inconsistent formats
- Missing data
- Malformed HTML

**Handling:**
- Robust parsing with fallbacks
- Data validation (Pydantic models)
- Error logging for debugging
- Retry logic for transient failures

## 🔒 Security & Credentials

### Development
Credentials are stored in the `.env` file which is:
- Excluded from version control (`.gitignore`)
- Loaded via `python-dotenv`
- Never hardcoded in source code

### Production Recommendations

**Never** store credentials in code or config files committed to repositories. Instead, use:

**1. Cloud Secret Managers:**
- AWS Secrets Manager / Parameter Store
- Azure Key Vault
- Google Cloud Secret Manager
- HashiCorp Vault

**2. Environment Variables:**
Set in your deployment platform:
```bash
export QUOTES_USERNAME=admin
export QUOTES_PASSWORD=admin
```

**3. Container Secrets:**
- Docker Secrets (Docker Swarm)
- Kubernetes Secrets
- Sealed Secrets for GitOps

**4. CI/CD Integration:**
- GitHub Secrets
- GitLab CI/CD Variables
- Jenkins Credentials

**Example with AWS Secrets Manager:**
```python
import boto3

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

credentials = get_secret('quote-scraper/credentials')
```

## 🧪 Testing

### Manual Testing
```bash
# Health check
curl http://localhost:8000/health

# Trigger scrape
curl -X POST http://localhost:8000/refresh

# Get random quote
curl http://localhost:8000/quote/random
```

### Using the Web Dashboard
1. Open http://localhost:8000 in your browser
2. Click "Check Health" to verify API is running
3. Click "Scrape Quotes" to fetch quotes
4. Click "Get Random Quote" or "View All Quotes" to see results

## 📁 Output Files

After running the scraper:
- **quotes.json**: Contains all scraped quotes in JSON format
- **screenshots/**: Error screenshots (if failures occur)

## 🛠️ Troubleshooting

### Browser Not Found
```bash
playwright install chromium
```

### Port Already in Use
Edit `.env` and change `API_PORT` to a different port, or kill the process:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Module Not Found
```bash
pip install -r requirements.txt
```

## 📄 License

This project was created as part of the Rivin technical assessment.

## 👤 Author

Developed for the Rivin Fullstack Developer position - January 2026

---

**Note:** This implementation demonstrates production-ready code practices including OOP design, comprehensive error handling, security awareness, and scalability considerations.