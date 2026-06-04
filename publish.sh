#!/bin/bash
# ==============================================================
# 老歌公众号 - 全自动发布脚本
# 使用方法: bash publish.sh "标题" "作者" "正文文件路径" ["歌手名" "歌曲名" "体例编号"]
# 示例: bash publish.sh "高考《同桌的你》" "老夫" ./article.txt "老狼" "同桌的你" 4
# 如提供歌手/歌曲，会自动检查并下载视频
# ==============================================================

TITLE="$1"
AUTHOR="${2:-老夫}"
BODY_FILE="$3"
ARTIST="$4"
SONG="$5"
ARCHETYPE="$6"
GUANZHU_URL="https://mmbiz.qpic.cn/sz_mmbiz_jpg/9whZTiaic7jSicrht6ic2WgmB5OFicJyEibtACyo3BIibgLln615fgBgYmUBiaUcrcbICf7EIibuib3EhDa1aY7icDibR5pqoS4RPDAFpGwypZBUNS1TSTQ/0"
TOKEN="2063541597"

if [ -z "$TITLE" ]; then
  echo "Usage: bash publish.sh <标题> [作者] [正文文件] [歌手名] [歌曲名] [体例编号]"
  exit 1
fi

if [ "$TITLE" = "标题" ]; then
  echo "✗ 请传入正式标题，不要使用占位符「标题」"
  echo "示例: bash publish.sh \"听完张学友《祝福》，我给二十年没见的同桌写了封信\" \"老夫\" /tmp/article.txt \"张学友\" \"祝福\""
  exit 1
fi

if [ -z "$ARCHETYPE" ] && [ -n "$SONG" ]; then
  ARCHETYPE=$(python3 - "$SONG" "$ARTIST" <<'PY'
import sys
from song_index import PUBLISHED, suggest_archetype

song = sys.argv[1]
artist = sys.argv[2] if len(sys.argv) > 2 else ""
for item in reversed(PUBLISHED):
    if item.get("song") == song and item.get("artist") == artist and item.get("archetype"):
        print(item["archetype"])
        raise SystemExit
print(suggest_archetype(song, artist))
PY
)
fi

# ==============================================================
# Step 0: 下载视频 (如需要)
# ==============================================================
if [ -n "$ARTIST" ] && [ -n "$SONG" ]; then
  echo "=== 检查视频 ==="
  CHECK_RESULT=$(python3 /Users/fuhaitao/Projects/weixin/download.py --check "$ARTIST" "$SONG" 2>&1)
  if echo "$CHECK_RESULT" | grep -q "✅"; then
    echo "[0/6] 本地已有视频: $(echo "$CHECK_RESULT" | head -1)"
  else
    echo "[0/6] 下载视频..."
    python3 /Users/fuhaitao/Projects/weixin/download.py "$ARTIST" "$SONG"
  fi
  echo ""
fi

# 读取正文
if [ -n "$BODY_FILE" ] && [ -f "$BODY_FILE" ]; then
  BODY=$(cat "$BODY_FILE")
else
  BODY="$4"
fi

TITLE_JSON=$(TITLE="$TITLE" python3 - <<'PY'
import json
import os
print(json.dumps(os.environ.get("TITLE", ""), ensure_ascii=False))
PY
)
echo "=== 老歌公众号自动发布 ==="
echo "标题: $TITLE"
echo "作者: $AUTHOR"
if [ -n "$ARTIST" ] && [ -n "$SONG" ]; then
  echo "歌曲: $ARTIST《$SONG》"
fi
if [ -n "$ARCHETYPE" ]; then
  echo "体例: $ARCHETYPE"
fi
echo ""

# Step 1: 打开编辑器
echo "[1/6] 打开编辑器..."
EDITOR_URL="https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=77&share=1&lang=zh_CN&token=${TOKEN}"
opencli browser weixin_session open "$EDITOR_URL" 2>&1 | grep -q url && echo "  ✓ 已打开" || echo "  ✗ 打开失败"
sleep 4

# Step 2: 填充内容（标题 + 关注图 + 正文）
echo "[2/6] 填充内容..."
TITLE_FILL_RESULT=$(opencli browser weixin_session fill '#title' "$TITLE" 2>&1 | grep -v WARNING)
echo "$TITLE_FILL_RESULT"
if ! echo "$TITLE_FILL_RESULT" | grep -q '"verified": true'; then
  echo "  ✗ 标题填充失败"
  exit 1
