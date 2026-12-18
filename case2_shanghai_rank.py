# -*- coding: utf-8 -*-
"""案例2  软科中国大学排名（2025）：Selenium 驱动 Edge 打开排名页，用 ActionChains
模拟鼠标点击“下一页”按钮翻页，逐页解析排名表格并保存为 CSV 文件。"""
import csv
import time

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from driver_util import create_driver

URL = "https://www.shanghairanking.cn/rankings/bcur/2025"
CSV_PATH = "shanghai_ranking_2025.csv"
SHOT_PATH = "screenshot_shanghai_rank.png"


def wait_table(driver):
    """显式等待排名表格的第一行出现。"""
    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "table.rk-table tbody tr")))
    time.sleep(1)


def open_ranking(driver):
    """打开软科中国大学排名页，等待表格渲染并截图（相当于本案例的“登录”步骤）。"""
    driver.get(URL)
    wait_table(driver)
    driver.save_screenshot(SHOT_PATH)


def parse_page(driver):
    """解析当前页排名表格的每一行，返回二维列表。"""
    rows = []
    for tr in driver.find_elements(By.CSS_SELECTOR, "table.rk-table tbody tr"):
        tds = tr.find_elements(By.CSS_SELECTOR, "td")
        if len(tds) < 6:
            continue
        try:
            name_cn = tr.find_element(By.CSS_SELECTOR, "span.name-cn").text.strip()
            name_en = tr.find_element(By.CSS_SELECTOR, "span.name-en").text.strip()
        except Exception:
            name_cn, name_en = tds[1].text.strip(), ""
        tag_el = tr.find_elements(By.CSS_SELECTOR, "p.tags")
        tags = tag_el[0].text.strip().replace("\n", " ") if tag_el else ""
        rows.append([
            tds[0].text.strip(), name_cn, name_en, tags,
            tds[2].text.strip(), tds[3].text.strip(),
            tds[4].text.strip(), tds[5].text.strip(),
        ])
    return rows


def go_next_page(driver):
    """用 ActionChains 把鼠标移动到“下一页”按钮并点击，返回是否成功翻页。"""
    nxt = driver.find_element(By.CSS_SELECTOR, "li.ant-pagination-next")
    if "ant-pagination-disabled" in (nxt.get_attribute("class") or ""):
        return False
    old_title = driver.find_element(
        By.CSS_SELECTOR, "li.ant-pagination-item-active").get_attribute("title")
    old_last = driver.find_elements(
        By.CSS_SELECTOR, "table.rk-table tbody tr")[-1].text

    def page_changed(d):
        title = d.find_element(
            By.CSS_SELECTOR, "li.ant-pagination-item-active").get_attribute("title")
        rows = d.find_elements(By.CSS_SELECTOR, "table.rk-table tbody tr")
        return title != old_title and rows and rows[-1].text != old_last

    # 翻页有时会被页面重渲染打断，失败后重新定位按钮再点一次
    for attempt in range(4):
        nxt = driver.find_element(By.CSS_SELECTOR, "li.ant-pagination-next")
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", nxt)
        time.sleep(0.6)
        nxt = driver.find_element(By.CSS_SELECTOR, "li.ant-pagination-next")
        ActionChains(driver).move_to_element(nxt).pause(0.3).click().perform()
        try:
            WebDriverWait(driver, 10).until(page_changed)
            time.sleep(1.0)
            return True
        except Exception as err:
            print("  第 %d 次点击“下一页”未生效：%s" % (attempt + 1, type(err).__name__))
    raise RuntimeError("点击“下一页”多次仍未翻页，已停止")


def save_csv(rows, path):
    """把全部排名数据写入 CSV 文件。"""
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["排名", "学校名称", "英文名称", "办学标签",
                         "省市", "类型", "总分", "办学层次"])
        writer.writerows(rows)


def main():
    start = time.time()
    driver = create_driver(headless=True)   # 软科页面无需登录，可用无界面模式
    try:
        open_ranking(driver)
        all_rows, page = [], 1
        while True:
            rows = parse_page(driver)
            all_rows.extend(rows)
            save_csv(all_rows, CSV_PATH)   # 每页都落盘，避免中途失败丢数据
            print("第 %2d 页：解析 %d 条，累计 %d 条" % (page, len(rows), len(all_rows)))
            if not go_next_page(driver):
                break
            page += 1
        print("共解析 %d 条，已保存到 %s" % (len(all_rows), CSV_PATH))
    finally:
        driver.quit()
    print("运行耗时 %.1f 秒" % (time.time() - start))


if __name__ == "__main__":
    main()
