import requests
from bs4 import BeautifulSoup

headers = {'User-Agent': "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.3.1 Safari/605.1.15"}
search_url = "https://stateoftn-careers.ttcportals.com/search/job-family/information-technology/jobs?location=nashville&q=information+technology"
response = requests.get(url= search_url, headers=headers)
html_content = response.text
soup = BeautifulSoup(response.content, 'html5lib')
print(soup.prettify())
