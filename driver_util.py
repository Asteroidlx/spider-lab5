# -*- coding: utf-8 -*-
"""Selenium + Edge 公共驱动工具：创建浏览器实例。

本机 Edge 版本 159.0.4402.55，对应的 msedgedriver 由 Selenium Manager 自动下载到
用户缓存目录；如驱动换了位置，只需修改 EDGE_DRIVER 或把它放到下面路径即可。
"""
import os
import tempfile

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service

# 与 Edge 159.0.4402.55 匹配的 msedgedriver 路径（可替换为学生自己电脑的路径）
EDGE_DRIVER = r"C:\Users\19737\.cache\selenium\msedgedriver\win64\159.0.4402.55\msedgedriver.exe"


def create_driver(headless=False, window_size="1400,1000"):
    """创建 Edge 浏览器实例：加载 msedgedriver，配置窗口大小与语言。"""
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")          # 无界面模式（软科排名页可用）
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=" + window_size)
    opts.add_argument("--lang=zh-CN")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    # 每次使用独立的临时用户目录，避免与正在运行的 Edge 浏览器冲突
    opts.add_argument("--user-data-dir=" + tempfile.mkdtemp(prefix="edge_sel_"))

    if os.path.exists(EDGE_DRIVER):
        driver = webdriver.Edge(service=Service(EDGE_DRIVER), options=opts)
    else:
        driver = webdriver.Edge(options=opts)  # 没有本地驱动时由 Selenium Manager 自动下载

    # 去掉 navigator.webdriver 标记，降低被网站识别为自动化的概率
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
    })
    driver.set_page_load_timeout(60)
    return driver
