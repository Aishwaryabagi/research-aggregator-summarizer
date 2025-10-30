import gradio as gr
import feedparser
import requests
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
import urllib.parse
import os
from dotenv import load_dotenv
from transformers import pipeline

# ----------------- Load API Key and Model -----------------
load_dotenv()
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")


# ----------------- Fetchers -----------------
def fetch_arxiv(query, max_results=5):
    base_url = "http://export.arxiv.org/api/query?"
    encoded_query = urllib.parse.quote(query)
    search_url = f"{base_url}search_query=all:{encoded_query}&start=0&max_results={max_results}"
    feed = feedparser.parse(search_url)

    papers = []
    for entry in feed.entries:
        papers.append({
            "title": entry.title,
            "authors": ", ".join(author.name for author in entry.authors),
            "summary": entry.summary[:300] + "...",
            "url": entry.link,
            "published": entry.published,
            "source": "arXiv"
        })
    return papers


def fetch_pubmed(query, max_results=5):
    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    search_url = f"{base_url}esearch.fcgi"
    params = {"db": "pubmed", "term": query, "retmax": max_results, "retmode": "json"}
    search_res = requests.get(search_url, params=params).json()
    id_list = search_res.get("esearchresult", {}).get("idlist", [])

    if not id_list:
        return []

    fetch_url = f"{base_url}efetch.fcgi"
    params = {"db": "pubmed", "id": ",".join(id_list), "retmode": "xml"}
    fetch_res = requests.get(fetch_url, params=params)
    root = ET.fromstring(fetch_res.text)

    papers = []
    for article in root.findall(".//PubmedArticle"):
        title = article.findtext(".//ArticleTitle", default="No Title")
        authors = []
        for author in article.findall(".//Author"):
            last = author.findtext("LastName", "")
            fore = author.findtext("ForeName", "")
            if last or fore:
                authors.append(f"{fore} {last}".strip())
        pub_date = article.findtext(".//PubDate/Year", default="Unknown")
        url = f"https://pubmed.ncbi.nlm.nih.gov/{article.findtext('.//PMID')}/"

        papers.append({
            "title": title,
            "authors": ", ".join(authors),
            "summary": "Abstract not extracted",
            "url": url,
            "published": pub_date,
            "source": "PubMed"
        })
    return papers


def fetch_springer(query, max_results=5):
    SPRINGER_API_KEY = os.getenv("SPRINGER_API_KEY")
    if not SPRINGER_API_KEY:
        return []

    url = "http://api.springernature.com/metadata/json"
    params = {"q": query, "p": max_results, "api_key": SPRINGER_API_KEY}
    response = requests.get(url, params=params)
    if response.status_code != 200:
        return []

    data = response.json()
    papers = []
    for record in data.get("records", []):
        title = record.get("title", "No title")
        authors = record.get("creators", [])
        authors_str = ", ".join(a.get("creator", "Unknown") for a in authors)
        abstract = record.get("abstract", "No abstract available")
        url = record.get("url", [{}])[0].get("value", "#")
        publication_date = record.get("publicationDate", "Unknown")

        papers.append({
            "title": title,
            "authors": authors_str,
            "summary": abstract[:300] + "...",
            "url": url,
            "published": publication_date,
            "source": "Springer"
        })
    return papers


# ----------------- Summarization Logic -----------------
def summarize_paper(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        abstract_tag = None
        if "pubmed" in url:
            abstract_tag = soup.find("div", class_="abstract-content")
        elif "arxiv" in url:
            abstract_tag = soup.find("blockquote", class_="abstract")
        else:
            abstract_tag = soup.find("p", string=lambda text: text and "abstract" in text.lower())

        if not abstract_tag:
            return "⚠️ Could not find abstract in this paper."

        abstract = abstract_tag.get_text(strip=True).replace("Abstract:", "")

        summary = summarizer(
            abstract,
            max_length=200,
            min_length=60,
            do_sample=False
        )[0]['summary_text']

        return "🔹 " + summary

    except Exception as e:
        return f"⚠️ Failed to summarize: {str(e)}"


# ----------------- Gradio UI Logic -----------------
def search_papers(query):
    if not query:
        return "Please enter a search query.", None

    arxiv = fetch_arxiv(query)
    pubmed = fetch_pubmed(query)
    springer = fetch_springer(query)

    results = arxiv + pubmed + springer

    if not results:
        return "No results found.", None

    display = ""
    for paper in results:
        display += f"### 🧠 {paper['title']}\n"
        display += f"**Authors:** {paper['authors']}\n\n"
        display += f"**Abstract Preview:** {paper['summary']}\n\n"
        display += f"**Published:** {paper['published']} | **Source:** {paper['source']}\n"
        display += f"[🔗 View Paper]({paper['url']})\n\n"
        display += f"👉 To summarize, paste this link below and click *Summarize Abstract*.\n\n---\n"

    return display, ""


# ----------------- Gradio App -----------------
with gr.Blocks(title="Research Paper Aggregator & Summarizer") as demo:
    gr.Markdown("# 🔍 Research Paper Aggregator & Summarizer")
    gr.Markdown("Search research papers from arXiv, PubMed, and Springer — then summarize real abstracts directly from their links.")

    query = gr.Textbox(label="Enter your research topic:")
    search_btn = gr.Button("Search Papers")

    output_box = gr.Markdown()
    link_input = gr.Textbox(label="Paste a paper link to summarize:")
    summarize_btn = gr.Button("Summarize Abstract")
    summary_output = gr.Textbox(label="Summary Output:")

    search_btn.click(search_papers, inputs=query, outputs=[output_box, link_input])
    summarize_btn.click(summarize_paper, inputs=link_input, outputs=summary_output)


if __name__ == "__main__":
    demo.launch()
