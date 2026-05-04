
import codecs  # 用来存储爬取到的信息
import os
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
    print(news_list)


if __name__ == '__main__':
    # 执行Main.py
    os.system('python Main.py')


