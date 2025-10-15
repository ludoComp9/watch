# Example

## Detect and push Telegram notification in case of new article post on https://www.example.com/blog

### Target definition

From `config.yml`, go to `targets`section:

```plaintext
# ---------------- Targets ----------------
targets:
````

Add `example` branch specifying which tag(s) to inspect

```plaintext
  - example:
      enabled: true
      target_listing_url: "https://example.com/blog"
      listing_link_selector: "a.news-link"
      article_title_selector: "h2.title"
      article_content_selector: "div.article-body"
      seen_file: "targets/example-seen.json"
```

### Telegram notification

#### Telegram bot creation (if required)

1. From Telegram application
   - Open chat with @BotFather
     Define a new bot (for example `watch_hf_bot`)
     Save ***TOKEN***
   - Send a message to this bot
2. Go to `https://api.telegram.org/bot<TOKEN>/getUpdates` and retrieve ***chat.id***

#### Fill Telegram information

From `config.yml`, go to `notifications` section:

```plaintext
# ---------------- Notifications ----------------
notification:
````

Enable telegram notification method and fill `telegram` values

```plaintext
  telegram:
    enabled: true
    token: "<TOKEN>"
    chat_id: <CHAT_ID>
```