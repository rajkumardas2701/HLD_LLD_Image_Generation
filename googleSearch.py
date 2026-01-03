import requests

def google_search(topic, api_key, cx, num_results=10):
    query = f"high level design for {topic}"
    url = "https://customsearch.googleapis.com/customsearch/v1"

    params = {
        "key": api_key,
        "cx": cx,
        "q": query,
        "num": num_results
    }

    response = requests.get(url, params=params)
    data = response.json()

    return [item["link"] for item in data.get("items", [])]


if __name__ == "__main__":
    API_KEY = "AIzaSyAkdNH0CLb1JhDFPGHH2ehJhbLkCpWsYNU"
    CX = "001f5ac1a419a46c6"

    results = google_search("Payment Gateway", API_KEY, CX)
    for i, link in enumerate(results, 1):
        print(f"{i}. {link}")