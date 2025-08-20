import re
import spacy
from PyPDF2 import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from spacy.matcher import PhraseMatcher

# Load spaCy English NLP model
nlp = spacy.load("en_core_web_sm")  

def extract_text_from_file(file):
    """Extracts raw text from a PDF or DOCX file."""
    text = ""
    if file.filename.endswith('.pdf'):
        reader = PdfReader(file)
        text = ' '.join(page.extract_text() or "" for page in reader.pages)
    elif file.filename.endswith('.docx'):
        doc = Document(file)
        text = '\n'.join(para.text.strip() for para in doc.paragraphs)
    else:
        raise ValueError('Unsupported file format')
    return text

def extract_skills_spacy(text):
    """Extracts possible skills using spaCy Named Entity Recognition (NER)."""
    entity_labels = ["ORG", "PRODUCT", "SKILL"]  
    doc = nlp(text.lower())
    skills = {ent.text for ent in doc.ents if ent.label_ in entity_labels}
    return list(skills)

def extract_keywords_tfidf(text, num_keywords=10):
    """Extracts important keywords using TF-IDF."""
    text = re.sub(r'[^\w\s]', '', text.lower())  # Remove punctuation and lowercase
    vectorizer = TfidfVectorizer(stop_words=["address", "bachelor", "education", "john", "doe", "street"], max_features=num_keywords)
    tfidf_matrix = vectorizer.fit_transform([text])
    keywords = vectorizer.get_feature_names_out()
    return list(keywords)

def extract_skills_with_matcher(text):
    """Extracts predefined skills using spaCy PhraseMatcher."""
    skill_terms = [
    "data analysis",
    "accounting",
    "management",
    "Python",
    "Excel",
    "project management",
    "software development",
    "web development",
    "HTML",
    "CSS",
    "JavaScript",
    "React",
    "Node.js",
    "SQL",
    "NoSQL",
    "database management",
    "artificial intelligence",
    "blockchain",
    "business analysis",
    "quality assurance",
    "data visualization",
    "Tableau",
    "Power BI",
    "Google Analytics",
    "digital marketing",
    "search engine optimization",
    "social media management",
    "content creation",
    "graphic design",
    "ui design",
    "ux design",
    "Adobe Photoshop",
    "Adobe Illustrator",
    "R programming",
    "C++",
    "Java",
    "Scala",
    "Linux",
    "networking",
    "technical writing",
    "research and development",
    "event planning",
    "real estate",
    "mechanical engineering",
    "sales",
    "manager"
]

    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    patterns = [nlp(term) for term in skill_terms]
    matcher.add("SKILL_MATCH", None, *patterns)

    doc = nlp(text)
    matches = matcher(doc)
    skills = [doc[start:end].text for match_id, start, end in matches]
    return list(set(skills))

def extract_skills(file):
    """Main function to extract skills dynamically from resumes."""
    raw_text = extract_text_from_file(file)
    print(f"\n[DEBUG] Extracted text (first 500 chars):\n{raw_text[:500]}...\n")  

    # Extract skills using spaCy, PhraseMatcher, and TF-IDF
    skills_spacy = extract_skills_spacy(raw_text)
    skills_tfidf = extract_keywords_tfidf(raw_text)
    skills_matcher = extract_skills_with_matcher(raw_text)

    # Merge all methods and remove duplicates
    final_skills = list(set(skills_spacy + skills_tfidf + skills_matcher))
    print(f"\n[DEBUG] Extracted Skills (Merged): {final_skills}\n")
    return final_skills
