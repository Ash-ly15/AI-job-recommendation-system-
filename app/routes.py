from flask import render_template, request, redirect, url_for
from app import app
from nlp.skill_extractor import extract_skills
from scraper.job_scraper import scrape_jobs

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['resume']
        if file:
            print(f"File uploaded: {file.filename}")  # Debugging
            skills = extract_skills(file)
            print(f"Extracted skills: {skills}")  # Debugging
            jobs = scrape_jobs(skills)
            print(f"Scraped jobs: {jobs}")  # Debugging
            return render_template('results.html', jobs=jobs)
        else:
            print("No file uploaded")  # Debugging
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)