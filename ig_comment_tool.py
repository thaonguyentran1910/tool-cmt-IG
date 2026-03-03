# -*- coding: utf-8 -*-
"""
Tool automation comment Instagram cho profile nghệ sĩ bằng nhiều tài khoản có sẵn.
Dùng instagrapi (Instagram Private API).
"""
import os
import re
import random
import time
import yaml
from pathlib import Path

from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired, TwoFactorRequired


CONFIG_PATH = Path(__file__).parent / "config.yaml"
DEFAULT_SESSION_DIR = Path(__file__).parent / "sessions"


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Chưa có file config. Hãy copy 'config.example.yaml' thành 'config.yaml' và điền thông tin."
        )
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def username_from_profile_url(url):
    """Lấy username từ URL profile Instagram."""
    url = url.rstrip("/")
    return url.split("/")[-1] or url.split("/")[-2]


def get_or_login_client(username: str, password: str, session_folder: str):
    """Đăng nhập hoặc load session đã lưu."""
    session_path = Path(session_folder) / f"{username}.json"
    cl = Client()
    cl.delay_range = [1, 3]

    if session_path.exists():
        try:
            cl.load_settings(session_path)
            cl.login(username, password)
            # Session còn hiệu lực
            return cl
        except Exception as e:
            print(f"  Session hết hạn hoặc lỗi, đăng nhập lại: {e}")

    try:
        cl.login(username, password)
        Path(session_folder).mkdir(parents=True, exist_ok=True)
        cl.dump_settings(session_path)
        return cl
    except TwoFactorRequired:
        code = input(f"  Nhập mã 2FA cho {username}: ").strip()
        cl.login(username, password, verification_code=code)
        cl.dump_settings(session_path)
        return cl
    except ChallengeRequired as e:
        print(f"  Instagram yêu cầu xác minh (challenge) cho {username}. Đăng nhập thủ công trên app/trình duyệt rồi thử lại.")
        raise e


def run():
    config = load_config()
    artist = config["artist"]
    accounts = config["accounts"]
    comments_list = config["comments"]
    settings = config.get("settings", {})
    delay_between = settings.get("delay_between_accounts", 45)
    delay_before = settings.get("delay_before_comment", 10)
    session_folder = settings.get("session_folder") or str(DEFAULT_SESSION_DIR)
    if not Path(session_folder).is_absolute():
        session_folder = str(Path(__file__).parent / session_folder)
    posts_to_comment = artist.get("posts_to_comment", 1)

    profile_url = artist["profile_url"]
    artist_username = username_from_profile_url(profile_url)
    print(f"Profile nghệ sĩ: @{artist_username}")
    print(f"Số bài sẽ comment: {posts_to_comment}")
    print(f"Số tài khoản: {len(accounts)}")
    print("-" * 50)

    user_id = None  # Sẽ lấy ở tài khoản đầu tiên đăng nhập thành công

    for i, acc in enumerate(accounts):
        username = acc["username"]
        password = acc["password"]
        print(f"\n[{i+1}/{len(accounts)}] Đang xử lý: {username}")

        try:
            cl = get_or_login_client(username, password, session_folder)
            time.sleep(delay_before)

            if user_id is None:
                try:
                    user_id = cl.user_id_from_username(artist_username)
                except Exception as e:
                    print(f"  Không lấy được user_id @{artist_username}: {e}")
                    continue

            medias = cl.user_medias(user_id, amount=posts_to_comment)
            if not medias:
                print(f"  Không có bài nào từ @{artist_username} (hoặc không xem được).")
                continue

            for media in medias:
                comment_text = random.choice(comments_list)
                media_id = cl.media_id(media.pk)
                try:
                    cl.media_comment(media_id, comment_text)
                    print(f"  Đã comment vào bài {media.pk}: \"{comment_text}\"")
                except Exception as e:
                    print(f"  Lỗi khi comment bài {media.pk}: {e}")
                time.sleep(random.randint(2, 6))

        except Exception as e:
            print(f"  Lỗi với {username}: {e}")

        if i < len(accounts) - 1:
            wait = delay_between + random.randint(-5, 10)
            print(f"  Chờ {wait}s trước tài khoản tiếp theo...")
            time.sleep(wait)

    print("\nHoàn tất.")


if __name__ == "__main__":
    run()
