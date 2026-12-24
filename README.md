# iptv-merged

自动合并公开 IPTV 列表，每 6 小时由 GitHub Actions 刷新一次。

## 订阅地址

- GitHub Raw：`https://raw.githubusercontent.com/USER/REPO/main/merged.m3u`
- jsDelivr：`https://cdn.jsdelivr.net/gh/USER/REPO@main/merged.m3u`

把 `USER/REPO` 替换成实际仓库即可。

## 来源

- guovin/iptv-api（gd 分支，含央视频道、卫视频道、港澳台等分组）
- Titancar98/hk-iptv
- iptv-org/iptv 的 hk、mo、tw、cn 列表

## 说明

- 定时任务每 6 小时运行，产物覆盖 `merged.m3u`；
- 列表仍在持续变化，失效条目会随来源更新而移除。
