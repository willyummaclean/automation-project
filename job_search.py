import requests
from bs4 import BeautifulSoup


headers = {
    'User-Agent': "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
}
search_url = "https://stateoftn-careers.ttcportals.com/search/job-family/information-technology/jobs?location=nashville&q=information+technology"
response = requests.get(url= search_url, headers=headers)
html_content = response.text
soup = BeautifulSoup(response.content, 'html5lib')
links = soup.select('div.jobs-section__item.padded-v-small a')
jobs = []
for link in links:
        # link = div.find('a')
        # if link:
            jobs.append({
                'title': link.get_text(strip=True),
                'url': link.get('href')
            })


#print(soup)
# print(links)
print(jobs)
