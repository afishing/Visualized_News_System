import pymysql






# 给new_source表写出上述的增删改查方法


def get_sources():
    """获取新闻数据"""
    cursor = get_cursor()
    cursor.execute("SELECT * FROM new_source")
    # 返回数组，元素是每个新闻的列表
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'sid': item[0],
            'sname': item[1],
            'addtime': item[2],
        })
    return data

def insert_source(sname, addtime):
    cursor = get_cursor()
    cursor.execute(
        "INSERT INTO new_source (sname, addtime) VALUES (%s, %s)", (sname, addtime)
    )
    cursor.connection.commit()

def get_sources():
    """获取新闻数据"""
    cursor = get_cursor()
    cursor.execute("SELECT * FROM new_source")
    # 返回数组，元素是每个新闻的列表
    arr = cursor.fetchall()
    data = []
    for item in arr:
        data.append({
            'sid': item[0],
            'sname': item[1],
            'addtime': item[2],
        })
    return data

def delete_source(sid):
    cursor = get_cursor()
    cursor.execute("DELETE FROM new_source WHERE sid=%s", sid)
    cursor.connection.commit()

def update_source(data):
    cursor = get_cursor()
    cursor.execute(
        "UPDATE new_source SET sid=%s, sname=%s,addtime=%s WHERE sid=%s",
        (data[""], data["sname"], data["addtime"], data["sid"])
    )
    cursor.connection.commit()

def get_cursor():
    conn = pymysql.connect(
        host="localhost", user="root", password="wsp0222.", database="news_db"
    )
    cursor = conn.cursor()
    return cursor

def delete_source(sid):
    cursor = get_cursor()
    cursor.execute("DELETE FROM new_source WHERE sid=%s", sid)
    cursor.connection.commit()

def update_source(data):
    cursor = get_cursor()
    cursor.execute(
        "UPDATE new_source SET sname=%s, addtime=%s WHERE sid=%s",
        (data["username"], data["addtime"], data["uid"])
    )
    cursor.connection.commit()


