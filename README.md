# auto_publich

老歌公众号自动发布系统。

## 功能
- 歌曲资源管理（CSV）
- 7种文章体例轮换
- 微信公众平台自动发布（opencli）
- 百度云视频自动下载（bypy）

## 使用

```bash
# 查看歌曲库状态
python3 song_index.py

# 下载视频 + 发布文章
bash publish.sh "标题" "老夫" /tmp/article.txt "歌手" "歌曲"
```