fi

AUTHOR_FILL_RESULT=$(opencli browser weixin_session fill '#author' "$AUTHOR" 2>&1 | grep -v WARNING)
echo "$AUTHOR_FILL_RESULT"
if ! echo "$AUTHOR_FILL_RESULT" | grep -q '"verified": true'; then
  echo "  ! 作者填充未验证成功，继续尝试保存"
fi

BODY_FILL_RESULT=$(opencli browser weixin_session fill '.rich_media_content .ProseMirror[contenteditable=true]' "$BODY" 2>&1 | grep -v WARNING)
echo "$BODY_FILL_RESULT"
if ! echo "$BODY_FILL_RESULT" | grep -q '"filled": true'; then
  echo "  ✗ 正文填充失败：未找到正文编辑器"
  exit 1
fi

BODY_CHECK_RESULT=$(opencli browser weixin_session eval "
(function() {
  var editor = document.querySelector('.rich_media_content .ProseMirror[contenteditable=true]');
  var text = editor ? (editor.innerText || editor.textContent || '').trim() : '';
  return 'body chars: ' + text.length;
})()
" 2>&1 | grep -v WARNING)
echo "$BODY_CHECK_RESULT"
echo "  ✓ 内容已填充"

# Step 3: 一键排版
echo "[3/6] 一键排版..."
echo "  ! 暂时跳过一键排版：当前按钮可能触发非预期弹窗，先保证草稿保存"

# Step 4: 声明原创
echo "[4/6] 声明原创..."
echo "  ! 已跳过自动声明原创：旧选择器会误点出「转载文章」弹窗"
echo "  ! 保存草稿后请在微信后台手动检查原创声明"

# Step 5: 保存草稿
echo "[5/6] 保存草稿..."
sleep 1
SAVE_RESULT=$(opencli browser weixin_session eval "
(function() {
  function text(el) {
    return (el.innerText || el.textContent || '').replace(/\\s+/g, '').trim();
  }
  function visible(el) {
    var rect = el.getBoundingClientRect();
    var style = window.getComputedStyle(el);
    return rect.width > 0 && rect.height > 0 &&
      style.display !== 'none' && style.visibility !== 'hidden' &&
      style.opacity !== '0';
  }
  function disabled(el) {
    return el.disabled || el.getAttribute('aria-disabled') === 'true' ||
      /disabled|weui-desktop-btn_disabled|btn_disabled/.test(el.className || '');
  }
  function inDialog(el) {
    return !!el.closest('[role=dialog], .weui-desktop-dialog, .weui-desktop-dialog__wrp, .weui-dialog, .dialog_wrp');
  }

  var dialogTexts = Array.prototype.slice.call(document.querySelectorAll('[role=dialog], .weui-desktop-dialog, .weui-desktop-dialog__wrp, .weui-dialog, .dialog_wrp'))
    .filter(visible)
    .map(text)
    .join('|');
  if (/转载文章/.test(dialogTexts)) {
    var reprintDialog = Array.prototype.slice.call(document.querySelectorAll('[role=dialog], .weui-desktop-dialog, .weui-desktop-dialog__wrp, .weui-dialog, .dialog_wrp'))
      .filter(visible)
      .find(function(el) { return /转载文章/.test(text(el)); });
    var closeBtn = reprintDialog && reprintDialog.querySelector('.pop_closed, .weui-desktop-dialog__close-btn, .weui-desktop-dialog__close, [aria-label=关闭]');
    if (closeBtn) {
      closeBtn.click();
    } else {
      var cancelBtn = reprintDialog && Array.prototype.slice.call(reprintDialog.querySelectorAll('button, a, [role=button]'))
        .find(function(el) { return visible(el) && text(el) === '取消'; });
      if (cancelBtn) cancelBtn.click();
    }
  }

  var candidates = Array.prototype.slice.call(document.querySelectorAll('button, a, [role=button], .weui-desktop-btn, .btn'));
  var saveButtons = candidates.filter(function(el) {
    return visible(el) && !disabled(el) && !inDialog(el) && text(el) === '保存为草稿';
  });

  if (saveButtons.length === 0) {
    return 'blocked: save draft button not found';
  }
  if (saveButtons.length > 1) {
    return 'blocked: multiple save draft buttons found';
  }

  saveButtons[0].click();
  return 'clicked: save draft';
})()
" 2>&1 | grep -v WARNING)
echo "$SAVE_RESULT"
if ! echo "$SAVE_RESULT" | grep -q "clicked: save draft"; then
  echo "  ✗ 保存草稿失败：未找到唯一可点击的「保存为草稿」按钮，或当前有弹窗遮挡"
  echo "  请先关闭页面弹窗后重试；脚本已停止，避免误判为保存成功。"
  exit 2
fi
sleep 4

VERIFY_RESULT=$(opencli browser weixin_session eval "
(function() {
  function text(el) {
    return (el.innerText || el.textContent || '').replace(/\\s+/g, '').trim();
  }
  function visible(el) {
    var rect = el.getBoundingClientRect();
    var style = window.getComputedStyle(el);
    return rect.width > 0 && rect.height > 0 &&
      style.display !== 'none' && style.visibility !== 'hidden' &&
      style.opacity !== '0';
  }

  var visibleText = text(document.body);
  var dialogs = Array.prototype.slice.call(document.querySelectorAll('[role=dialog], .weui-desktop-dialog, .weui-desktop-dialog__wrp, .weui-dialog, .dialog_wrp'))
    .filter(visible)
    .map(text)
    .join('|');
  if (/转载文章/.test(dialogs)) return 'failed: reprint dialog opened';
  if (/保存成功|已保存|保存为草稿成功|草稿保存成功/.test(visibleText)) return 'verified: saved message';
  if (/保存为草稿/.test(visibleText)) return 'pending: still on editor, please verify draft list';
  return 'unknown: please verify draft list';
})()
" 2>&1 | grep -v WARNING)
echo "$VERIFY_RESULT"
if echo "$VERIFY_RESULT" | grep -q "^failed:"; then
  echo "  ✗ 保存草稿失败：保存后出现了非预期弹窗"
  exit 3
fi
echo "  ✓ 已点击保存草稿，请到草稿箱核对"

# Step 6: 验证草稿箱并更新索引
echo "[6/6] 验证草稿箱并更新索引..."
cd /Users/fuhaitao/Projects/weixin
DRAFT_LIST_URL="https://mp.weixin.qq.com/cgi-bin/appmsg?begin=0&count=10&type=77&action=list_card&token=${TOKEN}&lang=zh_CN"
opencli browser weixin_session open "$DRAFT_LIST_URL" >/dev/null 2>&1
sleep 4
DRAFT_VERIFY_RESULT=$(opencli browser weixin_session eval "
(function() {
  var title = ${TITLE_JSON};
  var bodyText = (document.body.innerText || document.body.textContent || '').replace(/\\s+/g, ' ').trim();
  return bodyText.indexOf(title) >= 0 ? 'verified: draft found' : 'failed: draft title not found';
})()
" 2>&1 | grep -v WARNING)
echo "$DRAFT_VERIFY_RESULT"
if ! echo "$DRAFT_VERIFY_RESULT" | grep -q "verified: draft found"; then
  echo "  ✗ 草稿箱未找到标题，索引不会更新"
  exit 4
fi

if [ -n "$ARTIST" ] && [ -n "$SONG" ]; then
  python3 - "$SONG" "$ARTIST" "$TITLE" "$ARCHETYPE" <<'PY'
import sys
from datetime import datetime
from song_index import PUBLISHED, ARCHETYPE_HISTORY, add_archetype, add_published

song, artist, title, archetype = sys.argv[1:5]
today = datetime.now().strftime("%Y-%m-%d")

already_published = any(p.get("song") == song and p.get("artist") == artist for p in PUBLISHED)
add_published(song, artist, today, title, archetype or None)

if archetype:
    archetype_id = int(archetype)
    if not already_published:
        add_archetype(archetype_id)

status = "已存在，跳过重复写入" if already_published else "已写入"
print(f"  ✓ 索引{status}: {artist}《{song}》 {today} 体例{archetype or '-'}")
PY
else
  echo "  ! 未提供歌手/歌曲，草稿已验证，但索引未自动写入"
fi

echo ""
echo "=== 发布完成 ==="
echo "草稿箱已验证，请检查封面、排版、原创声明和视频后再定时发布"
