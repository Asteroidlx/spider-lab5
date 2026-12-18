# -*- coding: utf-8 -*-
"""案例1  百度自动检索：Selenium 驱动 Edge 打开百度首页，自动输入关键词并回车检索，
解析检索结果（标题、链接、摘要），最后保存为 CSV 文件。"""
import csv
import re
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from driver_util import create_driver

KEYWORD = "淮安大学"
BAIDU_URL = "https://www.baidu.com/"
CSV_PATH = "baidu_results.csv"
SHOT_PATH = "screenshot_baidu_search.png"


def open_baidu_and_search(driver, keyword):
    """打开百度首页，在搜索框输入关键词并按回车，等待检索结果页加载。"""
    driver.get(BAIDU_URL)
    wait = WebDriverWait(driver, 20)
    box = wait.until(EC.element_to_be_clickable((By.ID, "chat-textarea")))
    box.click()
    box.send_keys(keyword)
    time.sleep(0.5)
    box.send_keys(Keys.ENTER)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div#content_left")))
    time.sleep(3)
    return driver.current_url


def parse_results(driver):
    """解析检索结果：遍历结果容器，取标题、真实链接与摘要。"""
    items = []
    seen = set()
    for el in driver.find_elements(By.CSS_SELECTOR, "div.result, div.result-op"):
        h3 = el.find_elements(By.CSS_SELECTOR, "h3")
        if not h3:
            continue
        title = h3[0].text.strip()
        url = el.get_attribute("mu") or ""
        if not title or not url or "nourl.ubs.baidu.com" in url:
            continue
        if title in seen:
            continue
        seen.add(title)
        text = re.sub(r"\s+", " ", el.text.strip())
        summary = text.replace(title, "", 1).strip()[:150]
        items.append([len(items) + 1, title, url, summary])
    return items


def save_csv(items, path):
    """把抓到的检索结果写入 CSV 文件（utf-8-sig 便于 Excel 直接打开）。"""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["序号", "标题", "链接", "摘要"])
        writer.writerows(items)


def main():
    start = time.time()
    driver = create_driver(headless=False)   # 百度对无界面模式会弹验证码，用有界面模式
    try:
        search_url = open_baidu_and_search(driver, KEYWORD)
        items = parse_results(driver)
        print("检索 URL：", search_url)
        print("共解析出 %d 条检索结果" % len(items))
        for it in items:
            print("  %d. %s" % (it[0], it[1]))
        save_csv(items, CSV_PATH)
        driver.save_screenshot(SHOT_PATH)
        print("已保存到", CSV_PATH, "，页面截图", SHOT_PATH)
    finally:
        driver.quit()
    print("运行耗时 %.1f 秒" % (time.time() - start))


if __name__ == "__main__":
    main()
