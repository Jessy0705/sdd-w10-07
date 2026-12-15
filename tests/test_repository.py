"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_get_item_from_sample_db(sample_db):
    item = repository.get_item(sample_db, 2)
    assert item["category"] == "水壺"
    assert item["location"] == "餐廳"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


def test_find_items_by_category(sample_db):
    ids = [it["id"] for it in repository.find_items(sample_db, category="雨傘")]
    assert ids == [1, 3]


def test_mark_claimed(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    item = repository.get_item(sample_db, 1)
    assert item["status"] == "已認領"

# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_cannot_mark_claimed_twice(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.mark_claimed(sample_db, 1, "李小華") is False


def test_find_items_by_category_and_location(sample_db):
    items = repository.find_items(sample_db, category="雨傘", location="圖書館")
    assert [it["id"] for it in items] == [1]


def test_find_items_excludes_claimed_items(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    ids = [it["id"] for it in repository.find_items(sample_db, category="雨傘")]
    assert 1 not in ids
    assert ids == [3]


def test_count_claimed_by(sample_db):
    assert repository.count_claimed_by(sample_db, "王小明") == 0
    assert repository.count_claimed_by(sample_db, "沒認領過的人") == 0
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.count_claimed_by(sample_db, "王小明") == 1

def test_stats_by_category(sample_db):
    rows = repository.category_stats(sample_db)
    by_category = {row["類別"]: row for row in rows}

    assert "鑰匙" in by_category
    assert by_category["鑰匙"]["總件數"] == 0
    assert by_category["鑰匙"]["待認領"] == 0
    assert by_category["鑰匙"]["已認領"] == 0

    assert by_category["雨傘"]["總件數"] == 2
    assert by_category["雨傘"]["待認領"] == 2
    assert by_category["雨傘"]["已認領"] == 0

# ---------------- W12 第⼀輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1

# ------------- W14 第一輪 -------------
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names