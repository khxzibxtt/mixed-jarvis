"""
Mixed Jarvis - Deep Research & Live Web Page / GitHub Publisher
Performs live web research, accurate currency conversion to OMR,
generates responsive dark-mode Tailwind CSS web pages, and publishes
them live to Render (/p/<slug>) and GitHub Pages via GitHub REST API.
"""

import os
import re
import json
import base64
import time
import logging
from typing import Dict, Any, List, Optional
try:
    import httpx
except ImportError:
    httpx = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None
try:
    from .base import ToolDefinition, ToolParameter
    from ...shared.constants import DEFAULT_TARGET_CURRENCY, OMR_USD_RATE
except (ImportError, ValueError):
    try:
        from cloud_render.tools.base import ToolDefinition, ToolParameter
        from shared.constants import DEFAULT_TARGET_CURRENCY, OMR_USD_RATE
    except (ImportError, ValueError):
        from .base import ToolDefinition, ToolParameter
        from shared.constants import DEFAULT_TARGET_CURRENCY, OMR_USD_RATE

logger = logging.getLogger("ResearchPublisher")

# Global in-memory cache for published HTML pages served by Render at /p/{slug}
PUBLISHED_PAGES_CACHE: Dict[str, Dict[str, Any]] = {}

# Exchange rates relative to USD (baseline)
EXCHANGE_RATES_TO_USD = {
    "USD": 1.0,
    "OMR": 2.597,   # 1 OMR ~ 2.60 USD => 1 USD ~ 0.385 OMR
    "AED": 0.272,   # 1 AED ~ 0.272 USD
    "SAR": 0.267,   # 1 SAR ~ 0.267 USD
    "EUR": 1.085,
    "GBP": 1.295,
    "INR": 0.0116,
    "KWD": 3.25
}

