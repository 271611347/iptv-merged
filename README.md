# iptv-merged

自动合并公开 IPTV 列表，每 6 小时由 GitHub Actions 刷新一次，产物覆盖本仓库的 `merged.m3u`。

## 订阅地址

- Raw：https://raw.githubusercontent.com/271611347/iptv-merged/main/merged.m3u
- jsDelivr CDN：https://cdn.jsdelivr.net/gh/271611347/iptv-merged@main/merged.m3u

把上面任意一条填进播放器的“订阅地址/网络连接”即可，随仓库更新自动刷新。

## 当前内容

约 812 个频道，按组划分：央视频道、港澳台频道、卫视频道、体育、电影、动画、音乐、地方频道等。

## 来源

- guovin/iptv-api（gd 分支）
- Titancar98/hk-iptv
- iptv-org/iptv 的 hk、mo、tw、cn 列表

## 自动更新

- 定时：每 6 小时（cron `17 */6 * * *`），也可在 Actions 页手动触发；
- 合并脚本：`merge.py`，抓取全部来源后按 URL、分组+名称去重；
- 有变化才会提交，提交内容只包含 `merged.m3u`。
