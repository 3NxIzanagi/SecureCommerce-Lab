# SecureCommerce Lab (SCL)

## Academic Information

- Course: Security in Computing and IT
- Course Code: COSC2539 | COSC2716
- Assessment: Assignment 2 - Programming-based Security Project
- Institution: RMIT University
- Assessment Type: Individual

## Project Overview

SecureCommerce Lab is a Python-based e-commerce security
laboratory designed to implement and experimentally evaluate
defense-in-depth security controls against six web application
attacks.

The project compares vulnerable and secured implementations
under controlled and reproducible laboratory conditions.

## Security Scope

The project investigates:

1. SQL Injection (SQLi)
2. Cross-Site Scripting (XSS)
3. OS Command Injection
4. Cross-Site Request Forgery (CSRF)
5. Insecure Direct Object Reference (IDOR)
6. Brute-force Authentication Attacks

## Proposed Novel Contribution

The Automated Defense-in-Depth Evaluation Framework (ADEF)
is designed to integrate:

- Automated Security Testing
- Quantitative Security Evaluation
- Defense Layer Ablation Testing
- Automated Security Reporting

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12.3 |
| Web Framework | Flask 3.1.3 |
| Database | SQLite 3.45.1 |
| Operating System | Ubuntu Desktop 24.04.5 LTS |
| Automated Testing | pytest 9.2.0 |
| Browser Testing | Playwright 1.65.3 |
| Data Analysis | pandas, NumPy, SciPy |
| Visualisation | Matplotlib |
| Threat Modelling | OWASP Threat Dragon |

## Environment Setup

Create a Python virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install the recorded dependencies:

    python -m pip install -r requirements-dev.txt

Install Chromium for browser-based testing:

    python -m playwright install --with-deps chromium

Verify dependency compatibility:

    python -m pip check

## Security and Ethical Notice

This project is intended exclusively for authorised
educational security experiments within an isolated
laboratory environment.

All experiments must use synthetic data and locally
hosted applications.

The vulnerable application must not be exposed to
external networks or production environments.

## Current Status

- Development environment prepared
- Python dependencies installed
- Local Git repository configured
- Application implementation pending
- Experimental evaluation pending

This documentation will be updated as implementation
and experimental evaluation progress.
