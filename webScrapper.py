# webScrapper.py - Updated with Playwright
import requests
from bs4 import BeautifulSoup
from duckduckSearch import search_ddg
import time
import json
from playwright.sync_api import sync_playwright

def scrape_url_with_playwright(url, timeout=30000):
    """Scrape JavaScript-rendered content using Playwright"""
    
    try:
        with sync_playwright() as p:
            # Launch browser (use chromium, firefox, or webkit)
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # Go to URL and wait for content to load
            page.goto(url, timeout=timeout, wait_until="networkidle")
            
            # Wait for main content to appear (adjust selector based on site)
            try:
                page.wait_for_selector('article, main, .content', timeout=10000)
            except:
                pass  # Continue even if selector not found
            
            # Get the rendered HTML
            content_html = page.content()
            browser.close()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(content_html, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Extract content
            content = soup.find('article') or soup.find('main') or soup.find('body')
            
            if content:
                text = content.get_text(separator='\n', strip=True)
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                clean_text = '\n'.join(lines)
                
                return {
                    'url': url,
                    'title': soup.find('title').get_text(strip=True) if soup.find('title') else '',
                    'content': clean_text[:10000],
                    'length': len(clean_text),
                    'status': 'success'
                }
            else:
                return {'url': url, 'status': 'error', 'error': 'No content found'}
                
    except Exception as e:
        return {'url': url, 'status': 'error', 'error': f'Playwright error: {str(e)}'}

def scrape_url(url, timeout=10):
    """Fallback scraper for static sites"""
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check if it's a JavaScript-rendered site
        if '<div id="__next">' in response.text or '<div id="root">' in response.text:
            print(f"  ⚠ JavaScript-rendered site detected, using Playwright...")
            return scrape_url_with_playwright(url)
        
        # Continue with regular scraping...
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            element.decompose()
        
        content = soup.find('article') or soup.find('main')
        
        if not content:
            content = soup.find('div', class_=lambda x: x and any(
                term in x.lower() for term in ['content', 'article', 'post', 'entry', 'body']
            ))
        
        if not content:
            content = soup.find('body')
        
        if content:
            text = content.get_text(separator='\n', strip=True)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            clean_text = '\n'.join(lines)
            
            return {
                'url': url,
                'title': soup.find('title').get_text(strip=True) if soup.find('title') else '',
                'content': clean_text[:10000],
                'length': len(clean_text),
                'status': 'success'
            }
        else:
            return {'url': url, 'status': 'error', 'error': 'No content found'}
            
    except Exception as e:
        return {'url': url, 'status': 'error', 'error': str(e)}

def scrape_all_links(links, delay=1):
    """Scrape content from multiple URLs"""
    
    results = []
    
    for i, link in enumerate(links, 1):
        print(f"Scraping {i}/{len(links)}: {link}...")
        
        result = scrape_url(link)
        results.append(result)
        
        if result['status'] == 'success':
            print(f"  ✓ Success - {result['length']} characters")
        else:
            print(f"  ✗ Failed - {result.get('error', 'Unknown error')}")
        
        if i < len(links):
            time.sleep(delay)
    
    return results

def scrape_topic(topic, num_results=5):
    """Complete pipeline: Search + Scrape"""
    
    print(f"Searching for: {topic}\n")
    
    links = search_ddg(topic, num_results=num_results)
    
    if not links:
        print("No links found from search")
        return []
    
    print(f"Found {len(links)} links\n")
    
    scraped_data = scrape_all_links(links, delay=2)
    
    successful = [r for r in scraped_data if r['status'] == 'success']
    
    print(f"\n{'='*60}")
    print(f"Summary: {len(successful)}/{len(links)} successfully scraped")
    print(f"{'='*60}\n")
    
    return successful

if __name__ == "__main__":
    topic = "Uber App"
    
    results = scrape_topic(topic, num_results=5)
    
    # Save to JSON file
    output_file = f"scraped_{topic.replace(' ', '_').lower()}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Saved {len(results)} results to {output_file}\n")
    
    # Display results
    for i, result in enumerate(results, 1):
        print(f"\n{'='*60}")
        print(f"Result {i}: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Length: {result['length']} characters")
        print(f"{'='*60}")
        print(result['content'][:500])
        print("...\n")