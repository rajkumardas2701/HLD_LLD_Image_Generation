# webScrapper.py - Updated with PARALLEL scraping
import requests
from bs4 import BeautifulSoup
from duckduckSearch import search_ddg
import time
import json
from playwright.sync_api import sync_playwright
from concurrent.futures import ThreadPoolExecutor, as_completed

def scrape_url_with_playwright(url, timeout=30000):
    """Scrape JavaScript-rendered content using Playwright"""
    
    try:
        with sync_playwright() as p:
            # Launch browser with more realistic settings
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-setuid-sandbox'
                ]
            )
            
            # Create context with realistic viewport and user agent
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            page = context.new_page()
            
            # Set extra headers to bypass Medium detection
            page.set_extra_http_headers({
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            })
            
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
    
    # Enhanced headers to bypass Medium and other sites
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Cache-Control": "max-age=0",
    }
    
    try:
        # Add a session to maintain cookies
        session = requests.Session()
        session.headers.update(headers)
        
        response = session.get(url, timeout=timeout, allow_redirects=True)
        
        # Check if we got blocked (403, 429, etc.)
        if response.status_code == 403:
            print(f"  [!] Got 403 Forbidden, trying Playwright for: {url}")
            return scrape_url_with_playwright(url)
        
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check if it's a JavaScript-rendered site
        if '<div id="__next">' in response.text or '<div id="root">' in response.text:
            print(f"  [!] JavaScript-rendered site detected, using Playwright...")
            return scrape_url_with_playwright(url)
        
        # Medium-specific: Check for paywall or login wall
        if 'medium.com' in url.lower():
            # Medium often requires Playwright for full content
            print(f"  [!] Medium.com detected, using Playwright for better results...")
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


def scrape_single_url_wrapper(args):
    """Wrapper function for parallel execution"""
    index, link, total = args
    print(f"[Thread {index}/{total}] Scraping: {link}...")
    
    result = scrape_url(link)
    
    if result['status'] == 'success':
        print(f"[Thread {index}/{total}] SUCCESS - {result['length']} characters")
    else:
        print(f"[Thread {index}/{total}] FAILED - {result.get('error', 'Unknown error')}")
    
    return result


def scrape_all_links(links, max_workers=5):
    """
    Scrape content from multiple URLs IN PARALLEL
    
    Args:
        links: List of URLs to scrape
        max_workers: Number of parallel threads (default: 5)
    
    Returns:
        List of scrape results
    """
    
    print(f"\n[+] Starting PARALLEL scraping with {max_workers} workers...\n")
    
    results = []
    total = len(links)
    
    # Prepare arguments for each worker
    tasks = [(i + 1, link, total) for i, link in enumerate(links)]
    
    # Use ThreadPoolExecutor for parallel scraping
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = {executor.submit(scrape_single_url_wrapper, task): task for task in tasks}
        
        # Collect results as they complete
        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                task = futures[future]
                print(f"[Thread {task[0]}/{total}] EXCEPTION: {str(e)}")
                results.append({
                    'url': task[1],
                    'status': 'error',
                    'error': f'Thread exception: {str(e)}'
                })
    
    return results


def scrape_topic(topic, num_results=5, max_workers=5):
    """Complete pipeline: Search + Scrape (PARALLEL)"""
    
    print(f"Searching for: {topic}\n")
    
    links = search_ddg(topic, num_results=num_results)
    
    if not links:
        print("No links found from search")
        return []
    
    print(f"Found {len(links)} links\n")
    
    # Parallel scraping
    scraped_data = scrape_all_links(links, max_workers=max_workers)
    
    successful = [r for r in scraped_data if r['status'] == 'success']
    
    print(f"\n{'='*60}")
    print(f"Summary: {len(successful)}/{len(links)} successfully scraped")
    print(f"{'='*60}\n")
    
    return scraped_data


if __name__ == "__main__":
    topic = "Domain Naming System"
    
    # Scrape with 5 parallel workers
    results = scrape_topic(topic, num_results=5, max_workers=5)
    
    # Save to JSON file
    output_file = f"scraped_{topic.replace(' ', '_').lower()}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    successful = [r for r in results if r['status'] == 'success']
    print(f"\n[+] Saved {len(results)} results ({len(successful)} successful) to {output_file}\n")
    
    # Display results
    for i, result in enumerate(successful, 1):
        print(f"\n{'='*60}")
        print(f"Result {i}: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Length: {result['length']} characters")
        print(f"{'='*60}")
        print(result['content'][:500])
        print("...\n")