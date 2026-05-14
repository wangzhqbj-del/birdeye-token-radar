"""
BIP Sprint 4 — AI-Powered Solana Token Radar
使用 Birdeye Data API 构建的智能代币发现与安全分析工具
"""
import requests
import json
import time
from datetime import datetime

API_BASE = "https://public-api.birdeye.so"

class TokenRadar:
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            "X-API-KEY": api_key,
            "accept": "application/json"
        }
    
    def _get(self, endpoint, params=None):
        url = f"{API_BASE}{endpoint}"
        r = requests.get(url, headers=self.headers, params=params, timeout=15)
        return r.json()
    
    def new_tokens(self, limit=20):
        """最新上线的代币"""
        return self._get("/defi/token_new_listing", {"limit": limit})
    
    def token_security(self, address):
        """代币安全审计"""
        return self._get("/defi/token_security", {"address": address})
    
    def trending_tokens(self, limit=10):
        """热门代币"""
        return self._get("/defi/token_trending", {"sort_by": "rank", "limit": limit})
    
    def token_price(self, address):
        """实时价格"""
        return self._get("/defi/price", {"address": address})
    
    def analyze_new_token(self, token_data):
        """对新代币做快速安全+热度评估"""
        address = token_data.get("address", "")
        if not address:
            return None
        
        security = self.token_security(address)
        price = self.token_price(address)
        
        score = 0
        risks = []
        
        sec_data = security.get("data", {})
        if sec_data.get("is_honeypot"):
            risks.append("🚨 蜜罐")
            score -= 30
        if not sec_data.get("is_mint_renounced"):
            risks.append("⚠️ Mint权限未放弃")
            score -= 10
        if not sec_data.get("is_lp_burned"):
            risks.append("⚠️ 流动性未锁定")
            score -= 10
        
        # 流动性评分
        liquidity = float(sec_data.get("liquidity", 0) or 0)
        if liquidity > 100000:
            score += 20
        elif liquidity > 10000:
            score += 10
        
        return {
            "address": address,
            "name": token_data.get("name", "?"),
            "symbol": token_data.get("symbol", "?"),
            "price": price.get("data", {}).get("value", 0),
            "liquidity": liquidity,
            "safety_score": max(0, score + 50),
            "risks": risks,
            "timestamp": datetime.now().isoformat()
        }
    
    def top_picks(self):
        """综合扫描：新代币 → 安全过滤 → 排序推荐"""
        new = self.new_tokens(20)
        tokens = new.get("data", {}).get("tokens", [])
        
        results = []
        for t in tokens[:10]:
            analysis = self.analyze_new_token(t)
            if analysis:
                results.append(analysis)
            time.sleep(0.5)  # 限速
        
        # 按安全分排序
        results.sort(key=lambda x: x["safety_score"], reverse=True)
        return results
    
    def report(self):
        """生成报告"""
        picks = self.top_picks()
        
        report = f"# 🤖 TokenRadar 每日扫描\n"
        report += f"扫描时间: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC+8\n"
        report += f"新代币扫描: {len(picks)} 个\n\n"
        report += "## 🔥 TOP 安全代币\n\n"
        
        for i, t in enumerate(picks[:5]):
            report += f"### {i+1}. {t['name']} (${t['symbol']})\n"
            report += f"- 地址: `{t['address'][:8]}...`\n"
            report += f"- 价格: ${t['price']}\n"
            report += f"- 流动性: ${t['liquidity']:,.0f}\n"
            report += f"- 安全分: {t['safety_score']}/100\n"
            if t['risks']:
                report += f"- 风险: {' '.join(t['risks'])}\n"
            report += "\n"
        
        report += "\n> Powered by Birdeye Data API + AI Agent Hermes\n"
        report += "> #BirdeyeAPI @birdeye_data\n"
        
        return report

if __name__ == "__main__":
    import os
    api_key = os.environ.get("BIRDEYE_API_KEY")
    if not api_key:
        print("请设置 BIRDEYE_API_KEY")
    else:
        radar = TokenRadar(api_key)
        print(radar.report())
