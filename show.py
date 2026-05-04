# -*- coding:utf-8 -*-
from database import Database
if __name__ == '__main__':

    #                 'sid': '1',
    #                 'cid': to_cid(url),
    #                 'title': news['title'],
    #                 'link': news['docurl'],
    #                 'time': news['time'],
    #                 'source': news['source'],
    #                 'content': None,
    #                 'tienum': str(news['tienum']),
    #                 'imgurl': news['imgurl'],
    #                 'detail': None,
    #                 'keywords': ','.join(x['keyname'] for x in news['keywords'])

    db = Database()
    data = db.get_news_wy()
    import pandas as pd
    import matplotlib.pyplot as plt
    from datetime import datetime

    plt.rcParams['font.sans-serif'] = ['SimHei']

    # 数据预处理
    df = pd.DataFrame(data)
    df['time'] = pd.to_datetime(df['time'], format='%m/%d/%Y %H:%M:%S')
    df['tienum'] = pd.to_numeric(df['tienum'])

    plt.figure(figsize=(14, 10))

    # 子图1：新闻时效性分析（24小时分布）
    plt.subplot(2, 1, 1)
    hourly_dist = df['time'].dt.hour.value_counts().sort_index()
    bars = plt.bar(hourly_dist.index, hourly_dist.values, color='#4E79A7')
    plt.xticks(range(24))
    plt.title('24小时新闻发布分布', fontsize=14, pad=20)
    plt.xlabel('发布时间（小时）')
    plt.ylabel('新闻数量')

    # 添加数据标签
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2., height,
                 f'{int(height)}', ha='center', va='bottom')

    # 子图2：新闻传播热度分析
    plt.subplot(2, 2, 3)
    source_dist = df['source'].value_counts()[:5]
    explode = [0.1,0,0,0,0]
    plt.pie(source_dist, labels=source_dist.index, autopct='%1.1f%%',
            startangle=90, colors=plt.cm.Pastel1.colors, explode=explode)
    plt.title('TOP5新闻来源分布', fontsize=12)

    plt.subplot(2, 2, 4)
    top_news = df.nlargest(5, 'tienum')[['title', 'tienum']]
    top_news['short_title'] = top_news['title'].apply(lambda x: x[:15] + '...')
    plt.barh(top_news['short_title'], top_news['tienum'], color='#E15759')
    plt.title('热点新闻TOP5（评论数）', fontsize=12)
    plt.xlabel('评论量')
    plt.tight_layout()

    plt.savefig('news_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    print('done')


