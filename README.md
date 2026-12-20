# JobShield AI — Fake Job Posting Detection


[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://fakejobpostingdetection-gmkpq6hbaqvdmwwk4fzmnp.streamlit.app/)
[![Hugging Face](https://img.shields.io/badge/Model-Hugging_Face-FFD21E?logo=huggingface)](https://huggingface.co/ccansunl/jobshield-distilbert)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)

An end-to-end Machine Learning and Natural Language Processing (NLP) project designed to identify potentially fraudulent job postings and support safer job search decisions.

Developed as a team project for the Artificial Intelligence course at Dokuz Eylül University, Department of Management Information Systems.

## Project Overview

Online recruitment fraud can expose job seekers to financial losses, identity theft, and misleading employment opportunities.

JobShield AI combines traditional machine learning and transformer-based language models to analyze job postings, generate risk scores, and explain classification decisions through an interactive Streamlit application.

## Dataset

The project uses the Employment Scam Aegean Dataset (EMSCAD).

- Original dataset: 17,880 job postings
- Exact duplicates removed: 1,814
- Final dataset: 16,066 job postings
- Fraudulent postings: 718
- Fraud prevalence: approximately 4.5%
- Stratified train/validation/test split: 70% / 15% / 15%

Due to the highly imbalanced class distribution, PR-AUC, Precision, Recall, and F1-score were prioritized over accuracy.

## Methodology

### 1. Data Preprocessing and Feature Engineering

Three feature groups were investigated:

- TF-IDF: up to 50,000 unigram and bigram features
- Metadata: 14 features representing missing fields and posting attributes
- Text statistics: 8 features describing textual characteristics

Logarithmic transformation, feature scaling, and feature weighting were applied where appropriate.

### 2. Model Development

The following approaches were evaluated:

- Complement Naive Bayes
- Logistic Regression
- Linear SVM
- Random Forest
- XGBoost
- Sentence embeddings with Logistic Regression
- Fine-tuned DistilBERT
- Ensemble learning

Hyperparameter optimization was performed using five-fold cross-validation for the selected classical models.

### 3. Final Model

The final classifier combines:

- Logistic Regression with TF-IDF, metadata, and text statistics
- Fine-tuned DistilBERT with a maximum input length of 256 tokens

The two model scores are averaged using equal weights.

A decision threshold of 0.30 was selected to prioritize the detection of fraudulent postings while managing false alarms.

## Model Performance

Final ensemble performance on the held-out test set of 2,410 job postings:

| Metric | Result |
| --- | ---: |
| PR-AUC | 0.876 |
| Accuracy | 97.9% |
| Precision | 73.0% |
| Recall | 83.2% |
| F1-score | 77.7% |

### Confusion Matrix

| Actual / Predicted | Legitimate | Fraudulent |
| --- | ---: | ---: |
| Legitimate | 2,270 | 33 |
| Fraudulent | 18 | 89 |

The ensemble detected 89 out of 107 fraudulent job postings in the test set.

## Additional Experiments

### Near-Duplicate Analysis

TF-IDF cosine similarity was used to investigate potential performance inflation caused by near-duplicate job postings across data splits.

Models were evaluated on both the complete validation set and a subset without highly similar training examples to better assess generalization.

### LLM-Based Classification

Google Gemini Flash-Lite was evaluated as a prompt-based classifier and compared with task-specific trained models.

A selective hybrid approach was also investigated, routing uncertain predictions to an LLM for additional assessment.

### Adversarial Robustness

Fraudulent postings were paraphrased using an LLM to evaluate model robustness against changes in writing style.

Adversarial training and balanced data augmentation were explored as potential defense mechanisms.

These experimental approaches were not incorporated into the final deployed classifier.

## Interactive Streamlit Application

The application includes:

- Real-time job posting analysis
- Fraud risk scoring
- Low, suspicious, and high-risk categories
- Example job postings
- Feature-level explanations for Logistic Regression
- Model performance visualizations
- Project methodology
- Manual error analysis

The application uses locally loaded trained models and does not require Gemini API access for its final classification workflow.

## Technologies

- Python
- Pandas, NumPy, SciPy
- Scikit-learn
- XGBoost
- PyTorch
- Hugging Face Transformers
- Sentence Transformers
- Google Gemini API (research experiments)
- Streamlit
- Altair
- Google Colab

## Repository Structure

```text
JobShield/
├── app.py
├── jobshield/
│   ├── model.py
│   ├── proje_bilgisi.py
│   └── ekranlar/
├── notebooks/
│   ├── proje.ipynb
│   ├── 02_embedding_bert.ipynb
│   └── 03_arayuz.ipynb
├── modeller/
│   └── model_dosyalari/
├── araclar/
├── veri/
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/unalcansuu/fake_job_posting_detection.git
cd fake_job_posting_detection
```

Python 3.12 is recommended.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### Model Files

The trained Logistic Regression model and preprocessing
artifacts are included in this repository.

The fine-tuned DistilBERT model is hosted on Hugging Face:

https://huggingface.co/unalcansuu/jobshield-distilbert

The application automatically downloads the model if it
is not available locally.

No personal API key is required for the final
classification workflow.


### Training Notebooks

The research notebooks were originally developed in Google Colab. Reproducing the training experiments requires the original dataset, appropriate Drive paths, and the corresponding notebook dependencies.

Gemini-based experiments require a personal API key stored securely in Colab Secrets.

## Limitations

- The model was trained on English-language job postings.
- Near-duplicate postings may inflate conventional evaluation scores.
- DistilBERT processes a maximum of 256 input tokens.
- The model may be sensitive to previously unseen fraud patterns and writing styles.
- Robustness experiments were conducted on limited samples.
- Model scores should not be interpreted as definitive proof of fraudulent activity.

JobShield AI is an educational decision-support prototype, not a replacement for independent verification of job postings.

## Authors

Cansu Ünal
Eda Nur Şahin
Meral Kılınç
Abdullah Almacık

## Project Status

- Model development: Completed
- Model evaluation: Completed
- Streamlit interface: Completed
- Public model hosting: Completed
- Online deployment: Completed