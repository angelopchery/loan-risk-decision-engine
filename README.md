# Credit Risk Decision Engine

<div align="center">

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-brightgreen.svg)
![React](https://img.shields.io/badge/react-18.2.0-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)

**A Production-Grade Automated Credit Risk Assessment System**

[Features](#features) • [Quick Start](#quick-start) • [Demo](#demo) • [Documentation](#documentation)

</div>

---

## 🎯 Overview

The Credit Risk Decision Engine is a sophisticated, production-grade loan decision system that combines rule-based policies with machine learning models. It provides instant, transparent credit risk assessments with a beautiful, modern user interface.

### ✨ Key Features

- **🤖 AI-Powered Risk Assessment**: Logistic Regression ML model for Probability of Default (PD) prediction
- **📊 7-Layer Decision Pipeline**: Policy evaluation, risk scoring, band assignment, confidence estimation, and more
- **💎 Modern Fintech UI**: Beautiful, glassmorphism-based React interface with gradient designs
- **⚡ Real-Time Processing**: Average 2ms inference time per application
- **🔒 Comprehensive Governance**: Override levels, escalation workflows, and complete audit trails
- **📈 Detailed Analytics**: Risk bands, exposure assessment, and confidence metrics
- **🐳 Docker-Ready**: One-command deployment with Docker Compose
- **🌐 Production API**: RESTful API with OpenAPI/Swagger documentation

---

## 🚀 Quick Start

### Prerequisites

- Docker Desktop installed and running
- Git (optional, for cloning)

### One-Command Deployment

```bash
git clone <your-repo-url>
cd LoanProject
docker-compose up --build
```

That's it! 🎉 The application will be available at:
- **Frontend**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🎬 Demo

### Frontend Interface

The modern, customer-ready interface allows users to:

1. **Enter their information** through an intuitive form
2. **Get instant decisions** (APPROVE, REFER, REJECT, ESCALATE)
3. **View detailed risk analysis** including:
   - Probability of Default (PD)
   - Risk Category (Very Low to Very High)
   - Confidence Score
   - Exposure Level
   - Decision Factors

### API Usage

```bash
# Submit a loan application
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{
    "application_id": "APP001",
    "credit_score": 720,
    "annual_income": 75000,
    "loan_amount": 20000,
    "debt_to_income_ratio": 0.25,
    "delinquencies_2y": 0,
    "delinquencies_5y": 1,
    "public_records": 0,
    "credit_history_length": 10,
    "employment_years": 5
  }'
```

---

## 📁 Project Structure

```
LoanProject/
├── api/                    # FastAPI REST API
│   ├── main.py            # API endpoints with frontend serving
│   └── models.py          # Pydantic models
├── engine/                # Core decision engine
│   ├── decision_engine.py # Main orchestration
│   ├── decision.py        # Decision routing
│   ├── policy.py          # Policy rules
│   ├── risk_bands.py      # Risk categorization
│   ├── exposure_bands.py  # Exposure assessment
│   ├── confidence.py      # Confidence estimation
│   └── override.py        # Override/escalation logic
├── frontend/              # React UI
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── App.js        # Main application
│   │   └── index.css     # Modern fintech styles
│   └── package.json
├── model/                 # ML components
│   ├── train_model.py    # Model training
│   └── artifacts/        # Trained models
├── rules/                 # Policy rules
├── sql/                   # Database schemas
├── data/                  # Sample data
├── tests/                 # Comprehensive tests
├── Dockerfile             # Multi-stage build
├── docker-compose.yml     # Service orchestration
└── requirements.txt       # Python dependencies
```

---

## 🔧 Configuration

### Database

| Property | Value |
|----------|-------|
| Database | PostgreSQL 15 |
| Host | `db` (Docker) |
| Port | `5432` |
| Username | `loanuser` |
| Password | `loanpass` |
| Database Name | `loanproject` |

### Environment Variables

Create a `.env` file (optional for Docker):

```bash
DATABASE_URL=postgresql://loanuser:loanpass@db:5432/loanproject
```

---

## 📊 Decision Pipeline

The system processes applications through a sophisticated 7-layer pipeline:

1. **Policy Evaluation** - Hard constraint checking
2. **Risk Scoring** - ML-based PD prediction
3. **Risk Band Assignment** - 5-band risk categorization
4. **Exposure Band Assignment** - Loan exposure assessment
5. **Confidence Estimation** - Model certainty quantification
6. **Decision Routing** - Rule-based decision logic
7. **Override & Escalation** - Human governance framework

---

## 🎨 Frontend Features

- **Modern Fintech Design**: Glassmorphism, gradients, and smooth animations
- **Responsive Layout**: Works perfectly on desktop, tablet, and mobile
- **Real-Time Validation**: Instant feedback on form inputs
- **Beautiful Visualizations**: Risk meters, confidence bars, and metric cards
- **Accessible**: WCAG compliant color contrasts and keyboard navigation
- **Production-Ready**: Error handling, loading states, and edge cases

---

## 📈 Model Performance

- **AUC-ROC**: 0.7279 (realistic for lending industry)
- **Training Data**: 10,000 synthetic applications
- **Features**: 7 risk factors
- **Inference Time**: ~2ms per application
- **Model Version**: v1.0

---

## 🧪 Testing

Run the comprehensive test suite:

```bash
# From within the Docker container
docker exec -it loan_project_api pytest tests/

# Or run specific test files
docker exec -it loan_project_api pytest tests/test_api_detailed.py
```

---

## 📝 API Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Main Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Frontend application |
| GET | `/api` | API information |
| GET | `/health` | System health check |
| POST | `/process` | Process single application |
| POST | `/batch` | Process multiple applications |
| GET | `/docs` | Swagger documentation |

---

## 🔐 Security Notes

**Implemented:**
- ✅ Non-root Docker user
- ✅ Input validation on API
- ✅ SQL injection prevention
- ✅ CORS configuration
- ✅ No hardcoded secrets

**Required for Production:**
- ⚠️ Change default database credentials
- ⚠️ Add authentication/authorization (OAuth2, JWT)
- ⚠️ Enable HTTPS/TLS
- ⚠️ Configure CORS for specific origins
- ⚠️ Set up rate limiting
- ⚠️ Implement proper secrets management
- ⚠️ Add audit logging

---

## 🛠️ Development

### Local Development (without Docker)

1. **Install Python 3.11+ and Node.js 18+**

2. **Install PostgreSQL 15 locally**

3. **Initialize the database:**
   ```bash
   psql -U loanuser -d loanproject -f sql/01_init_schema.sql
   psql -U loanuser -d loanproject -f sql/02_insert_data.sql
   ```

4. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Install frontend dependencies:**
   ```bash
   cd frontend
   npm install
   npm run build
   cd ..
   ```

6. **Run the API:**
   ```bash
   uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

---

## 📚 Documentation

Detailed documentation is available in the `docs/` directory:
- System architecture overview
- Individual component documentation
- API reference
- Deployment guides

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👥 Authors

**Decision Systems Engineering**

- Initial work - Credit Risk Decision Engine v1.0

---

## 🙏 Acknowledgments

- FastAPI for the amazing web framework
- React for the frontend library
- Scikit-learn for ML capabilities
- PostgreSQL for the robust database
- The open-source community

---

## 📞 Support

For support, email support@example.com or open an issue in the GitHub repository.

---

<div align="center">

**Built with ❤️ for modern financial services**

[⬆ Back to Top](#credit-risk-decision-engine)

</div>
