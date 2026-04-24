

import os
import urllib.parse
from playwright.sync_api import sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright_stealth import stealth_sync
import pymongo
import time
import openai
import json
import asyncio
import asyncio
from playwright.async_api import async_playwright
# from playwright_stealth import stealth_async



Careers = ["career","careers","job","jobs","join-us","joinus","vacancy","vacancies","work-with-us","workwithus","our-vision","vision"]
Interview_process = ["interview","interviewing" "hiring-process", "how-to-join-us","selection", "how-we-hire", "recruitment", "hiring-tips","getting-hired","prepare","students","graduates","early-careers","interview-guide","employment","Howwehire","early-applicant"]
Culture = ["culture", "life-at", "lifeat", "life_with", "lifewith", "our-values", "values", "benefits","work-with-us", "society&culture"]
About = ["about", "about-us", "who-we-are", "our-story","our-work","our-company","our-approach"]
home = ["home", "homepage", "main", "company","our-company"]


main_folder = "D:/company_culture_and_interview_data2"
os.makedirs(main_folder, exist_ok=True)

# Function to call OpenAI and extract structured data
def extract_company_analysis(company_id: str,company_name: str, content: str) -> dict:
    company_analysis_schema = {
                            "type": "object",
                            "required": [
                                "company_id",
                                "company_name",
                                "culture",
                                "values",
                                "keyFocus",
                                "interviewProcess",
                                "diversityAndInclusion",
                                "impactfulWork",
                                "independenceAndAutonomy",
                                "innovativeProductAndTech",
                                "mentorshipAndCareerDevelopment",
                                "progressiveLeadership",
                                "recognitionAndReward",
                                "roleMobility",
                                "socialResponsibilityAndSustainability",
                                "transparencyAndCommunication",
                                "workLifeBalance",
                                "summary"
                            ],
                            "properties": {
                                field: {"type": ["string"]}
                                for field in [
                                    "company_id",
                                    "company_name",
                                    "culture",
                                    "values",
                                    "keyFocus",
                                    "interviewProcess",
                                    "diversityAndInclusion",
                                    "impactfulWork",
                                    "independenceAndAutonomy",
                                    "innovativeProductAndTech",
                                    "mentorshipAndCareerDevelopment",
                                    "progressiveLeadership",
                                    "recognitionAndReward",
                                    "roleMobility",
                                    "socialResponsibilityAndSustainability",
                                    "transparencyAndCommunication",
                                    "workLifeBalance",
                                    "summary"
                                ]
                            }
                        }
    openai.api_key = "OPEN_API_KEY"
    
    prompt = f'''
        You are a professional assistant. Analyze the following content for "{company_name}":"{content}"
        
        Extract company-related cultural and workplace insights. If the content does not mention a field, infer or fetch relevant widely-known information about "{company_name}" based on general knowledge (e.g., public reputation, common practices, known culture/values). Do not leave any field empty.
        
        Return ONLY valid JSON in this structure:
        
        {{
            "company_name": "{company_name}",
            "compamy_id": "{company_id}",
            "culture": "",
            "values": "",
            "keyFocus": "",
            "interviewProcess": "",
            "diversityAndInclusion": "",
            "impactfulWork": "",
            "independenceAndAutonomy": "",
            "innovativeProductAndTech": "",
            "mentorshipAndCareerDevelopment": "",
            "progressiveLeadership": "",
            "recognitionAndReward": "",
            "roleMobility": "",
            "socialResponsibilityAndSustainability": "",
            "transparencyAndCommunication": "",
            "workLifeBalance": "",
            "summary": ""
        }}
        
        Rules:
        1. If content has the info → extract it.
        2. If missing → generate realistic company-specific details using widely-known public/company reputation.
        3. Never return placeholders or empty strings.
        4. Output JSON only, no extra text.
        5. Must be valid JSON loadable by json.loads.
        '''
        
    system_prompt = '''
        You are a professional assistant. Output strictly valid JSON only. No explanations.
        '''
    # Call LLM
    response = openai.chat.completions.create(
                                            model="gpt-4.1-nano",  # use gpt-4.1 or newer, nano may not fully support schema mode
                                            messages=[
                                                 {"role": "system", "content": system_prompt},
                                                {"role": "user", "content": prompt}],
                                            response_format={
                                                        "type": "json_schema",
                                                        "json_schema": {
                                                            "name": "company_analysis",
                                                            "schema": company_analysis_schema}
                                                        })
    raw_output = response.choices[0].message.content  # Already a Python dict
    return raw_output

