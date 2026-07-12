# 🕵️ Fake Project Detector

An AI-powered tool that analyzes software projects and estimates whether a project is genuinely developed or largely AI-generated, cloned, or minimally modified. It evaluates repository structure, commit history, code quality, documentation, and development patterns to generate a project authenticity score.

> Built to help recruiters, mentors, hackathon judges, and developers verify the credibility of software projects.

---

## ✨ Features

- 🔍 Analyze GitHub repositories
- 📊 Generate Project Authenticity Score
- 🤖 Detect AI-generated code patterns
- 📁 Repository structure analysis
- 📝 README quality evaluation
- 💻 Code complexity analysis
- 📈 Git commit history inspection
- 🧠 Tech stack detection
- ⚠️ Identify suspicious project patterns
- 📄 Generate detailed analysis report

---

## 🚀 Problem Statement

With the rapid growth of AI coding assistants and copied GitHub repositories, it has become increasingly difficult to determine whether a developer genuinely built a project.

Fake Project Detector helps identify potentially copied, AI-generated, or low-effort projects by analyzing multiple repository characteristics instead of relying on a single metric.

---

## 🛠 Tech Stack

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask

### AI / Analysis
- Python
- GitHub API
- Static Code Analysis
- NLP Techniques

### Database
- SQLite

---

## 📂 Project Workflow

1. User enters GitHub Repository URL
2. Fetch repository metadata using GitHub API
3. Analyze:
   - Repository structure
   - Commit history
   - README quality
   - Code patterns
   - Technology stack
4. Calculate authenticity score
5. Display analysis dashboard
6. Export report

---

## 📊 Analysis Parameters

- Repository Activity
- Commit Frequency
- Contributor Analysis
- File Structure
- Documentation Quality
- Code Duplication
- AI-generated Code Indicators
- Project Complexity
- Folder Organization
- Development Consistency

---

---

## ⚙️ Installation

```bash
git clone https://github.com/aravindthiru29/Fake-project-detector.git

cd Fake-project-detector

pip install -r requirements.txt

python app.py
```

---

## 📁 Project Structure

```
Fake-project-detector/
│
├── app.py
├── requirements.txt
├── static/
├── templates/
├── models/
├── analyzer/
├── reports/
├── screenshots/
└── README.md
```

---

## 🎯 Future Enhancements

- AI model for code originality prediction
- Resume vs Project consistency analysis
- LinkedIn project verification
- Pull Request quality analysis
- ATS compatibility checking
- Team contribution analysis
- PDF report generation
- VS Code Extension

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to your branch
5. Open a Pull Request

---

## 📜 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Aravind T**

## ⭐ Support

If you found this project useful, please consider giving it a ⭐ on GitHub.
