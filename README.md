# 实验4 动态网页爬取（Selenium + Edge）

大数据采集与处理 实验4 · 吴林轩（112404150218，软件1242）

实验要求“任选其中之二”，本项目完成了以下两个案例：

| 案例 | 任务 | 脚本 | 结果文件 |
| ---- | ---- | ---- | ---- |
| 案例1 | 自动打开百度首页、输入关键词、回车检索并给出检索结果 | `case1_baidu_search.py` | `baidu_results.csv`、`screenshot_baidu_search.png` |
| 案例2 | 用 Selenium 模拟鼠标翻页，爬取软科中国大学排名（2025）全部 20 页 | `case2_shanghai_rank.py` | `shanghai_ranking_2025.csv`、`screenshot_shanghai_rank.png` |

两个案例共用 `driver_util.py` 中的 `create_driver()` 创建 Edge 浏览器会话。

## 运行环境

- Python 3.14.4
- selenium 4.55.0（`pip install -r requirements.txt`）
- Microsoft Edge 159.0.4402.55
- msedgedriver 159.0.4402.55（由 Selenium Manager 自动下载到
  `C:\Users\19737\.cache\selenium\msedgedriver\win64\159.0.4402.55\msedgedriver.exe`，
  代码中的 `EDGE_DRIVER` 常量即此路径；换电脑时改成本机路径，删掉常量后会由 Selenium Manager 自动匹配）

## 运行方法

```powershell
cd spider_lab5
python case1_baidu_search.py     # 百度自动检索（需要可见的 Edge 窗口）
python case2_shanghai_rank.py    # 软科排名翻页爬取（无头模式，约 95 秒）
```

## 实现要点

### 案例1 百度自动检索

- 百度新版首页的可见搜索框是 `textarea#chat-textarea`（旧的 `input#kw`、`input#su` 已隐藏），
  按钮为 `button#chat-submit-button`；本脚本用 `WebDriverWait` + `EC.element_to_be_clickable`
  等搜索框可点击后 `click()`、`send_keys("淮安大学")`，再按 `Keys.ENTER` 回车提交检索，
  然后等待 `div#content_left` 结果区出现。
- 无头（headless）模式会被百度弹出“安全验证码”页面，所以案例1 使用有界面模式
  （`create_driver(headless=False)`）。
- 解析：遍历 `div.result, div.result-op`，取 `h3` 文本为标题、容器属性 `mu` 为真实链接
  （`h3 a` 的 href 是百度跳转链接），过滤 `nourl.ubs.baidu.com` 的卡片，按标题去重，
  摘要为容器文本去掉标题后的前 150 个字符。
- 存储：`csv.writer` 写入 `baidu_results.csv`，表头“序号、标题、链接、摘要”，编码 `utf-8-sig`（Excel 直接打开不乱码）。
- 实测结果：4 条检索结果，运行耗时 28.4 秒。

### 案例2 软科中国大学排名翻页爬取

- 地址 <https://www.shanghairanking.cn/rankings/bcur/2025>，页面显示“共 589 所学校”，
  每页 30 行、共 20 页（最后一页 19 行）。
- 解析：`table.rk-table tbody tr` 的每个 `tr` 取 6 个 `td`：
  `td[0]` 排名、`td[1]` 中的 `span.name-cn` / `span.name-en` / `p.tags`（中文校名 / 英文校名 / 办学标签）、
  `td[2]` 省市、`td[3]` 类型、`td[4]` 总分、`td[5]` 办学层次。
- 翻页：`ActionChains(driver).move_to_element(nxt).pause(0.3).click().perform()`
  点击 `li.ant-pagination-next`；`li.ant-pagination-next` 的 class 含 `ant-pagination-disabled` 时表示已到末页。
- 翻页判定：第 18 页起出现并列“500+”，第 18、19、20 页第一行排名文本都是“500+”，
  因此不能以“第一行文本变化”判断翻页，改为判断“当前页码 `li.ant-pagination-item-active` 的
  title 变化 **且** 表格最后一行文本变化”；点击后 `WebDriverWait(driver, 10).until(page_changed)`，
  失败会重新定位按钮重试（最多 4 次）。
- 存储：每翻完一页就把累计结果 `save_csv(all_rows, ...)` 落盘一次，避免中途失败丢数据；
  `utf-8-sig` 编码，共 8 列：排名、学校名称、英文名称、办学标签、省市、类型、总分、办学层次。
- 实测结果：589 条，运行耗时 96.8 秒。

## 结果文件说明

- `baidu_results.csv`：百度检索“淮安大学”的 4 条结果（序号、标题、链接、摘要）
- `shanghai_ranking_2025.csv`：软科 2025 中国大学排名 589 条记录
- `screenshot_baidu_search.png`：百度检索结果页截图
- `screenshot_shanghai_rank.png`：软科 2025 中国大学排名页面截图

## 常见问题

- `ModuleNotFoundError: No module named 'selenium'`：执行 `pip install -r requirements.txt`。
- 驱动版本不匹配 / 找不到 msedgedriver：Edge 升级后需重新下载对应版本的 msedgedriver，
  Selenium Manager 会在首次运行时自动匹配下载；也可手动放到 `EDGE_DRIVER` 指定的路径。
- 页面元素还没加载出来就报 `NoSuchElementException`：脚本已用 `WebDriverWait` 显式等待
  `EC.presence_of_element_located` / `EC.element_to_be_clickable`，不要用固定的
  `time.sleep()` 代替等待。