proprocessed_urls = set()
processed_companies = set()

#connect to mongo and fetch the urls
def databse_connection():
    client = pymongo.MongoClient("Mondodb_conneccton")

    # kinnective database checking the company culture collecected companies
    db = client["Kinnective"]
    coll = db["companies"]
    coll1 = db["company_culture"]
    coll2 = db["company_demographics(crunchbase)"]
    company_name = set(item["company_name"] for item in coll1.find({"company_name": {"$exists": True}}, {"company_name": 1}))
    # print(f"company culture collected names:{len(company_name)}")

#     #kinnective_beta database collecting the company names
    db_1 = client["kinnective_beta"]
    collection = db_1["companies"]
    names = set(item["name"] for item in collection.find({"name": {"$exists": True}}, {"name": 1}))
    # print(f"find the names:{len(names)}")
    industry = set(item["industry"] for item in collection.find({"industry": {"$exists": True}}, {"industry": 1}))
    data = collection.find({"name": {"$exists": True}, "url": {"$exists": True},"industry":{"$exists":True},"company_domain":{"$exists":True},"company_id":{"$exists":True}}, {"name": 1, "url": 1, "company_id": 1, "industry": 1, "company_domain": 1})

    # unique_domains = list(collection.aggregate(pipeline))

    # unique_domain_values = [doc["company_id"] for doc in unique_domains if doc["company_id"] is not None]

    # unique_docs = list(collection.find({"company_domain": {"$in": unique_domain_values}}))

    # print(f"Unique domains found: {len(unique_docs)}")
    # for doc in unique_docs:
    #     # print(doc)
    #     print({"company_domain": doc.get("company_domain")})
#     piplelines = {"$match": {"company_domain": {"$exists": True}}}

    # unique_data = {}
    # for item in data:
    #     domain = item.get('company_domain')
    #     if domain not in unique_data:
    #         unique_data[domain] = item  # keep the first occurrence

    # # Convert to a list
    # unique_docs = list(unique_data.values())



    # value = databse_connection()
    # print(len(value))
    matched_names = company_name & names
    # print(len(matched_names))
    not_matched_names = names - matched_names
    # print(len(not_matched_names))
    # print(not_matched_names)

    urls = data[0:]


    base_urls = []
    industry_list = []
    # intustry_list = ["Business","Business Products & Services","Software","Technology","Technology and Digital Services",
    #                 "Technology and Entertainment","IT Services","Information Services","Information Technology","Financial Data and Analytics",
    #                 "Financial Information Services","Financial Trading"]
    for item in urls:
        if item.get("name") in not_matched_names and item.get("industry") not in industry_list :
            url = item["url"]
            if url.strip() == "":
                url = item["company_domain"]

            base_urls.append((item["name"], item["company_id"],url, item["industry"]))
    base_urls = base_urls[1370:]
    # print(len(base_url))
    print(len(base_urls))
    return base_urls
base_urls = databse_connection()
# print(len(base_urls))
# print(base_urls)

