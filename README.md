🧠 Research Paper Summarizer using Gradio

This project allows users to summarize research papers from arXiv using state-of-the-art NLP models.
It automatically fetches abstracts or paper text from arXiv and generates concise summaries using a Transformer-based model (BART).

🚀 Live Demo: 👉 Click here to try it
(https://huggingface.co/spaces/aishwaryabagi/research-aggregator-summarizer)

🧩 Features

🔍 Fetches research papers directly from arXiv using the paper URL

✨ Generates clean and concise summaries using facebook/bart-large-cnn

⚡ Built with Gradio for an interactive and easy-to-use interface

☁️ Deployed on Hugging Face Spaces

🐳 Optional Docker setup for local containerized deployment

🧰 Tech Stack
Component	Technology
Frontend	Gradio
Backend	Python + Flask (optional earlier version)
NLP Model	facebook/bart-large-cnn (from Hugging Face Transformers)
Deployment	Hugging Face Spaces
Libraries	transformers, gradio, feedparser, requests, beautifulsoup4
⚙️ Installation (Run Locally)

Clone the Repository

git clone https://github.com/yourusername/research-paper-summarizer.git
cd research-paper-summarizer


Create Virtual Environment

python -m venv venv
source venv/bin/activate   # (Linux/Mac)
venv\Scripts\activate      # (Windows)


Install Dependencies

pip install -r requirements.txt


Run the App

python app.py


Then open the URL shown in your terminal (usually http://127.0.0.1:7860).

📦 requirements.txt
gradio
feedparser
requests
beautifulsoup4
python-dotenv
transformers
torch


📚 Example

Input:
🔗 https://arxiv.org/abs/1501.05039v1

Output Summary:

The paper explores the conceptual foundations of data science, introducing "datanature" as the body of data existing in cyberspace. It defines data science as the study of data laws and behaviors in datanature, distinct from traditional natural or social sciences.


👩‍💻 Author

[Aishwarya Bagi](https://www.linkedin.com/in/aishwaryabagi/)
📫 Connect on LinkedIn

⭐ Don’t forget to star this repo if you find it useful!
summarizes research paper abstract though link of research paper
