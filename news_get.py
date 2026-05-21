

#这个文件是用来采集新闻的，后续会添加更多的功能，比如分析新闻内容，提取关键信息等。 后续更新更多信息源
#收集内容主要包括能够影响股市的新闻和明星政要以及科技大佬发言：:1，经济新闻；2，科技新闻；3， 战争 新闻；4，明星政要发言；5，科技大佬发言；6，其他可能影响股市的新闻。
# 目前先从 RSS 抓取新闻，后续会添加更多的来源，比如社交媒体、新闻网站等。
#采集层 → 让数据流入（先抓 RSS）

import feedparser
def fetch_news_from_rss(url):
    feed = feedparser.parse(url)
    news_items = []
    for entry in feed.entries:
        news_items.append({
            'title': entry.title,
            'link': entry.link,
            'published': entry.published
        })
    return news_items
# 示例 RSS URL，可以替换为其他新闻源
rss_url = "https://rss.cnn.com/rss/edition.rss"