def save_html_content(company_name, company_id,base_url, careers_url, about_url,
                      interview_links, culture_links, home_url, page_contents, industry):
    main_folder = "D:/company_culture_and_interview_data2"
    # safe_company = company_name.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_").replace("?", "_").replace("\"", "_").replace("<", "_").replace(">", "_").replace("|", "_")
    # safe_industry = industry.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_").replace("?", "_").replace("\"", "_").replace("<", "_").replace(">", "_").replace("|", "_")
    industry_folder = os.path.join(main_folder, industry)
    not_founded_folder = os.path.join(industry_folder, "not_found")

    # Ensure directories exist
    os.makedirs(industry_folder, exist_ok=True)
    os.makedirs(not_founded_folder, exist_ok=True)
    # os.makedirs(os.path.dirname(industry_folder), exist_ok=True)
    # os.makedirs(os.path.dirname(not_founded_folder), exist_ok=True)


    # Decide folder based on whether content exists
    has_content = any([
        page_contents.get("home"),
        page_contents.get("careers"),
        page_contents.get("about")
    ]) or interview_links or culture_links

    save_folder = industry_folder if has_content else not_founded_folder
    filename = os.path.join(save_folder, f"{company_name}.txt")

    # Build file content in buffer
    buffer = []
    buffer.append(f"company_id: {company_id}\n")
    buffer.append(f"Company: {company_name}\n")
    buffer.append(f"Main URL: {base_url}\n")
    buffer.append(f"Careers URL: {careers_url if careers_url else 'Not found'}\n")
    buffer.append(f"About URL: {about_url if about_url else 'Not found'}\n")
    buffer.append(f"Home URL: {home_url if home_url else 'Not found'}\n\n")
    # if isinstance(interview_links, str):
    #     interview_links = [interview_links]
    # if isinstance(culture_links, str):
    #     culture_links = [culture_links]

    if page_contents.get("home"):
        buffer.append("=== Homepage ===\n")
        buffer.append(page_contents["home"] + "\n\n")

    if page_contents.get("careers"):
        buffer.append("=== Careers Page ===\n")
        buffer.append(page_contents["careers"] + "\n\n")

    if page_contents.get("about"):
        buffer.append("=== About Page ===\n")
        buffer.append(page_contents["about"] + "\n\n")

    buffer.append("=== Interview Process Pages ===\n")
    if isinstance(interview_links, str):
        interview_links = [interview_links]

        for i, url in enumerate(interview_links, 1):
            buffer.append(f"\n--- {url} ---\n")
            buffer.append(page_contents.get(f"interview_{i}", "") + "\n")
    if isinstance(culture_links, str):
        culture_links = [culture_links]

        buffer.append("\n=== Culture Pages ===\n")
        for i, url in enumerate(culture_links, 1):
            buffer.append(f"\n--- {url} ---\n")
            buffer.append(page_contents.get(f"culture_{i}", "") + "\n")

    # Join buffer
    final_text = "".join(buffer)

    # Skip if content too small (≤ 2KB)
    if len(final_text.encode("utf-8")) <= 2048:
        print(f"Skipping {company_name} — content too small ({len(final_text.encode('utf-8'))} bytes)")
        filename = os.path.join(not_founded_folder, f"{company_name}.txt")
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(final_text)
        except Exception as e:
            print(f"Error saving file for {company_name}: {e}")
        return final_text

    # Save file
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(final_text)

        folder_type = "industry folder" if has_content else "not_found folder"
        print(f"Data saved for {company_name} → {filename} ({folder_type})")
    except Exception as e:
        print(f"Error saving file for {company_name}: {e}")
    return final_text

def collect_the_page_links(page, base_url):
    careers_url = None
    about_url = None
    home_url = None
    interview_links = []
    culture_links = []

    try:
        anchors = page.query_selector_all("a")
        for anchor in anchors:
            href = anchor.get_attribute("href")
            if href:
                href_lower = href.lower()
                full_url = urllib.parse.urljoin(base_url, href)

                if any(keyword in href_lower for keyword in Careers) and not careers_url:
                    careers_url = full_url
                elif any(keyword in href_lower for keyword in About) and not about_url:
                    about_url = full_url
                elif any(keyword in href_lower for keyword in home) and not home_url:
                    home_url = full_url
                elif any(keyword in href_lower for keyword in Interview_process) and not interview_links:
                    if full_url not in interview_links:
                        interview_links.append(full_url)
                elif any(keyword in href_lower for keyword in Culture) and not culture_links:
                    if full_url not in culture_links:
                        culture_links.append(full_url)
               
    except Exception as e:
        print(f"Error collecting links from {base_url}: {e}")

    # always return lists
    return careers_url, about_url, interview_links, culture_links, home_url


def fetch_page_content(page, company_name, company_id, base_url, industry):
    page_contents = {}
    interview_links, culture_links = [], []
    careers_url, about_url, home_url = None, None, None

    try:
        response = page.goto(base_url, timeout=200000, wait_until="domcontentloaded")
        if not response or response.status != 200:
            final_text=save_html_content(company_name, company_id, base_url, None, None, [], [], None, {}, industry)
            return final_text
    except Exception:
        final_text=save_html_content(company_name, company_id, base_url, None, None, [], [], None, {}, industry)
        return final_text

    page.wait_for_timeout(5000)

    # Collect all relevant links from the homepage
    careers_url, about_url, interview_links, culture_links, home_url = collect_the_page_links(page, base_url)

    # Ensure lists are valid
    if interview_links is None:
        interview_links = []
    if culture_links is None:
        culture_links = []

    # Save homepage text
    try:
        page_contents["home"] = page.inner_text("body")
    except:
        page_contents["home"] = ""

    # Visit Careers, About, and Home pages to extract additional content
    for url, key_name in [(careers_url, "careers"), (about_url, "about"), (home_url, "home")]:
        if url:
            try:
                page.goto(url, timeout=200000)
                page.wait_for_timeout(8000)
                i_links, c_links, _, _, _ = collect_the_page_links(page, base_url)
                interview_links += i_links
                culture_links += c_links
                try:
                    page_contents[key_name] = page.inner_text("body")
                except:
                    page_contents[key_name] = ""
            except:
                continue

    # Visit each interview page and collect text
    for i, url in enumerate(interview_links, 1):
        try:
            page.goto(url, timeout=200000)
            page.wait_for_timeout(5000)
            page_contents[f"interview_{i}"] = page.inner_text("body")
        except:
            page_contents[f"interview_{i}"] = ""

    # Visit each culture page and collect text
    for i, url in enumerate(culture_links, 1):
        try:
            page.goto(url, timeout=200000)
            page.wait_for_timeout(5000)
            page_contents[f"culture_{i}"] = page.inner_text("body")
        except:
            page_contents[f"culture_{i}"] = ""

    # Save all collected data to local folders
    final_text=save_html_content(company_name, company_id, base_url, careers_url, about_url, interview_links, culture_links, home_url, page_contents, industry)
    return final_text


