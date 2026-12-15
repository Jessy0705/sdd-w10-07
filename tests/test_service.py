"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest
from config import MAX_CLAIMS_PER_PERSON
import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_search_not_found(sample_db):
    result = service.search(sample_db, "鑰匙", "操場")
    assert result["ok"] is True
    assert result["data"]["items"] == []


def test_claim_already_claimed(sample_db):
    assert service.claim(sample_db, 1, "王小明")["ok"] is True
    assert service.claim(sample_db, 1, "李大華")["ok"] is False


def test_claim_max_limit(db):
    for i in range(MAX_CLAIMS_PER_PERSON + 1):
        service.report_found(db, "雨傘", "圖書館", f"測試物品 {i + 1}")
        expected_ok = (i + 1) <= MAX_CLAIMS_PER_PERSON
        assert service.claim(db, i + 1, "王小明")["ok"] is expected_ok

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 測試描述超過 50 字上限時登記應失敗（抓 P-S2：上限被改成 60 字時會 FAIL）
def test_report_found_description_exceeds_50_chars(db):
    assert service.report_found(db, "雨傘", "圖書館", "a" * 51)["ok"] is False


# 測試登記不在允許清單內的地點時應失敗（抓 P-S3：只檢查 None 時會 FAIL）
def test_report_found_location_not_in_list(db):
    assert service.report_found(db, "雨傘", "月球")["ok"] is False


def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3


# ------------- W14 第一輪 -------------
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]