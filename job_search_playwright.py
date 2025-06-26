import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup


async def main():
    async with async_playwright() as pw:
        browser = await pw.firefox.launch(
            headless=False,
            proxy={
                'server': 'https://us-pr.oxylabs.io:10000',
                'username': 'customer-USERNAME',
                'password': 'PASSWORD'
            }
        )
        
        # Set up page with realistic headers
        page = await browser.new_page()
        await page.set_extra_http_headers({
            'User-Agent': "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        # Navigate to the Tennessee careers page
        search_url = "https://stateoftn-careers.ttcportals.com/search/job-family/information-technology/jobs?location=nashville&q=information+technology"
        await page.goto(search_url)
        
        # Wait for the page to load completely
        await page.wait_for_timeout(5000)
        
        # Wait for job listings to appear
        try:
            await page.wait_for_selector('div.jobs-section__item.padded-v-small a', timeout=10000)
            print("Job listings loaded successfully")
        except:
            print("Job listings didn't load in time, continuing anyway...")
        
        # Get the page content for BeautifulSoup parsing
        html_content = await page.content()
        soup = BeautifulSoup(html_content, 'html5lib')
        
        # Use your specific selector that you know works
        links = soup.select('div.jobs-section__item.padded-v-small a')
        
        if not links:
            print("No jobs found with your selector. Trying alternative selectors...")
            # Fallback selectors
            alternative_selectors = [
                'div.jobs-section__item a',
                '.job-listing a',
                '.job-item a',
                'article a'
            ]
            
            for selector in alternative_selectors:
                links = soup.select(selector)
                if links:
                    print(f"Found {len(links)} jobs using selector: {selector}")
                    break
        
        if not links:
            print("No job links found. Here's the page structure:")
            print(soup.prettify()[:2000])  # Print first 2000 characters for debugging
            await browser.close()
            return
        
        jobs = []
        base_url = "https://stateoftn-careers.ttcportals.com"
        
        for link in links:
            job_data = {
                'title': link.get_text(strip=True),
                'url': link.get('href')
            }
            
            # Make sure URL is absolute
            if job_data['url'] and not job_data['url'].startswith('http'):
                job_data['url'] = base_url + job_data['url']
            
            # Try to get additional info from the parent container
            parent = link.find_parent('div', class_='jobs-section__item')
            if parent:
                # Look for location info
                location_elem = parent.find(class_='location') or parent.find(text=lambda text: text and 'Nashville' in text)
                if location_elem:
                    job_data['location'] = location_elem.strip() if isinstance(location_elem, str) else location_elem.get_text(strip=True)
                
                # Look for department info
                dept_elem = parent.find(class_='department') or parent.find(class_='job-category')
                if dept_elem:
                    job_data['department'] = dept_elem.get_text(strip=True)
                
                # Look for posted date
                date_elem = parent.find(class_='posted-date') or parent.find(class_='date')
                if date_elem:
                    job_data['posted_date'] = date_elem.get_text(strip=True)
            
            jobs.append(job_data)
        
        # Print results
        print(f"\nFound {len(jobs)} jobs:")
        for i, job in enumerate(jobs, 1):
            print(f"\n--- Job {i} ---")
            for key, value in job.items():
                if value:
                    print(f"{key}: {value}")
        
        # Optionally scrape individual job pages for more details
        if jobs and len(jobs) > 0:
            print(f"\nScraping details from first job: {jobs[0]['title']}")
            if jobs[0]['url']:
                await scrape_job_details(page, jobs[0]['url'])
        
        await browser.close()


async def scrape_job_details(page, job_url):
    """Scrape additional details from individual job pages"""
    try:
        await page.goto(job_url)
        await page.wait_for_timeout(3000)
        
        # Get the job detail page content
        detail_html = await page.content()
        detail_soup = BeautifulSoup(detail_html, 'html5lib')
        
        # Common selectors for job detail pages
        job_details = {}
        
        # Job description
        desc_selectors = ['.job-description', '.description', '.job-details', '.content']
        for selector in desc_selectors:
            desc_elem = detail_soup.select_one(selector)
            if desc_elem:
                job_details['description'] = desc_elem.get_text(strip=True)[:500] + "..."  # First 500 chars
                break
        
        # Requirements
        req_selectors = ['.requirements', '.qualifications', '.job-requirements']
        for selector in req_selectors:
            req_elem = detail_soup.select_one(selector)
            if req_elem:
                job_details['requirements'] = req_elem.get_text(strip=True)[:300] + "..."
                break
        
        # Salary (if available)
        salary_selectors = ['.salary', '.pay', '.compensation']
        for selector in salary_selectors:
            salary_elem = detail_soup.select_one(selector)
            if salary_elem:
                job_details['salary'] = salary_elem.get_text(strip=True)
                break
        
        print("\n--- Job Details ---")
        for key, value in job_details.items():
            if value:
                print(f"{key}: {value[:200]}...")
                
    except Exception as e:
        print(f"Error scraping job details: {e}")


if __name__ == '__main__':
    asyncio.run(main())