def validate_json_structure(file_path: str, output_file: str,company_id: str):
    if not os.path.exists(file_path) or "not_found" in file_path:
        print(f"Skipping {file_path} — not found or invalid folder")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return

    # Extract company name
    company_name = os.path.basename(file_path).replace(".txt", "")
    

    # Call your OpenAI or internal extractor
    analysis = extract_company_analysis(company_id,company_name, content)

    # Pretty print line by line
    print(f"\n{company_name} Analysis Result:")
    if isinstance(analysis, str):
        try:
            analysis = json.loads(analysis)
        except json.JSONDecodeError:
            print(f"Invalid JSON for {file_path}")
            return


    # Load existing JSON if available
    if os.path.exists(output_file):
        with open(output_file, "r", encoding="utf-8") as f:
            try:
                existing_data = json.load(f)
            except json.JSONDecodeError:
                existing_data = {}
    else:
        existing_data = {}

    # Add or update company entry
    existing_data[company_name] = analysis

    # Save updated JSON file
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=6)

    print(f"{company_name} added to {output_file}")    
    return analysis
# ---------------- Main ---------------- #
def main():
    time.sleep(5)
    base_urls = databse_connection()
    json_folder = "D:/company_culture_data_json2"
    os.makedirs(json_folder, exist_ok=True)
    output_file = os.path.join(json_folder, "company_culture_results.json")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        # stealth_sync(page)  # Uncomment if you have stealth support

        for idx, (company_name, company_id, base_url, industry) in enumerate(base_urls, start=1370):
            print(f"[{idx}] Scraping {company_name} ({industry})")
            start_time = time.time()
            fetch_page_content(page, company_name, company_id, base_url, industry)
            saved_file = os.path.join(main_folder, industry, f"{company_name}.txt")
            elapsed_time = time.time() - start_time
            print(f"Completed {company_name} in {elapsed_time:.2f} seconds")

            time.sleep(5)
        
            if os.path.exists(saved_file) and "not_found" not in saved_file:
                print(f"Processing {company_name} → JSON conversion")
                analysis = validate_json_structure(saved_file, output_file,company_id)
                if analysis:
                    save_data_to_mongo(analysis, company_name)
                else:
                    print(f"No valid analysis data for {company_name}")
            else:
                print(f"Skipping {company_name} — file missing or invalid")

            print(f"Completed {company_name}")
            elapsed_time = time.time() - start_time
            print(f"Completed {company_name} in {elapsed_time:.2f} seconds")
            print("-" * 60)

            time.sleep(5)
            # if analysis:
            # save_data_to_mongo()
            #     print(f"Data saved to MongoDB for {company_name}")
            # else:
            #     print(f"No analysis data to save for {company_name}")
            
            time.sleep(3)


def save_data_to_mongo(data: dict, company_name: str):
    if not data:
        print(f"No data to save for {company_name}.")
        return
    
    # --- Connect to MongoDB ---
    client = pymongo.MongoClient("mongo_connection")
    # colient = databse_connection()

    db = client["Kinnective"]
    coll = db["company_culture"]

    # --- Check if this company already exists (case-insensitive match) ---
    existing_doc = coll.find_one({"company_name": {"$regex": f"^{company_name}$", "$options": "i"}})

    if existing_doc:
        print(f"'{company_name}' already exists in MongoDB. Skipping insert.")
        return

    # --- Insert new record ---
    coll.insert_one(data)
    print(f"Data successfully saved to MongoDB for '{company_name}'.")

if __name__ == "__main__":
    main()
