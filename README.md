# CV and Job Description Matcher

An AI-powered HR system that automatically analyses candidate CVs against a job description, scores the match, and sends personalised emails to applicants.

## What it does

- HR panel for managing the active job description
- Candidate self-service portal for CV submission
- Supports PDF and Word document uploads
- Azure AI extracts key phrases and named entities from both CV and job description
- Calculates a match score based on skill overlap
- Automatically emails candidates — success email if score above 70%, feedback email if below
- Applicant tracker showing all candidates ranked by match score
- SQLite database storing all applications

## Azure AI Services used

- Key Phrase Extraction
- Named Entity Recognition
- Sentiment Analysis
- Language Detection

## Pages

- / — HR Panel (manage job description, view stats)
- /apply — Candidate Portal (candidates submit their own CV)
- /applicants — Applicant Tracker (ranked results)

## Project structure

- app.py — Flask backend
- index.html — HR panel
- apply.html — Candidate portal
- applicants.html — Applicant tracker
- style.css — All styles
- main.js — HR panel JavaScript
- apply.js — Candidate portal JavaScript

## How to run locally

1. Clone the repository
2. Install dependencies: pip install flask requests python-dotenv pymupdf python-docx
3. Create a .env file with your credentials:
   KEY=your_azure_key
   EMAIL=your_gmail
   EMAIL_PASSWORD=your_gmail_app_password
4. Run: python app.py
5. Open http://127.0.0.1:5000

## Tech stack

- Python
- Flask
- Azure AI Language Service
- SQLite
- Gmail SMTP
- Microsoft Azure for Students

## Status

Production-ready prototype. Missing authentication and hosted deployment for full production use.
