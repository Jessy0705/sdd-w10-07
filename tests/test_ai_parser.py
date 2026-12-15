"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text", [
    ("", ""),
    (None, ""),
])
def test_parse_reply_empty_input_returns_defaults(reply, user_text):
    assert ai_parser.parse_reply(reply, user_text) == {
        "action": "未知",
        "category": "未知",
        "location": "未知",
        "item_id": None,
    }


@pytest.mark.parametrize("user_text, expected", [
    ("請問有人撿到我的雨傘嗎？", "查詢|雨傘|未知"),
    ("我在圖書館撿到水壺", "登記|水壺|圖書館"),
    ("我要認領 2 號耳機", "認領|耳機|未知"),
])
def test_keyword_ask_action_priority(user_text, expected):
    ask = ai_parser.make_keyword_ask()
    assert ask(user_text) == expected


def test_groq_ask_retries_until_max_limit(monkeypatch):
    monkeypatch.setattr(ai_parser.time, "sleep", lambda _: None)
    calls = []

    class FakeCompletions:
        def create(self, **kwargs):
            calls.append(kwargs)
            if len(calls) <= 2:
                raise RuntimeError("Error code: 429 - Rate limit exceeded")

            class FakeMsg:
                content = "登記|雨傘|圖書館"

            class FakeChoice:
                message = FakeMsg()

            class FakeResp:
                choices = [FakeChoice()]

            return FakeResp()

    class FakeChat:
        completions = FakeCompletions()

    class FakeClient:
        chat = FakeChat()

    ask = ai_parser.make_groq_ask(FakeClient(), model="fake-model", max_retries=2)
    result = ask("我在圖書館撿到雨傘")

    assert result == "登記|雨傘|圖書館"
    assert len(calls) == 3
# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 測試 P-A2：AI 回覆同一欄位出現兩個有效類別時，應只取最早出現的那一個
@pytest.mark.parametrize("reply, user_text, expected_category", [
    ("登記|水壺和雨傘|圖書館", "我在圖書館撿到水壺和雨傘", "水壺"),
    ("查詢|耳機或鑰匙|教室", "我在教室掉了耳機或鑰匙", "耳機"),
])
def test_parse_reply_multiple_categories_takes_first(reply, user_text, expected_category):
    result = ai_parser.parse_reply(reply, user_text)
    assert result["category"] == expected_category

# ---------------- W12 第⼀輪 ----------------
@pytest.mark.parametrize("text, expected", [
("我要認領３號", "我要認領3號"),
("認領１２號", "認領12號"),
("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected


# -------------- W14 第一輪 --------------
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected