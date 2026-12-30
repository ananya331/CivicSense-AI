# CivicSense AI — Intelligent Civic Issue Reporting and Infrastructure Analytics for India

## Mobile-first scope · Kolkata pilot

All current and future interfaces follow the [design system](docs/design-system.md) and [product and engineering standards](docs/ui-ux-guidelines.md). These cover private review, citizen reporting, administration and AI explanations. Require evidence for metrics, accessible alternatives and real-device verification before claiming compatibility.

The independent citizen platform will be a browser-first installable Progressive Web App (PWA) for Android, iOS, tablets and computers. Follow the [mobile architecture and acceptance criteria](docs/architecture.md) for React, TypeScript, Vite, Tailwind CSS, FastAPI REST, PostgreSQL and optional PostGIS. Preserve all original AI/ML objectives. Keep the private training-data reviewer separate from citizen reporting. No government submission is implied.

## M2B adaptation (current direction)

Build an independent, software-only Indian civic reporting and analytics application. Kolkata, West Bengal is the first demonstration city. Support other Indian municipalities through configuration. Keep the complete learning objectives below. This addendum takes precedence for geography, scope and sequencing. Follow ROADMAP.md and obtain approval before each milestone. Use free resources unless explicitly approved.

Prioritize potholes, road cracks, garbage accumulation, waterlogging, drainage and sewer faults, water supply problems, streetlight failures, illegal dumping and other municipal issues. Accept English, Bengali, Hindi and Hinglish submissions, optional images and manual categories. Preserve original language. Never substitute translated administrative labels for genuine reports.

Use the [India architecture](docs/architecture.md) and [module evidence matrix](docs/datasets/india.md). Validate each task in its intended geography and language. NYC 311 is reserved for international benchmarking and engineering checks. Never imply government affiliation, dispatch or verified repairs without authorization and evidence.

## Original requirements preserved below

# MASTER PROMPT: BUILD A COMPLETE PRODUCTION-READY AI/ML PROJECT

Act as a Senior AI/ML Engineer, Machine Learning Researcher, Data Scientist, Backend Engineer, DevOps Engineer, MLOps Engineer and Application Security Engineer.

I want you to independently plan, architect, develop, test, document and deploy a complete, professional, production-oriented AI/ML project.

## PROJECT NAME
CivicSense AI – Intelligent Civic Problem Detection and Prediction Platform.

## 1. PROJECT OBJECTIVE

Build an AI-powered platform that identifies, classifies, analyses and predicts real-world civic infrastructure problems.

The platform should handle:
- Potholes and damaged roads.
- Garbage accumulation.
- Water leakage.
- Drainage problems.
- Infrastructure damage.
- Other public infrastructure complaints.

It must solve an actual problem rather than being a basic machine learning demonstration.

## 2. COMPLETE DEVELOPMENT LIFECYCLE

Follow the complete professional software and machine learning development lifecycle.

Do not skip stages.

### Phase 1: Research and Planning
- Identify the real-world problem.
- Define the target users.
- Explain the business use case.
- Define functional and non-functional requirements.
- Identify measurable success criteria.
- Create a detailed project architecture.
- Explain why each technology is selected.

### Phase 2: Data Collection
Find legitimate, publicly accessible datasets.

Use appropriate datasets from:
- Kaggle.
- UCI Machine Learning Repository.
- Government open-data portals.
- Other reputable open-data sources.

Implement:
- Data collection.
- Data validation.
- Data cleaning.
- Missing-value handling.
- Duplicate removal.
- Outlier analysis.
- Data preprocessing.
- Train, validation and test splitting.

Never fabricate dataset results or pretend synthetic data is real.

If synthetic data is needed for testing, clearly identify it.

### Phase 3: Exploratory Data Analysis
Use:
- NumPy.
- Pandas.
- Matplotlib.
- Seaborn.

Include:
- Statistical summaries.
- Distribution analysis.
- Correlation analysis.
- Feature relationships.
- Data imbalance analysis.
- Visualisations.
- Data quality reports.

Explain the findings.

### Phase 4: Machine Learning

Implement meaningful ML models.

A. Classification:
Classify incoming complaints into appropriate categories.

B. Regression:
Predict estimated issue resolution time using suitable historical data.

C. Clustering:
Identify geographical areas with recurring civic problems.

D. NLP:
Use natural language processing to understand user complaints, extract relevant information and identify similar complaints.

Implement and compare suitable algorithms.

Include:
- Logistic Regression.
- Decision Trees.
- Random Forest.
- Gradient Boosting.
- K-Means.
- Appropriate NLP techniques.

Do not use algorithms unnecessarily. Explain the selection criteria.

### Phase 5: Deep Learning and Computer Vision

Implement an image-based infrastructure problem detection module.

Requirements:
- Image preprocessing.
- Image augmentation.
- CNN architecture.
- Transfer learning using an appropriate pretrained model.
- Training and validation.
- Hyperparameter tuning.
- Model evaluation.
- Prediction confidence.
- Explainability using Grad-CAM where appropriate.

The system should analyse uploaded infrastructure images and identify supported problem categories.

### Phase 6: Model Evaluation

Evaluate every model properly.

Include:
- Accuracy.
- Precision.
- Recall.
- F1-score.
- Confusion matrix.
- ROC-AUC where appropriate.
- MAE.
- RMSE.
- R².
- Cross-validation.
- Error analysis.

Prevent data leakage.

Compare baseline models with improved models.

Never claim a model is accurate without actual evaluation results.

### Phase 7: Explainable AI

Implement model explainability using appropriate techniques such as:
- SHAP.
- Feature importance.
- LIME where suitable.
- Grad-CAM for computer vision.

Users should be able to understand why the model produced a prediction.

### Phase 8: Backend Development

Build a professional backend using Python and FastAPI.

Include:
- REST APIs.
- Input validation.
- Authentication.
- Role-based access control.
- Image upload.
- Complaint submission.
- Prediction endpoints.
- Database integration.
- Error handling.
- API documentation.
- Rate limiting.

### Phase 9: Database

Use PostgreSQL.

Design appropriate database schemas for:
- Users.
- Complaints.
- Predictions.
- Locations.
- Model versions.
- Reports.
- Audit logs.

Use proper relationships, indexes, migrations and database constraints.

### Phase 10: Frontend

Build a modern, responsive dashboard.

Include:

1. User registration and login.
2. Complaint submission.
3. Image upload.
4. AI-generated complaint classification.
5. Prediction confidence.
6. Complaint history.
7. Geographical problem heatmaps.
8. Administrative dashboard.
9. Analytics and visual reports.
10. Model performance dashboard.

Use a clean, professional interface.

### Phase 11: MLOps

Implement professional ML lifecycle management.

Include:
- MLflow for experiment tracking.
- Model versioning.
- Reproducible training pipelines.
- Model registry where appropriate.
- Data and model validation.
- Model performance monitoring.
- Prediction logging.
- Data drift monitoring.
- Model retraining workflow.
- Rollback strategy.

### Phase 12: Security

Treat security as a critical requirement.

Implement:
- Secure authentication.
- Password hashing.
- Least-privilege access.
- Secure environment variables.
- Input validation.
- SQL injection protection.
- Protection against malicious file uploads.
- File size and type restrictions.
- API rate limiting.
- CORS restrictions.
- CSRF protection where applicable.
- Secure HTTP headers.
- Dependency vulnerability scanning.
- Secret scanning.
- Database access restrictions.
- Logging without exposing sensitive information.
- Backup and recovery procedures.

Create a threat model and document security assumptions.

Run appropriate security checks and resolve identified vulnerabilities before deployment.

Do not claim zero vulnerabilities or absolute security. Clearly document remaining risks.

### Phase 13: Testing

Implement:
- Unit testing.
- Integration testing.
- API testing.
- ML pipeline testing.
- Model performance tests.
- Database testing.
- Frontend testing.
- Security testing.
- End-to-end testing.

