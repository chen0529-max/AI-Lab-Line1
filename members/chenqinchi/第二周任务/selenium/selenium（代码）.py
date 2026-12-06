from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import requests
import time
import os

if not os.path.exists('合同图片'):
    os.makedirs('合同图片')

driver = webdriver.Edge()
url = 'https://www.shsongjiang.net/case/1001.html'
driver.get(url)
time.sleep(3)

for page in range(1, 51):
    print(f"正在处理第 {page} 页...")
    
    try:
        images = driver.find_elements(By.TAG_NAME, 'img')
        
        if images:
            img_url = images[-1].get_attribute('src')
            
            if img_url.startswith('/'):
                img_url = 'https://www.shsongjiang.net' + img_url
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': url
            }
            img_data = requests.get(img_url, headers=headers).content
            
            file_name = f'合同图片/第{page}页.jpg'
            with open(file_name, 'wb') as f:
                f.write(img_data)
            print(f"成功保存: {file_name}")
            
        else:
            print(f"第 {page} 页未找到图片标签")

        next_button = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), '下一篇')] | //span[contains(text(), '下一篇')] | //button[contains(text(), '下一篇')]"))
        )
        
        old_url = driver.current_url
        next_button.click()
        
        try:
            WebDriverWait(driver, 5).until(
                lambda d: d.current_url != old_url
            )
        except:
            pass
        time.sleep(2)
        
    except Exception as e:
        print(f"第 {page} 页异常，停止爬取: {e}")
        driver.save_screenshot('error_page.png')
        break

driver.quit()