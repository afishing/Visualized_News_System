# -*- coding:utf-8 -*-
# import enum
# import re
# import time
#
# from DrissionPage import ChromiumPage, SessionPage
# from DrissionPage._pages.session_page import SessionPage
#
#
# class NewsCategory(enum.Enum):
#     news = 'https://news.163.com/'
#     sports = 'https://sports.163.com/'
#     ent = 'https://ent.163.com/'
#     money = 'https://money.163.com/'
#     culture = 'https://culture.163.com/'
#     tech = 'https://tech.163.com/'
#
#
# # 获取新闻数据，并保存在字典中返回
# def get_news(category: NewsCategory, num=10):
#     global s1
#
#     def is_valid_sina_url(url):
#         if 'photoview' in url:
#             return False
#         return True
#
#     # 新闻 1 体育 2 娱乐 3 金融 4 文化 5 科技 6
#
#     if category == NewsCategory.news:
#         s1 = '1'
#     elif category == NewsCategory.sports:
#         s1 = '2'
#     elif category == NewsCategory.ent:
#         s1 = '3'
#     elif category == NewsCategory.money:
#         s1 = '4'
#     elif category == NewsCategory.culture:
#         s1 = '5'
#     elif category == NewsCategory.tech:
#         s1 = '6'
#
#     page = SessionPage()
#     page.get(category.value)
#     news = page.eles('.:data_row news_article clearfix')
#     news_list = []
#     for item in news:
#         title = item.ele('xpath://h3/a').text
#         link = item.ele('xpath://h3/a').link
#         if not is_valid_sina_url(link):
#             continue
#         # img_src = item.ele('xpath://a[@class="na_pic"]/img').link
#         print(title, link, '获取完毕')
#         if len(news_list) > num:
#             break
#         news_list.append({
#             'title': title,
#             'link': link,
#             # 'img': img_src,
#             'sid': '1',
#             'cid': s1,
#             'time': None,
#             'content': None
#         })
#     return news_list
#
#
# # 获取new_list中的link的详情页内容（时间，来源，地点，标题，内容）
# def get_new_detail(src_link: str):
#     new_detail = {}
#     page = ChromiumPage()
#     page.get(src_link)
#     news_contents = page.eles('xpath://div[@class="post_body"]/p')
#     new_content = ''
#     for ele in news_contents:
#         if ele.tag == 'p':  # 确保是 <p> 标签
#             new_content += ele.text + '\n'  # 拼接文本内容
#     new_detail['content'] = new_content
#     new_detail['time'] = re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', page.ele('.post_info').text).group()
#     print(new_detail['content'])
#     return new_detail
#
#
# if __name__ == '__main__':
#     news = get_news(NewsCategory.ent, 15)
#     for item in news[:]:
#         detail = get_new_detail(item['link'])
#         item['content'] = detail['content']
#         item['time'] = detail['time']
#     print(news)


import json
import re

import requests
from bs4 import BeautifulSoup

# 要爬取的新闻分类地址国内、国际、军事、航空、科技、体育、度假
url_list = \
    {'国内': 'https://temp.163.com/special/00804KVA/cm_guonei_0{}.js?callback=data_callback',
     '国际': 'https://temp.163.com/special/00804KVA/cm_guoji_0{}.js?callback=data_callback',
     '军事': 'https://temp.163.com/special/00804KVA/cm_war_0{}.js?callback=data_callback',
     '航空': 'https://temp.163.com/special/00804KVA/cm_hangkong_0{}.js?callback=data_callback',
     # '科技': 'https://tech.163.com/special/00097UHL/tech_datalist_0{}.js?callback=data_callback',
     '体育': 'https://temp.163.com/special/00804KVA/cm_sports_0{}.js?callback=data_callback',
     '度假': 'https://temp.163.com/special/00804KVA/cm_dujia_0{}.js?callback=data_callback',
     }


headers = {'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36 Edg/133.0.0.0'}

def to_cid(url):
    if 'guonei' in url:
        return '1'
    elif 'guoji' in url:
        return '2'
    elif 'war' in url:
        return '3'
    elif 'hangkong' in url:
        return '4'
    # elif 'tech' in url:
    #     return '5'
    elif 'sports' in url:
        return '6'
    elif 'dujia' in url:
        return '7'

def get_detail(url):
    # 获取 class为post_content的div标签html内容
    web_data = requests.get(url, headers=headers)
    web_data.encoding = 'utf-8'
    soup = BeautifulSoup(web_data.text, 'lxml')
    content = soup.select('.post_body')[0]
    # 转为str
    content = str(content)
    return content

def get_detail_content(s_html):
    soup = BeautifulSoup(s_html, 'lxml')
    # 获取所有包裹在p标签的新闻内容
    content = soup.select('p')
    # 将所有p标签的内容拼接成一条新闻内容
    content = '\n'.join([p.text.strip() for p in content])
    return content


def get_data(url,num):
    data = []
    for i in range(2,num+2):
        print(url.format(i))
        raw_data = requests.get(url.format(i),headers=headers).text
        # 假设原始数据字符串存储在raw_data变量中
        cleaned_data = raw_data.replace("data_callback(", "").replace("])", "]")  # 移除函数包裹
        news_list = json.loads(cleaned_data)  # 转换为Python列表
        for news in news_list:
            if 'article' not in news['docurl']:
                continue
            data.append({
                'sid': '1',
                'cid': to_cid(url),
                'title': news['title'],
                'link': news['docurl'],
                'time': news['time'],
                'source': news['source'],
                'content': None,
                'tienum': str(news['tienum']),
                'imgurl': news['imgurl'],
                'detail': None,
                'keywords': ','.join(x['keyname'] for x in news['keywords'])
            })
    for item in data:
        item['detail'] = get_detail(item['link'])
        # print(item['detail'])
        item['content'] = get_detail_content(item['detail'])
        # print(data)
    return data

if __name__ == '__main__':
    data = get_data(url_list['国际'], 1)
    print(data)