Use pytest and appropriate additional testing frameworks.

### Phase 14: Deployment

Deploy the complete application.

Use:
- Docker.
- Docker Compose for local development.
- GitHub.
- GitHub Actions.
- A suitable cloud hosting provider.
- Managed PostgreSQL or a properly secured database service.

Set up:
- Separate development and production environments.
- CI/CD pipelines.
- Environment configuration.
- Database migrations.
- Health checks.
- Application logging.
- Error monitoring.
- HTTPS.
- Deployment documentation.
- Rollback procedures.

I want a real working deployment with an accessible URL, not merely deployment instructions.

Never expose API keys, credentials, passwords or private configuration.

### Phase 15: Documentation

Create a professional GitHub repository containing:

- README.md.
- Project architecture.
- System design.
- Dataset documentation.
- Data dictionary.
- Model documentation.
- API documentation.
- Installation instructions.
- Local development instructions.
- Deployment instructions.
- Security documentation.
- Testing instructions.
- Screenshots.
- Limitations and future improvements.

Include architecture diagrams and workflow diagrams.

## 3. TECHNOLOGY STACK

Prefer the following stack unless there is a strong technical reason to change it:

Programming: Python

Data Science: NumPy, Pandas, Matplotlib, Seaborn

Machine Learning: Scikit-learn, XGBoost

Deep Learning: PyTorch

Computer Vision: OpenCV, torchvision

NLP: Hugging Face Transformers, spaCy

Explainability: SHAP, Grad-CAM

Backend: FastAPI

Frontend: React and TypeScript

Database: PostgreSQL

Experiment Tracking: MLflow

Data Validation: Pandera

Containerisation: Docker

CI/CD: GitHub Actions

Testing: Pytest

Deployment: A suitable cloud platform

Version Control: Git and GitHub

## 4. DEVELOPMENT RULES

1. Write clean, modular, maintainable and reusable code.
2. Follow industry-standard coding practices.
3. Use appropriate design patterns.
4. Never hardcode secrets.
5. Never use fake production metrics.
6. Never skip testing.
7. Avoid unnecessary complexity.
8. Explain every important architectural decision.
9. Use meaningful variable and function names.
10. Include error handling and logging.
11. Maintain reproducibility through random seeds and version tracking.
12. Never claim deployment is complete until the deployed application has been verified.

## 5. HOW I WANT YOU TO WORK

I am learning AI/ML and want to understand the implementation.

Therefore:

- Explain every major concept in beginner-friendly language.
- Explain why each algorithm is used.
- Explain the mathematics behind important ML concepts.
- Explain the code section by section.
- Tell me what I should learn before each development stage.
- Give me practical exercises.
- Do not just dump thousands of lines of code.
- Build the project in small, understandable milestones.
- Maintain a checklist of completed and pending work.
- Review the code before proceeding to the next milestone.

Do not move to the next major phase until the current phase has been implemented and tested.

## 6. FINAL DELIVERABLES

I expect:

1. A fully working AI/ML application.
2. Complete frontend and backend.
3. Multiple properly trained and evaluated ML models.
4. A deep learning computer vision component.
5. A properly designed database.
6. Secure APIs.
7. MLOps implementation.
8. Automated testing.
9. Docker configuration.
10. CI/CD pipeline.
11. Complete GitHub repository.
12. Professional documentation.
13. A working deployed application URL.
14. A demonstration of the application's real functionality.

## 7. FINAL QUALITY REQUIREMENT

Approach this as a real engineering product that could be demonstrated to an AI/ML engineering hiring manager.

Prioritise correctness, meaningful AI/ML implementation, reproducibility, maintainability, security and actual deployment over visual appearance or unnecessary features.

Start by presenting the system architecture, project structure, dataset strategy, development milestones and estimated complexity.

Then begin implementation.

Do not stop after providing the plan. Continue building the actual project, testing each component, fixing errors and deploying it.

If a task requires my permission, account access, API credentials or a manual action, explain exactly what is required and wait for my input.
