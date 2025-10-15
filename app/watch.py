#!/usr/bin/env python3

# -*- coding: utf-8 -*-

# Monitor pages
# 14/10/2025	0.01	Initial version


import os
import sys
import yaml
import time
import json
import shutil
import tempfile
import signal
import argparse
import logging
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException, NoSuchElementException

__version__ = '0.01'
PROG_NAME = __file__.split('/')[-1]
CONFIG_FILE = "config.yml"
TMP_DIR = tempfile.mkdtemp(prefix="watch") # Temporary directory for browser profiles

def get_options():
	""" Argument control """
	parser = argparse.ArgumentParser(description=f"--== Monitor pages v{__version__} ==--")
	parser.add_argument("-V", "--version", action="version", version=f"{PROG_NAME} v{__version__}")
	parser.add_argument("-d", "--debug", dest="debug", help="Enable debug mode", action="store_true")
	parser.add_argument("--target", nargs="*", help="Target(s) to monitor")
	parser.add_argument("--notify", nargs="*", help="Notification method(s) to use")
	return parser.parse_args()

def set_logger(name: str, level: int = logging.INFO) -> logging.Logger:
	""" Initialize logger """
	logger = logging.getLogger(name)
	if not logger.hasHandlers():
		logger.setLevel(level)
		handler = logging.StreamHandler()
		formatter = logging.Formatter('[%(asctime)s][%(levelname)s][%(name)s] %(message)s')
		handler.setFormatter(formatter)
		logger.addHandler(handler)
	return logger

def cleanup_tmp_dir(signum=None, frame=None):
	""" Remove selenium temporary directory """
	if os.path.exists(TMP_DIR):
		shutil.rmtree(TMP_DIR)
		logger.debug(f"{TMP_DIR} temporary directory cleaned.")
	sys.exit(0)

""" Main """
# Load config
with open(CONFIG_FILE, "r") as f:
	settings = yaml.safe_load(f)

MAX_CAPTION_LENGTH = settings.get("max_caption_length", 900)
CHROMEDRIVER_PATH = settings.get("chromedriver_path", "/usr/bin/chromedriver")
PAGE_RENDER_WAIT = settings.get("page_render_wait", 2.0)



# Graceful cleanup on exit


signal.signal(signal.SIGINT, cleanup_tmp_dir)
signal.signal(signal.SIGTERM, cleanup_tmp_dir)

# ------------------ Utilities ------------------
def build_driver():
	options = webdriver.ChromeOptions()
	options.add_argument(f"--user-data-dir={TMP_DIR}")
	options.add_argument("--headless=new")
	options.add_argument("--disable-gpu")
	options.add_argument("--no-sandbox")
	service = Service(CHROMEDRIVER_PATH)
	return webdriver.Chrome(service=service, options=options)

def load_seen(file_path):
	if os.path.exists(file_path):
		with open(file_path, "r") as f:
			return set(json.load(f))
	return set()

def save_seen(file_path, seen):
	os.makedirs(os.path.dirname(file_path), exist_ok=True)
	with open(file_path, "w") as f:
		json.dump(list(seen), f)

# ------------------ Notification ------------------
def send_telegram(title, url, image_url=None):
	cfg = settings["notification"]["telegram"]
	if not cfg.get("enabled", False):
		return
	token = cfg["token"]
	chat_id = cfg["chat_id"]
	caption = f"{title}\n{url}"[:MAX_CAPTION_LENGTH]
	try:
		if image_url:
			resp = requests.get(image_url)
			resp.raise_for_status()
			files = {"photo": ("image.jpg", resp.content)}
			data = {"chat_id": chat_id, "caption": caption}
			requests.post(f"https://api.telegram.org/bot{token}/sendPhoto", files=files, data=data).raise_for_status()
		else:
			requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
						  data={"chat_id": chat_id, "text": caption}).raise_for_status()
		logger.info("Telegram notification sent.")
	except Exception as e:
		logger.warning(f"Telegram send failed: {e}")

# Placeholder functions for email/discord
def send_discord(title, url, image_url=None):
	cfg = settings["notification"]["discord"]
	if not cfg.get("enabled", False):
		return
	webhook_url = cfg["webhook_url"]
	data = {"content": f"{title}\n{url}"}
	try:
		requests.post(webhook_url, json=data).raise_for_status()
		logger.info("Discord notification sent.")
	except Exception as e:
		logger.warning(f"Discord send failed: {e}")

def send_email(title, url):
	# Implementation omitted for brevity
	pass

# ------------------ Main Monitor ------------------
def fetch_listing(driver, target_cfg):
	url = target_cfg["target_listing_url"]
	selector = target_cfg["listing_link_selector"]
	title_selector = target_cfg["article_title_selector"]
	image_selector = "img"
	driver.get(url)
	time.sleep(PAGE_RENDER_WAIT)
	elements = driver.find_elements(By.CSS_SELECTOR, selector)
	articles = []
	for el in elements:
		try:
			link = el.get_attribute("href")
			title_el = el.find_element(By.CSS_SELECTOR, title_selector)
			title = title_el.text.strip()
			img_el = el.find_element(By.CSS_SELECTOR, image_selector)
			img_url = img_el.get_attribute("src")
			articles.append((title, link, img_url))
		except NoSuchElementException:
			continue
	return articles

def monitor_target(target_name, target_cfg):
	logger.info(f"Started monitor for {target_name} -> {target_cfg['target_listing_url']}")
	seen_file = target_cfg.get("seen_file", f"targets/{target_name}-seen.json")
	seen_articles = load_seen(seen_file)

	driver = build_driver()
	try:
		articles = fetch_listing(driver, target_cfg)
		for title, link, img_url in articles:
			if link not in seen_articles:
				logger.info(f"NEW [{target_name}] {title} -> {link}")
				send_telegram(title, link, img_url)
				send_discord(title, link, img_url)
				send_email(title, link)
				seen_articles.add(link)
		save_seen(seen_file, seen_articles)
	except WebDriverException as e:
		logger.error(f"Unhandled error in monitor for {target_name}: {e}")
	finally:
		driver.quit()

# ------------------ Entry Point ------------------
if __name__ == "__main__":
	args = get_options()
	if args.debug:
		log_level = 10	# DEBUG
	else:
		log_level = 20	# INFO
	logger = set_logger(PROG_NAME, log_level)

	targets_to_run = []
	for t in settings.get("targets", []):
		for name, cfg in t.items():
			if cfg.get("enabled", True):
				if not args.target or name in args.target:
					targets_to_run.append((name, cfg))

	if not targets_to_run:
		logger.warning("No targets to monitor, exiting.")
		sys.exit(1)

	for name, cfg in targets_to_run:
		monitor_target(name, cfg)

	cleanup_tmp_dir()