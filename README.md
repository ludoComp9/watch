# Watch

A small Python script to scrape web pages and push link about the new articles to Telegram, Discord or email.

# Important

Web scraping itself isn’t illegal, but it can violate laws, terms of service, or data rights depending on how and where it’s done.

HERE BE SURE TO BE AUTHORIZE TO SCRAPE THE REMOTE RESSOURCES BEFORE TO USE THE PROGRAM.

## Allowed or Tolerated cases

Scraping is usually fine if:

- The website doesn’t forbid it in its robots.txt file or Terms of Service (ToS).
- You’re not collecting personal, private, or sensitive data (GDPR, privacy laws, etc.).
- You don’t overload the server (e.g., you rate-limit your requests).
- You don’t use the data for commercial purposes without permission.

***Examples***

- Scraping open public data for statistics or research.
- Using a public API.
- Monitoring your own website for changes.

## Prohibeted or Risky usage

It becomes illegal or ethically wrong if:
- The site’s ToS explicitly forbids scraping or automated access.
- You bypass authentication, CAPTCHAs, or other protection mechanisms.
- You scrape personal or sensitive data (like emails, accounts, or leaks).
- You cause too much traffic, potentially harming the website (a kind of DoS attack).

***Examples***

- Scraping user profiles from LinkedIn or Facebook.
- Scraping dark web or leak databases (illegal).
- Scraping a private API or protected endpoint.

# Features

- Multi-targets via config.yml
- Multi-notifications : Telegram, Discord, Email (activables via enabled: true/false)
- Force target or notification via arguments
- Auto cleanup of temporary directory

# Note

This tool has been successfully tested on Linux Debian 13/Python 3.13.5.

A Docker compose is also provided to run `watch.py` in a contener.

# Requirements

***Git tool***

```shell
sudo apt update && sudo apt install git -y
```

***In case of Docker is not yet installed***

```shell
sudo su
apt-get install -y curl
curl https://get.docker.com | /bin/bash
```


# Installation

```shell
git clone https://github.com/ludoComp9/watch.git
cd watch
```

## To execute script on your host

```shell
cd app
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
```

# Configuration

You have to set remote pages to scrape and notification system(s).
To do this, copy `app/config.yml.sample` to `app/config.yml`

```shell
cp app/config.yml.sample app/config.yml
vi app/config.yml
```

Define Telegram bot (Token & Chat ID) and/or Discord channel used to send notification.
See [HOWTO](./HOWTO.md)

# Usage

- Execute script on the host

```shell
sudo python3 -m venv venv
```
- With Docker Compose

```shell
sudo docker compose up -d
```

```plaintext
usage: watch.py [-h] [-V] [-d] [--target [TARGET ...]] [--notify [NOTIFY ...]]

--== Monitor pages v0.01 ==--

options:
  -h, --help            show this help message and exit
  -V, --version         show program's version number and exit
  -d, --debug           Enable debug mode
  --target [TARGET ...]
                        Target(s) to monitor
  --notify [NOTIFY ...]
                        Notification method(s) to use
```