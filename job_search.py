import requests
import markup
from bs4 import BeautifulSoup

search_query = "information technology"
search_url = f"https://stateoftn-careers.ttcportals.com/search/jobs?q={search_query.replace(' ', '+')}"
response = requests.get(search_url)
html_content = response.text
soup = BeautifulSoup(markup, "html5lib")