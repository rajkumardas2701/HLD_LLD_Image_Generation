import requests
from bs4 import BeautifulSoup

def search_ddg(topic, num_results=10):
    query = f"{topic} HLD system design. OR site:bytebytego.com OR site:medium.com OR site:geeksforgeeks.org"
    url = "https://html.duckduckgo.com/html/"
    
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    
    response = requests.post(url, data={"q": query}, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    links = []
    for result in soup.select(".result__a", limit=num_results):
        links.append(result["href"])

    return links


if __name__ == "__main__":
    topic = "Uber app"
    results = search_ddg(topic)

    for i, link in enumerate(results, 1):
        print(f"{i}. {link}")