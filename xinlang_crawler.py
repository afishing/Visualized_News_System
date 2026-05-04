# import enum
# from datetime import datetime
#
# from DrissionPage import ChromiumPage, SessionPage
#
#
# # 新浪获取的是top新闻
# class NewsCategory(enum.Enum):
#     news = 'https://news.sina.com.cn/'
#     sports = 'https://sports.sina.com.cn/'
#     ent = 'https://ent.sina.com.cn/'
#     money = 'https://finance.sina.com.cn/'
#     tech = 'https://tech.sina.com.cn/'
#     culture = 'https://cul.sina.com.cn/'
#
#
# # 获取新闻数据，并保存在字典中返回
# def get_news(category: NewsCategory, num=10):
#     # 新闻 1 体育 2 娱乐 3 金融 4 文化 5 科技 6
#
#     global s2
#
#     if category == NewsCategory.news:
#         s2 = '1'
#     elif category == NewsCategory.sports:
#         s2 = '2'
#     elif category == NewsCategory.ent:
#         s2 = '3'
#     elif category == NewsCategory.money:
#         s2 = '4'
#     elif category == NewsCategory.culture:
#         s2 = '5'
#     elif category == NewsCategory.tech:
#         s2 = '6'
#
#
#     import re
#
#     pattern = r'^https:\/\/(news|sports|ent|finance|tech)\.sina\.com\.cn\/\w+(?:\/\w+)*\/\d{4}-\d{2}-\d{2}\/doc-[a-z0-9]+\.shtml$'
#     url_regex = re.compile(pattern)
#
#     def is_valid_sina_url(url):
#         if 'bx' in link or 'video' in link or 'zt_d' in link or 'law' in link:
#             return False
#         return bool(url_regex.fullmatch(url))
#
#     page = ChromiumPage()
#
#     page.get(category.value)
#     # 下滑页面到底部
#     page.scroll.to_bottom()
#     # news = page.eles('xpath://div[@id="blk_yw_01"]//ul//li/a')
#     news = page.eles('xpath://div//ul//li/a')
#     news_list = []
#     for item in news[:]:
#         title = item.text
#         link = item.link
#         if not is_valid_sina_url(link):
#             continue
#         print(title, link, '获取完毕')
#         if len(news_list) > num:
#             break
#         news_list.append({
#             'sid': '2',
#             'cid': s2,
#             'title': title,
#             'link': link,
#             'content': None,
#             'time': None
#         })
#     return news_list
#
#
# # 获取new_list中的link的详情页内容（时间，来源，地点，标题，内容）
# def get_new_detail(src_link: str):
#     # src_link不包含video和zt_d
#     # if 'video' in src_link or 'zt_d' in src_link:
#     #     return {'content': '视频新闻', 'time': 'null'}
#     new_detail = {}
#     page = ChromiumPage()
#     page.get(src_link)
#     new_date = page.ele('xpath://span[@class="date"]').text
#     # 解析为 datetime 对象
#     datetime_obj = datetime.strptime(new_date, "%Y年%m月%d日 %H:%M")
#     # 格式化为目标字符串
#     new_date = datetime_obj.strftime("%Y-%m-%d %H:%M")
#     print(new_date)
#     new_content = ''
#     news_contents = page.eles('xpath://div[@class="article"]/p')
#     for ele in news_contents:
#         if ele.tag == 'p':  # 确保是 <p> 标签
#             new_content += ele.text + '\n'  # 拼接文本内容
#     new_detail['content'] = new_content
#     new_detail['time'] = new_date
#     return new_detail
#
#
# if __name__ == '__main__':
#     news = get_news(NewsCategory.money, num=5)
#     for item in news:
#         detail = get_new_detail(item['link'])
#         item['content'] = detail['content']
#         item['time'] = detail['time']
#     print(news)


import codecs  # 用来存储爬取到的信息
import time

from pybloom_live import ScalableBloomFilter  # 用于URL去重的
import requests  # 用于发起请求，获取网页信息
import json  # 处理json格式的数据
from bs4 import BeautifulSoup as bs  # 用于数据抽取
import re  # 正则语言类库
from database import Database

db = Database()


def getdetailpagebybs(url):
    detail = {}
    detail["link"] = url
    page = requests.get(url).content
    html = bs(page, "lxml")
    title = html.find(class_="main-title")
    print(title.text)
    detail["title"] = title.text
    artibody = html.find(class_="article")
    # print(artibody.text)
    detail["content"] = artibody.text
    detail["sid"] = '2'
    detail["cid"] = '1'
    detail["detail"] = artibody.text
    date_source = html.find(class_="date-source")  # 使用find方法，获取新闻网页中的date-source信息

    if date_source.a:
        print(date_source.span.text)
        detail["time"] = date_source.span.text
        print(date_source.a.text)
        detail["source"] = date_source.a.text
    else:
        print(date_source("span")[0].text)
        detail["time"] = date_source("span")[0].text
        print(date_source("span")[1].text)
        detail["source"] = date_source("span")[1].text
    return detail


def save_news(news_list):
    db.save_news_xl(news_list)


def xl_crawler():
    # 使用ScalableBloomFilter模块，对获取的URL进行去重处理
    urlbloomfilter = ScalableBloomFilter(initial_capacity=100, error_rate=0.001,
                                         mode=ScalableBloomFilter.LARGE_SET_GROWTH)
    page = 1  # 设置爬虫初始爬取的页码
    error_url = set()
    news_list = []  # 存放爬取到的新闻信息

    # 设置爬取页面的上限，
    while page <= 1:
        data = requests.get(
            "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2509&k=&num=50&page=" + str(
                page))
        if data.status_code == 200:

            data_json = json.loads(data.content)
            news = data_json.get("result").get("data")
            for new in news:
                # 查重，从new中提取URL，并利用ScalableBloomFilter查重
                if new["url"] not in urlbloomfilter:
                    urlbloomfilter.add(new["url"])  # 将爬取过的URL放入urlbloomfilter中
                    try:
                        # print(new)
                        detail = getdetailpagebybs(new["url"])
                        # print(detail)
                        news_list.append(detail)
                    except Exception as e:
                        # 出错的URL放入error_url中
                        error_url.add(new["url"])
                        print(e)
                        continue
            page += 1
    save_news(news_list)


if __name__ == '__main__':
    xl_crawler()
    print('新浪新闻数据已存入数据库！')



