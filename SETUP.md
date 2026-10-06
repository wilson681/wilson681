# 维护个人主页

主页对应公开仓库 `wilson681/wilson681`。README 使用仓库内 SVG，无第三方统计图片、浏览器 JavaScript 或自建服务。

## 修改介绍

修改 `profile.json`，再执行 `python scripts/make_info_card.py`。现有介绍来自公开账号和公开仓库，不包含私人项目或未经确认的职业经历。README 中的项目链接需同步手动修改。

## 更新贡献图

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt
python scripts/fetch_contributions.py
python scripts/render_heatmap_svg.py
python -m unittest discover -s tests -v
```

每天 UTC 06:17（马来西亚时间 14:17）自动运行，实际启动可能延迟。也可在 Actions → Update profile art → Run workflow 手动运行。只在数据有变化时提交。

抓取公开 GitHub HTML，不需要个人访问令牌。提交时使用 GitHub Actions 内置的 `GITHUB_TOKEN` 和 `contents: write` 权限，无需手动配置 Secret。上游 HTML 解析失败、日期重复/缺失或日历大小异常时任务会报错，保留之前的文件。当前连续天数允许今天尚未提交，按 GitHub 返回的日历最后一天计算。月份统计为日历窗口内的部分或完整月份，颜色沿用 GitHub 等级，最高贡献日使用额外亮绿色。

GitHub 可能在公开仓库长期无活动后停用定时任务；如发生，前往 Actions 重新启用。贡献内容以公开页面实际展示为准。

## 换成个人照片

当前 ASCII 图来自你的公开 GitHub 默认像素头像。真实照片请在本地放为 `source-photo.jpg`；原始照片和处理图默认已被 Git 忽略。

```sh
# 照片去背景功能使用 Python 3.11+ 环境
pip install -r scripts/requirements-portrait.txt
python scripts/prep_photo.py source-photo.jpg
python scripts/make_ascii_svg.py --label 'portrait / ascii'
```

`rembg` 首次运行会下载去背景模型。预处理包括去背景、CLAHE 灰度对比度增强、白底合成。仅发布生成的 SVG 即可。已去背景的图片可传 `--keep-background`。

重建当前头像：

```sh
python scripts/prep_photo.py assets/github-avatar.png --keep-background
python scripts/make_ascii_svg.py
```

SVG 动画播放一次后保持最终画面，支持减少动态效果的系统偏好。`STATIC=1 python scripts/make_info_card.py`（也适用于另两个 SVG 脚本）输出静态最终帧。发布前不带 `STATIC` 重新生成可恢复动画。

设计方向来自用户提供的 [Avi 终端主页示例](https://github.com/AVIVASHISHTA29/AVIVASHISHTA29)，此仓库脚本为独立实现。[GitHub profile README 文档](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)。
