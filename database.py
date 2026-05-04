import pymysql
# from wangyi_crawler import NewsCategory as NewsCategory_wy
# from wangyi_crawler import get_news as get_news_wy
# from wangyi_crawler import get_new_detail as get_new_detail_wy
class Database:
    def __init__(self):
        self.conn = pymysql.connect(
            host='localhost',
            user='root',
            password='wsp0222.',
            database='news_db',
            charset='utf8mb4'
        )
        self.cursor = self.conn.cursor()



    #################################
    # 插入的操作
    def insert_single_news(self, news):
        """将新闻数据存入数据库"""
        self.cursor.execute(
            "INSERT INTO news (sid,cid,title,time,content,link,detail,source,imgurl,tienum,keywords) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (
                '3',
                '8',
                # 判空
                news['title'] if news['title'] else '',
                news['time'] if news['time'] else '',
                news['content'] if news['content'] else '',
                '',
                '',
                news['source'] if news['source'] else '',
                '',
                '',
                ''
            )
        )
        self.conn.commit()

    def save_news(self, news_data):
        """将新闻数据存入数据库"""
        for news in news_data:
            print(type(news['sid']))
            self.cursor.execute(
                "INSERT INTO news (sid,cid,title,time,content,link,detail,source,imgurl,tienum,keywords) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (
                    news['sid'],
                    news['cid'],
                    news['title'],
                    news['time'],
                    news['content'],
                    news['link'],
                    news['detail'],
                    news['source'],
                    news['imgurl'],
                    news['tienum'],
                    news['keywords']
                )
            )
        self.conn.commit()

    def save_news_wy(self, news_data):
        """将新闻数据存入数据库"""
        for news in news_data:
            self.cursor.execute(
                "INSERT INTO news (sid,cid,title,time,content,link) "
                "VALUES (%s,%s,%s,%s,%s,%s)", (
                    news['sid'],
                    news['cid'],
                    news['title'],
                    news['time'],
                    news['content'],
                    news['link'],
                )
            )
        self.conn.commit()

    def save_news_xl(self, news_data):
        """将新闻数据存入数据库"""
        for news in news_data:
            # 去除title中的引号
            news['title'] = news['title'].replace("'", "")
            news['title'] = news['title'].replace('"', '')
            self.cursor.execute(
                "INSERT INTO news (sid,cid,title,time,content,link,detail) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s)", (
                    news['sid'],
                    news['cid'],
                    news['title'],
                    news['time'],
                    news['content'],
                    news['link'],
                    news['detail'],
                )
            )
        self.conn.commit()

    def close(self):
        """关闭数据库连接"""
        self.cursor.close()
        self.conn.close()


    #################################
    # 查询的操作

    def get_news(self):
        """获取新闻数据"""
        self.cursor.execute("SELECT * FROM news")
        # 返回数组，元素是每个新闻的列表
        arr = self.cursor.fetchall()
        data = []
        for item in arr:
            data.append({
                'nid': item[0],
                'sid': item[1],
                'cid': item[2],
                'title': item[3],
                'time': item[4],
                'content': item[5],
                'link': item[6],
                'detail': item[7],
                'source': item[8],
                'imgurl': item[9],
                'tienum': item[10],
                'keywords': item[11]
            })
        return data

    def get_news_wy(self):
        """获取网易新闻数据"""
        # 返回数组
        self.cursor.execute("SELECT * FROM news where sid=1")
        return self.cursor.fetchall()

    def get_news_xl(self):
        """获取新浪新闻数据"""
        self.cursor.execute("SELECT * FROM news where sid=2")
        return self.cursor.fetchall()

    def get_news_by_title(self,title):
        """获取新闻数据"""
        self.cursor.execute("SELECT * FROM news WHERE title = %s",title)
        return self.cursor.fetchall()

    def get_news_by_time(self,time):
        """获取新闻数据"""
        self.cursor.execute("SELECT * FROM news WHERE time = %s",time)
        return self.cursor.fetchall()



    #################################
    # 删除的操作

    def delete_news(self,nid):
        """删除新闻数据"""
        self.cursor.execute("DELETE FROM news WHERE nid = %s",nid)
        self.conn.commit()

    def delete_news_by_title(self,title):
        """删除新闻数据"""
        self.cursor.execute("DELETE FROM news WHERE title = %s",title)
        self.conn.commit()

    def delete_news_by_time(self,time):
        """删除新闻数据"""
        self.cursor.execute("DELETE FROM news WHERE time = %s",time)
        self.conn.commit()

    def delete_news_by_source(self,source):
        """删除新闻数据"""
        self.cursor.execute("DELETE FROM news WHERE source = %s",source)
        self.conn.commit()


    #################################
    # 更新的操作

    def update_news(self, data_n):
        """执行SQL更新语句示例"""
        # 穿进来的是一个字典
        data_n['title'] = data_n['title'].replace("'", "")
        data_n['title'] = data_n['title'].replace('"', '')
        # title两边加引号

        sql = "UPDATE news SET title = '%s' WHERE nid = %s" % (data_n['title'], data_n['nid'])
        print(sql)
        self.cursor.execute(sql)
        self.conn.commit()

    def update_news_source(self, data_n):
        """执行SQL更新语句示例"""
        # 穿进来的是一个字典
        data_n['source'] = data_n['source'].replace("'", "")
        data_n['source'] = data_n['source'].replace('"', '')
        # title两边加引号

        sql = "UPDATE news SET source = '%s' WHERE nid = %s" % (data_n['source'], data_n['nid'])
        print(sql)
        self.cursor.execute(sql)
        self.conn.commit()

    def update_news_content(self, data_n):
        """执行SQL更新语句示例"""
        # 穿进来的是一个字典
        data_n['content'] = data_n['content'].replace("'", "")
        data_n['content'] = data_n['content'].replace('"', '')
        # title两边加引号

        sql = "UPDATE news SET content = '%s' WHERE nid = %s" % (data_n['content'], data_n['nid'])
        print(sql)
        self.cursor.execute(sql)
        self.conn.commit()


    def update_news_link(self, data_n):
        """执行SQL更新语句示例"""
        # 穿进来的是一个字典
        data_n['link'] = data_n['link'].replace("'", "")
        data_n['link'] = data_n['link'].replace('"', '')
        # title两边加引号

        sql = "UPDATE news SET link = '%s' WHERE nid = %s" % (data_n['link'], data_n['nid'])
        print(sql)
        self.cursor.execute(sql)
        self.conn.commit()



    #################################
    # 其他功能

    def find_new(self,nid):
        """查找新闻数据"""
        self.cursor.execute("SELECT * FROM news WHERE nid = %s",nid)
        return self.cursor.fetchall()[0]



    def find_like_title_news(self,like_title):
        """查找新闻数据"""
        # SELECT * FROM news WHERE title LIKE '%白龙%'
        # 有%号
        sql_template = "SELECT * FROM news,new_source,new_category WHERE news.sid=new_source.sid and news.cid =new_category.cid and title LIKE '%%%s%%'"
        sql = sql_template % like_title
        self.cursor.execute(sql)
        return self.cursor.fetchall()[0]

    def find_most_news(self):
        """查找新闻数据"""
        # 使用聚合函数max
        sql = "SELECT * FROM news WHERE tienum = (SELECT max(cast(tienum as signed)) FROM news)"
        self.cursor.execute(sql)
        return self.cursor.fetchall()[0]






url_list = \
    {'国内': 'https://temp.163.com/special/00804KVA/cm_guonei_0{}.js?callback=data_callback',
     '国际': 'https://temp.163.com/special/00804KVA/cm_guoji_0{}.js?callback=data_callback',
     '军事': 'https://temp.163.com/special/00804KVA/cm_war_0{}.js?callback=data_callback',
     '航空': 'https://temp.163.com/special/00804KVA/cm_hangkong_0{}.js?callback=data_callback',
     # '科技': 'https://tech.163.com/special/00097UHL/tech_datalist_0{}.js?callback=data_callback',
     '体育': 'https://temp.163.com/special/00804KVA/cm_sports_0{}.js?callback=data_callback',
     '度假': 'https://temp.163.com/special/00804KVA/cm_dujia_0{}.js?callback=data_callback',
     }