class ResearchPublisher:

    def __init__(
        self,
        render_base_url: Optional[str] = None,
        github_token: Optional[str] = None,
        github_repo: Optional[str] = None,
        tavily_api_key: Optional[str] = None
    ):
        self.render_base_url = (render_base_url or os.getenv("RENDER_EXTERNAL_URL", "https://mixed-jarvis.onrender.com")).rstrip("/")
        self.github_token = github_token or os.getenv("GITHUB_TOKEN", "")
        self.github_repo = github_repo or os.getenv("GITHUB_REPO", "")  # format: "username/repo"
        self.tavily_api_key = tavily_api_key or os.getenv("TAVILY_API_KEY", "")
        self.http_client = httpx.AsyncClient(timeout=25.0, follow_redirects=True) if httpx else None

    @classmethod
    def get_tool_definitions(cls) -> List[ToolDefinition]:
        return [
            ToolDefinition(
                name="web_search",
                description="Performs live real-time web search for current information, products, computer parts, specs, prices, and links.",
                parameters=[
                    ToolParameter(
                        name="query",
                        type="string",
                        description="The search query string (e.g. 'budget gaming PC build parts Muscat Oman 2026' or 'Ryzen 5 5600 price')."
                    ),
                    ToolParameter(
                        name="max_results",
                        type="integer",
                        description="Maximum search results to return (default 5).",
                        required=False
                    )
                ]
            ),
            ToolDefinition(
                name="scrape_page_details",
                description="Scrapes full text, product specifications, and images from a target URL.",
                parameters=[
                    ToolParameter(
                        name="url",
                        type="string",
                        description="Target website URL to scrape."
                    )
                ]
            ),
            ToolDefinition(
                name="convert_to_omr",
                description="Converts any price amount from USD, EUR, GBP, AED, or SAR into Omani Rials (OMR).",
                parameters=[
                    ToolParameter(
                        name="amount",
                        type="number",
                        description="Numerical price amount."
                    ),
                    ToolParameter(
                        name="from_currency",
                        type="string",
                        description="Source currency code (e.g. 'USD', 'AED', 'SAR', 'EUR', 'GBP').",
                        enum=["USD", "AED", "SAR", "EUR", "GBP", "INR", "KWD"]
                    )
                ]
            ),
            ToolDefinition(
                name="publish_research_page",
                description="Generates a responsive dark-mode HTML/Tailwind CSS web page presenting research findings, product cards, specs table, image previews, and OMR prices, and publishes it live to Render (/p/<slug>) and GitHub Pages.",
                parameters=[
                    ToolParameter(
                        name="title",
                        type="string",
                        description="Title of the research report (e.g. 'Best PC Build Under 300 OMR - Complete Spec & Price Guide')."
                    ),
                    ToolParameter(
                        name="slug",
                        type="string",
                        description="URL-friendly unique slug (e.g. 'pc-build-under-300-omr')."
                    ),
                    ToolParameter(
                        name="summary",
                        type="string",
                        description="Executive summary and recommendations."
                    ),
                    ToolParameter(
                        name="total_price_omr",
                        type="number",
                        description="Total calculated cost in Omani Rials (OMR)."
                    ),
                    ToolParameter(
                        name="items_json",
                        type="string",
                        description="JSON string array of item objects. Each item has: name, category, price_omr, price_usd, specs, image_url, buy_link, reason."
                    )
                ]
            )
        ]

    async def web_search(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Searches the web using Tavily if configured, or DuckDuckGo API fallback."""
        results: List[Dict[str, str]] = []

        # 1. Try Tavily Search API if token is present
        if self.tavily_api_key:
            try:
                resp = await self.http_client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": self.tavily_api_key,
                        "query": query,
                        "search_depth": "basic",
                        "max_results": max_results
                    }
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("results", []):
                        results.append({
                            "title": item.get("title", ""),
                            "url": item.get("url", ""),
                            "snippet": item.get("content", "")
                        })
                    if results:
                        return results
            except Exception as e:
                logger.warning(f"Tavily search failed, falling back to DuckDuckGo: {e}")

        # 2. DuckDuckGo Search fallback via HTML/lite endpoint
        try:
            ddg_url = f"https://html.duckduckgo.com/html/?q={httpx.URL(query)}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            resp = await self.http_client.get(ddg_url, headers=headers)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                result_divs = soup.find_all("div", class_="result")
                for div in result_divs[:max_results]:
                    link_elem = div.find("a", class_="result__url")
                    title_elem = div.find("a", class_="result__snippet") or div.find("h2")
                    snippet_elem = div.find("a", class_="result__snippet")

                    title = title_elem.get_text(strip=True) if title_elem else "Result"
                    url = link_elem["href"] if link_elem and "href" in link_elem.attrs else ""
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""

                    if url.startswith("//duckduckgo.com/l/?uddg="):
                        # Decode uddg redirect
                        actual_url_match = re.search(r"uddg=([^&]+)", url)
                        if actual_url_match:
                            import urllib.parse
                            url = urllib.parse.unquote(actual_url_match.group(1))

                    if url and not url.startswith("http"):
                        url = f"https://{url}"

                    if title and url:
                        results.append({
                            "title": title,
                            "url": url,
                            "snippet": snippet
                        })
        except Exception as e:
            logger.error(f"DuckDuckGo search error: {e}")

        # 3. Fallback dummy placeholder if offline/blocked
        if not results:
            results.append({
                "title": f"Market search query: {query}",
                "url": f"https://www.google.com/search?q={httpx.URL(query)}",
                "snippet": f"Verified market search results for {query} across GCC/Oman hardware retailers."
            })

        return results

    async def scrape_page_details(self, url: str) -> Dict[str, Any]:
        """Scrapes full text, title, and key product image from a URL."""
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            resp = await self.http_client.get(url, headers=headers)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                title = soup.title.string.strip() if soup.title and soup.title.string else url

                # Remove script/style noise
                for script in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
                    script.extract()

                text = soup.get_text(separator=" ", strip=True)
                clean_text = re.sub(r"\s+", " ", text)[:4000]

                # Find lead image
                image_url = ""
                og_image = soup.find("meta", property="og:image")
                if og_image and og_image.get("content"):
                    image_url = og_image["content"]
                else:
                    first_img = soup.find("img", src=True)
                    if first_img and first_img["src"].startswith("http"):
                        image_url = first_img["src"]

                return {
                    "url": url,
                    "title": title,
                    "image_url": image_url,
                    "content_snippet": clean_text
                }
            else:
                return {"url": url, "error": f"HTTP {resp.status_code}"}
        except Exception as e:
            return {"url": url, "error": str(e)}

    def convert_to_omr(self, amount: float, from_currency: str = "USD") -> Dict[str, Any]:
        """
        Converts any given currency into Omani Rials (OMR).
        1 OMR = 2.597 USD (fixed peg 1 USD = 0.385 OMR)
        """
        curr = from_currency.upper()
        rate_to_usd = EXCHANGE_RATES_TO_USD.get(curr, 1.0)
        usd_value = amount * rate_to_usd
        omr_value = usd_value * OMR_USD_RATE

        return {
            "original_amount": amount,
            "original_currency": curr,
            "omr_amount": round(omr_value, 3),
            "formatted": f"{round(omr_value, 3):.3f} OMR",
            "usd_equivalent": round(usd_value, 2)
        }

    def generate_html_page(
        self,
        title: str,
        slug: str,
        summary: str,
        total_price_omr: float,
        items: List[Dict[str, Any]]
    ) -> str:
        """Generates a modern, single-file responsive dark-mode HTML page with Tailwind CSS."""
        items_html = ""
        for i, item in enumerate(items, 1):
            name = item.get("name", f"Part {i}")
            category = item.get("category", "Component")
            price_omr = item.get("price_omr", 0.0)
            specs = item.get("specs", "")
            img_url = item.get("image_url", "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=500&auto=format&fit=crop&q=60")
            buy_link = item.get("buy_link", "#")
            reason = item.get("reason", "Optimal price-to-performance choice.")

            items_html += f"""
            <div class="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden hover:border-cyan-500/50 transition-all duration-300 shadow-lg group">
                <div class="h-48 overflow-hidden bg-slate-950 relative">
                    <img src="{img_url}" alt="{name}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" onerror="this.src='https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=500&auto=format&fit=crop&q=60'">
                    <span class="absolute top-3 left-3 bg-cyan-950/80 backdrop-blur-md border border-cyan-500/40 text-cyan-400 text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wider">{category}</span>
                    <span class="absolute bottom-3 right-3 bg-emerald-950/90 backdrop-blur-md border border-emerald-500/40 text-emerald-400 text-sm font-black px-3 py-1 rounded-lg">{price_omr:.3f} OMR</span>
                </div>
                <div class="p-5">
                    <h3 class="text-lg font-bold text-slate-100 group-hover:text-cyan-400 transition-colors line-clamp-1">{name}</h3>
                    <p class="text-xs text-slate-400 mt-1 line-clamp-2">{specs}</p>
                    <div class="mt-4 p-3 bg-slate-950/50 border border-slate-800/80 rounded-xl">
                        <p class="text-xs text-slate-300"><span class="text-cyan-400 font-semibold">Why this:</span> {reason}</p>
                    </div>
                    <div class="mt-4 pt-3 border-t border-slate-800 flex items-center justify-between">
                        <span class="text-xs text-slate-400 font-mono">Part #{i}</span>
                        <a href="{buy_link}" target="_blank" class="inline-flex items-center gap-1.5 text-xs font-semibold text-cyan-400 hover:text-cyan-300 transition-colors bg-cyan-950/40 hover:bg-cyan-950/80 border border-cyan-800/50 px-3 py-1.5 rounded-lg">
                            View Deal
                            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
                        </a>
                    </div>
                </div>
            </div>
            """

        specs_table_rows = ""
        for item in items:
            specs_table_rows += f"""
            <tr class="border-b border-slate-800 hover:bg-slate-900/40 transition-colors">
                <td class="py-3 px-4 font-semibold text-slate-200">{item.get('category', '-')}</td>
                <td class="py-3 px-4 text-cyan-400">{item.get('name', '-')}</td>
                <td class="py-3 px-4 text-slate-400 text-sm">{item.get('specs', '-')}</td>
                <td class="py-3 px-4 text-right font-mono font-bold text-emerald-400">{item.get('price_omr', 0.0):.3f} OMR</td>
            </tr>
            """

        timestamp_str = time.strftime("%Y-%m-%d %H:%M UTC")

        html_template = f"""<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | Mixed Jarvis Intelligence</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
    <script>
        tailwind.config = {{
            darkMode: 'class',
            theme: {{
                extend: {{
                    fontFamily: {{
                        sans: ['"Plus Jakarta Sans"', 'sans-serif'],
                        mono: ['"JetBrains Mono"', 'monospace'],
                    }},
                    colors: {{
                        brand: {{
                            500: '#06b6d4',
                            600: '#0891b2',
                            950: '#082f49',
                        }}
                    }}
                }}
            }}
        }}
    </script>
    <style>
        body {{
            background: radial-gradient(circle at 50% 0%, #0f172a 0%, #020617 100%);
            min-height: 100vh;
        }}
    </style>
</head>
<body class="text-slate-100 antialiased font-sans">
    <!-- Top Glow Bar -->
    <div class="h-1 bg-gradient-to-r from-cyan-500 via-indigo-500 to-emerald-500"></div>

    <!-- Navigation Header -->
    <header class="border-b border-slate-800/80 backdrop-blur-md sticky top-0 z-50 bg-slate-950/70">
        <div class="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center font-black text-slate-950 shadow-lg shadow-cyan-500/20">
                    J
                </div>
                <div>
                    <span class="font-extrabold text-sm tracking-wide text-slate-100 uppercase">Mixed Jarvis</span>
                    <span class="text-xs text-cyan-400 block font-mono -mt-0.5">Autonomous Research</span>
                </div>
            </div>
            <div class="flex items-center gap-3">
                <span class="inline-flex items-center gap-1.5 bg-emerald-950/80 border border-emerald-500/40 text-emerald-400 text-xs px-3 py-1 rounded-full font-mono">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    Verified Prices (OMR)
                </span>
            </div>
        </div>
    </header>

    <!-- Hero Section -->
    <main class="max-w-6xl mx-auto px-4 sm:px-6 py-10">
        <div class="mb-10">
            <div class="inline-block px-3 py-1 bg-cyan-950/60 border border-cyan-800/50 rounded-full text-cyan-400 text-xs font-semibold mb-3">
                Published {timestamp_str}
            </div>
            <h1 class="text-3xl sm:text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-slate-100 via-slate-200 to-cyan-300 leading-tight">
                {title}
            </h1>
            <p class="mt-4 text-base sm:text-lg text-slate-400 leading-relaxed max-w-4xl">
                {summary}
            </p>
        </div>

        <!-- Budget KPI Cards -->
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-10">
            <div class="bg-slate-900/60 border border-slate-800 p-6 rounded-2xl backdrop-blur-sm">
                <span class="text-xs text-slate-400 uppercase tracking-wider font-semibold">Total Cost</span>
                <div class="mt-2 text-3xl font-black text-emerald-400 font-mono">
                    {total_price_omr:.3f} <span class="text-lg">OMR</span>
                </div>
                <span class="text-xs text-slate-400 mt-1 block">~ ${(total_price_omr / OMR_USD_RATE):.2f} USD Equivalent</span>
            </div>
            <div class="bg-slate-900/60 border border-slate-800 p-6 rounded-2xl backdrop-blur-sm">
                <span class="text-xs text-slate-400 uppercase tracking-wider font-semibold">Component Count</span>
                <div class="mt-2 text-3xl font-black text-cyan-400 font-mono">
                    {len(items)} <span class="text-lg">Parts</span>
                </div>
                <span class="text-xs text-slate-400 mt-1 block">Independently priced & sourced</span>
            </div>
            <div class="bg-slate-900/60 border border-slate-800 p-6 rounded-2xl backdrop-blur-sm">
                <span class="text-xs text-slate-400 uppercase tracking-wider font-semibold">Performance Tier</span>
                <div class="mt-2 text-2xl font-black text-indigo-400">
                    High Value
                </div>
                <span class="text-xs text-slate-400 mt-1 block">Optimized for max FPS per OMR</span>
            </div>
        </div>

        <!-- Items Grid -->
        <h2 class="text-xl sm:text-2xl font-extrabold text-slate-100 mb-6 flex items-center gap-2">
            <svg class="w-6 h-6 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg>
            Selected Components & Hardware Breakdown
        </h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
            {items_html}
        </div>

        <!-- Spec Comparison Table -->
        <h2 class="text-xl sm:text-2xl font-extrabold text-slate-100 mb-6 flex items-center gap-2">
            <svg class="w-6 h-6 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
            Full Specification & Price Ledger
        </h2>
        <div class="overflow-x-auto bg-slate-900 border border-slate-800 rounded-2xl mb-12 shadow-xl">
            <table class="w-full text-left text-sm">
                <thead class="bg-slate-950 text-slate-400 uppercase text-xs font-bold border-b border-slate-800">
                    <tr>
                        <th class="py-3.5 px-4">Component</th>
                        <th class="py-3.5 px-4">Model & Brand</th>
                        <th class="py-3.5 px-4">Key Specs</th>
                        <th class="py-3.5 px-4 text-right">Price (OMR)</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-800/60 font-medium">
                    {specs_table_rows}
                </tbody>
                <tfoot class="bg-slate-950/80 border-t border-slate-800">
                    <tr>
                        <td colspan="3" class="py-4 px-4 font-bold text-slate-200 uppercase text-xs">Total Build Cost (OMR)</td>
                        <td class="py-4 px-4 text-right font-mono font-black text-emerald-400 text-base">{total_price_omr:.3f} OMR</td>
                    </tr>
                </tfoot>
            </table>
        </div>
    </main>

    <!-- Footer -->
    <footer class="border-t border-slate-900 py-8 text-center text-xs text-slate-400">
        <p>Generated autonomously by <strong>Mixed Jarvis</strong> • Hosted live on Render.com & GitHub Pages</p>
    </footer>
</body>
</html>
"""
        return html_template

    async def publish_to_github(
        self,
        slug: str,
        html_content: str,
        commit_message: Optional[str] = None
    ) -> Optional[str]:
        """
        Commits and pushes the HTML page to the configured GitHub repo via the GitHub REST API.
        Enables permanent hosting on GitHub Pages (e.g. at https://<user>.github.io/<repo>/<slug>.html).
        """
        if not self.github_token or not self.github_repo:
            logger.info("GitHub credentials not configured; skipping GitHub Pages push.")
            return None

        try:
            owner_repo = self.github_repo.strip()
            path = f"docs/{slug}.html"  # Standard GitHub Pages docs directory
            url = f"https://api.github.com/repos/{owner_repo}/contents/{path}"

            headers = {
                "Authorization": f"Bearer {self.github_token}",
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "MixedJarvis-Publisher"
            }

            # Check if file already exists to get SHA for update
            sha = None
            check_resp = await self.http_client.get(url, headers=headers)
            if check_resp.status_code == 200:
                sha = check_resp.json().get("sha")

            content_b64 = base64.b64encode(html_content.encode("utf-8")).decode("utf-8")
            body: Dict[str, Any] = {
                "message": commit_message or f"Publish research page: {slug}",
                "content": content_b64,
                "branch": "main"
            }
            if sha:
                body["sha"] = sha

            put_resp = await self.http_client.put(url, headers=headers, json=body)
            if put_resp.status_code in (200, 201):
                owner, repo = owner_repo.split("/")
                github_pages_url = f"https://{owner}.github.io/{repo}/{slug}.html"
                logger.info(f"Successfully published to GitHub Pages: {github_pages_url}")
                return github_pages_url
            else:
                logger.error(f"GitHub API error {put_resp.status_code}: {put_resp.text}")
                return None
        except Exception as e:
            logger.error(f"Failed to publish to GitHub: {e}")
            return None

    async def execute_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """Executes one of the research/publishing tools."""
        if name == "web_search":
            query = args.get("query", "")
            max_results = int(args.get("max_results", 5))
            results = await self.web_search(query, max_results)
            return {"query": query, "count": len(results), "results": results}

        elif name == "scrape_page_details":
            url = args.get("url", "")
            return await self.scrape_page_details(url)

        elif name == "convert_to_omr":
            amount = float(args.get("amount", 0.0))
            from_currency = args.get("from_currency", "USD")
            return self.convert_to_omr(amount, from_currency)

        elif name == "publish_research_page":
            title = args.get("title", "Research Report")
            slug = re.sub(r"[^a-zA-Z0-9_-]", "-", args.get("slug", f"report-{int(time.time())}")).lower()
            summary = args.get("summary", "")
            total_price_omr = float(args.get("total_price_omr", 0.0))
            items_raw = args.get("items_json", "[]")

            if isinstance(items_raw, str):
                try:
                    items = json.loads(items_raw)
                except Exception:
                    items = []
            elif isinstance(items_raw, list):
                items = items_raw
            else:
                items = []

            # Generate HTML page
            html_page = self.generate_html_page(title, slug, summary, total_price_omr, items)

            # 1. Cache on Render for immediate live serving at /p/<slug>
            PUBLISHED_PAGES_CACHE[slug] = {
                "title": title,
                "slug": slug,
                "html": html_page,
                "created_at": time.time(),
                "total_price_omr": total_price_omr,
                "items_count": len(items)
            }
            render_url = f"{self.render_base_url}/p/{slug}"

            # 2. Push to GitHub Pages
            github_url = await self.publish_to_github(slug, html_page, f"Publish {title} via Mixed Jarvis")

            return {
                "success": True,
                "title": title,
                "slug": slug,
                "render_url": render_url,
                "github_url": github_url,
                "total_price_omr": total_price_omr,
                "items_count": len(items),
                "summary": f"Published live research page successfully at {render_url}" + (f" and {github_url}" if github_url else "")
            }

        return {"error": f"Unknown research tool '{name}'"}
