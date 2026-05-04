if __name__ == '__main__':
    spiderUrl = 'https://news.163.com/special/cm_guonei/?callback=data_callback'
    start_urls = spiderUrl.split(";")
    print(start_urls)