import requests
from bs4 import BeautifulSoup
import time
import random
import os
import csv

os.system('chcp 65001')

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

session = requests.Session()
session.trust_env = False
session.headers.update(headers)

all_movies = []

for start in range(0, 250, 25):
    print(f"正在爬取第 {start//25 + 1} 页...")
    url = f'https://movie.douban.com/top250?start={start}'
    
    try:
        response = session.get(url, timeout=10)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        movie_list = soup.find_all('div', class_='item')
        
        # 加上这一步：如果没找到电影卡片，说明被反爬拦截了，直接跳过
        if not movie_list:
            print(f"⚠️ 第 {start//25 + 1} 页被豆瓣拦截，没有找到数据，请休息一会儿再试。")
            continue
        
        for item in movie_list:
            # 1. 安全提取电影名
            title_tag = item.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "未知"
            
            # 2. 安全提取评分
            rating_tag = item.find('span', class_='rating_num')
            rating = rating_tag.text.strip() if rating_tag else "未知"
            
            # 3. 安全提取导演和年份
            info_p_tag = item.find('p')
            if info_p_tag:
                info_p = info_p_tag.text.strip()
                try:
                    director_part = info_p.split('主演')[0].strip()
                    director = director_part.replace('导演:', '').strip()
                except:
                    director = "未知"
                    
                try:
                    year_part = info_p.split('\n')[1].split('/')[0].strip()
                except:
                    year_part = "未知"
            else:
                director = "未知"
                year_part = "未知"
                
            all_movies.append({
                '电影名': title,
                '评分': rating,
                '导演': director,
                '年份': year_part
            })
            
        # 稍微拉长点休息时间，2-5秒随机，防封
        sleep_time = random.uniform(2, 5)
        time.sleep(sleep_time)
        
    except Exception as e:
        print(f"第 {start//25 + 1} 页出现异常: {e}")
        continue

print(f"\n总共获取了 {len(all_movies)} 部电影，正在保存到 CSV...")

if len(all_movies) > 0:
    with open('豆瓣Top250详细信息.csv', 'w', newline='', encoding='utf-8-sig') as f:
        fieldnames = ['电影名', '评分', '导演', '年份']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(all_movies)
        
    print("成功！数据已保存到 '豆瓣Top250详细信息.csv' 文件中！")
else:
    print("❌ 依然没有获取到任何数据，说明你的 IP 已经被豆瓣暂时拉黑了。")