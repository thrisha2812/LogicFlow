# LogicFlow – AI Bug Fixer 🚀

## 📌 Overview

LogicFlow is a self-healing software system that automatically detects, fixes, and validates code errors using a local AI model.

## ⚙️ Features

* Automated bug detection using test cases
* AI-powered code fixing using Ollama (CodeLlama)
* Autonomous repair loop (Pass@k)
* Real-time validation using pytest
* Fully local (no cloud dependency)

## 🔄 Workflow

1. Run test cases
2. Detect failure
3. Extract error message
4. Generate fixes using AI
5. Replace code
6. Repeat until tests pass

## 🧠 Tech Stack

* Python
* Ollama (LLM)
* CodeLlama
* Pytest
* Docker (optional)

## ▶️ How to Run

```bash
pip install ollama pytest
python main.py
```

## 🎯 Example

Buggy Code:

```python
return 3.14 * (r + r)
```

Fixed Code:

```python
return 3.14 * (r * r)
```

## 👨‍💻 Contribution

* AI Specialist: Implemented inference engine and repair loop
* Team Members: Error detection, parsing, testing modules

## 📌 Future Work

* VS Code Extension
* CI/CD Integration
* Auto Pull Request generation
