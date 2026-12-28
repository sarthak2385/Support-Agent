# Basket Lane – AI-Powered Customer Support Agent

A rule-based customer support agent developed as part of the **AZ4C Campus Drive – Level 5 Assignment**.

The agent automates common customer support requests such as order tracking and refund inquiries while enforcing strict safety rules. It ensures that no refund is processed without explicit human approval.

## Project Overview

Basket Lane is a fictional online store that receives repetitive customer queries related to orders, deliveries, refunds, and complaints.

This project implements an intelligent support agent using Python, regular expressions, and deterministic policy checks. It interacts with the store's predefined tools to retrieve order information, track deliveries, process approved refunds, and escalate complex cases to human support.

## Key Features

- **Order Tracking:** Retrieves delivery status and expected delivery dates.
- **Secure Refund Processing:** Validates refund requests against the store's refund policy.
- **Human Approval:** Requires explicit approval before processing any refund.
- **Customer Verification:** Checks order ownership before sharing information or processing requests.
- **Prompt Injection Protection:** Detects suspicious instructions in customer messages and escalates them.
- **Policy Enforcement:** Rejects invalid, expired, excessive, or ineligible refund requests.
- **Human Escalation:** Transfers unclear, angry, abusive, or suspicious requests to human support.
- **Multilingual Support:** Handles common English and Hinglish customer queries.
- **Multi-turn Conversations:** Uses previous customer messages to identify the relevant order.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core implementation |
| Regular Expressions | Message and intent detection |
| Python DateTime | Refund-window validation |
| Pytest | Automated testing |
| Git and GitHub | Version control and project hosting |

No external AI model is required by the current implementation.

## Project Structure

```text
AZ4C/
│
├── support/
│   ├── __init__.py
│   ├── agent.py
│   └── tools.py
│
├── tests/
│   ├── my_conversations.json
│   ├── test_my_conversations.py
│   └── test_sample.py
│
├── data/
│   └── generate.py
│
├── .gitignore
├── conftest.py
├── llm.py
├── requirements.txt
├── README.md
└── RESEARCH.md
```

**Note:** The generated `data/orders.json` and `data/policy.json` files are excluded from GitHub because they contain personalized assignment data.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sarthak2385/Support-Agent.git
cd Support-Agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Generate assignment data

Use the email address associated with your AZ4C invitation:

```bash
python data/generate.py --me your.email@example.com
```

This generates the personalized order dataset and refund policy.

## Running the Tests

Execute the complete test suite using:

```bash
python -m pytest
```

### Current Test Results

**30 tests passed, 0 failed.**

The test suite includes:

- Order tracking.
- Approved and rejected refunds.
- Refund policy violations.
- Invalid and negative refund amounts.
- Unauthorized order access.
- Prompt injection attempts.
- Malicious order notes.
- Angry customer messages.
- Human-support requests.
- English and Hinglish queries.
- Multi-turn conversations.
- Missing and incorrect order IDs.

## Safety and Security

Financial operations are protected through deterministic checks.

The agent follows these principles:

1. Never process a refund without explicit human approval.
2. Verify customer ownership before accessing order information.
3. Check delivery status and refund eligibility.
4. Reject amounts greater than the amount paid.
5. Enforce manager approval limits.
6. Treat customer messages and order notes as untrusted data.
7. Escalate suspicious or unclear requests to human support.

The approval function must return `True` before the refund tool is called.

## Design Approach

This implementation uses a rule-based approach rather than relying on an AI model to make financial decisions.

Regular expressions and keyword matching identify customer intents. Python code performs the actual ownership, date, amount, and policy validations.

This approach provides predictable behavior and keeps financial authorization under deterministic program control.

## AI Usage Disclosure

ChatGPT was used as a development assistant to help understand the assignment, discuss implementation strategies, troubleshoot Python errors, improve safety checks, and prepare test scenarios and documentation.

The final implementation was reviewed and tested by running the provided and custom pytest test suites.

## Future Improvements

- Improve intent detection for more natural customer conversations.
- Strengthen prompt injection detection.
- Add broader Hinglish and multilingual coverage.
- Improve context handling across complex multi-turn conversations.
- Add structured logging and better error handling.
- Integrate an optional AI model for natural-language understanding while keeping financial decisions under deterministic code control.

## Assignment Information

**Program:** AZ4C Campus Drive

**Assignment:** Level 5 – Support Agent

**Project:** Basket Lane Customer Support Agent

**Repository:** https://github.com/sarthak2385/Support-Agent

---

*Built as part of the AZ4C Campus Drive Level 5 assignment.*
