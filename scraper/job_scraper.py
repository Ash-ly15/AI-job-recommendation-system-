from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

def scrape_jobs(skills):
    """
    Scrape job listings from Naukri based on the provided skills using Selenium.

    Args:
        skills (list): List of skills to search for in job postings.

    Returns:
        list: A list of job dictionaries containing title, company, location, and URL.
    """
    # Enhanced cleanup for skills
    stopwords = {"skills", "address", "team", "work", "company", "industry", "results", 
    "resume", "summary", "individual", "talented", "education", "degree",
    "certified", "employee", "location", "role", "organization", "documents",
    "in", "with", "to", "and", "of", "intern", "university", "college", 
    "institute", "school", "institution"}

    valid_skills = [word for word in skills if word.isalpha() and len(word) > 2 and word.lower() not in stopwords]
    skill_query = "-".join(valid_skills)
    param_query = "%20".join(valid_skills)

    # Construct the URL
    url = f"https://www.naukri.com/{skill_query}-jobs?k={param_query}"
    print(f"Scraping URL: {url}")  

    #  Set up Selenium WebDriver
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920x1080")
    options.add_argument("--no-sandbox")  
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")  # Avoid bot detection
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        driver.get(url)  

        #  Wait for job listings to load
        job_listings = WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "srp-jobtuple-wrapper"))
        )

        #  Extract job details
        jobs = []
        for job in job_listings:
            try:
                # Job title
                title_tag = job.find_element(By.CLASS_NAME, "title")
                title = title_tag.get_attribute("title")
                job_url = title_tag.get_attribute("href")

                # Company name
                company_tag = job.find_element(By.CLASS_NAME, "comp-name")
                company = company_tag.get_attribute("title")

                # Location
                location_tag = job.find_element(By.CLASS_NAME, "locWdth")
                location = location_tag.get_attribute("title")

                # Append the job details
                jobs.append({
                    "title": title.strip(),
                    "company": company.strip(),
                    "location": location.strip(),
                    "url": job_url.strip()
                })
            except Exception as e:
                print(f"Error extracting job details: {e}")

        print(f"Fetched {len(jobs)} jobs.")  
        return jobs

    except Exception as e:
        print(f"Error during scraping: {e}")
        return []
    finally:
        driver.quit()
