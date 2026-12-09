import requests
import re
import time

url_wazac = "https://bandai-hobby.net/site/pokemon/plakoro/faq/?page="
url_basic = "https://bandai-hobby.net/site/pokemon/plakoro/faq/basic/?page="

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:159.0) Gecko/20100101 Firefox/159.0",
    "Accept-Language": "ja,en;q=0.8",
    "Cache-Control": "no-cache, no-store, must-revalidate",
}


def symbols(original_text):
    text = re.sub(r"<[^>]+/grass.webp[^>]+>", "{G}", original_text)
    text = re.sub(r"<[^>]+/fire.webp[^>]+>", "{R}", text)
    text = re.sub(r"<[^>]+/water.webp[^>]+>", "{W}", text)
    text = re.sub(r"<[^>]+/electric.webp[^>]+>", "{L}", text)
    text = re.sub(r"<[^>]+/psychic.webp[^>]+>", "{P}", text)
    text = re.sub(r"<[^>]+/fighting.webp[^>]+>", "{F}", text)
    text = re.sub(r"<[^>]+/dark.webp[^>]+>", "{D}", text)
    text = re.sub(r"<[^>]+/steel.webp[^>]+>", "{M}", text)
    text = re.sub(r"<[^>]+/dragon.webp[^>]+>", "{N}", text)
    text = re.sub(r"<[^>]+/flying.webp[^>]+>", "{Y}", text)
    text = re.sub(r"<[^>]+/normal.webp[^>]+>", "{C}", text)

    text = re.sub(r"<[^>]+/evolution.webp[^>]+>", "{E}", text)

    text = re.sub(r"<[^>]+/standing.webp[^>]+>", "{st}", text)
    text = re.sub(r"<[^>]+/handstand.webp[^>]+>", "{hs}", text)
    text = re.sub(r"<[^>]+/back.webp[^>]+>", "{ba}", text)
    text = re.sub(r"<[^>]+/down.webp[^>]+>", "{do}", text)
    text = re.sub(r"<[^>]+/landscape01.webp[^>]+>", "{s1}", text)
    text = re.sub(r"<[^>]+/landscape02.webp[^>]+>", "{s2}", text)

    text = re.sub(
        r"<img[^>]+(\/faq\/.+?.webp)[^>]+alt=\"(.+?)\"[^>]+>", r"![\2](icons\1)", text
    )
    return text


def process_faq(url):
    faq_text = ""
    i = 0
    j = 0

    while i < 50:
        i += 1
        print(url + str(i))

        resp = requests.get(
            url + str(i), headers=headers, params={"_": int(time.time())}
        )
        resp.encoding = resp.apparent_encoding

        if "c-notfound" in resp.text:
            break

        # remove extra lines
        text = re.sub(r"\n +([^ <])", r"\1", resp.text)

        # loop through text to write the FAQ

        for line in text.splitlines():
            if "p-faqItem__questionTittle" in line:
                j += 1
                faq_text += "\n\n#### " + str(j) + "\n\n| Q | "

                faq_text += (
                    re.sub(
                        r" +<h3 class=.p-faqItem__questionTittle.>(.+?)(</h3>)?$",
                        r"\1",
                        symbols(line),
                    )
                    + " |\n| :-: | :-- |"
                )
            elif "p-faqItem__answerTextMain" in line:
                faq_text += "\n| A | "

                faq_text += (
                    re.sub(
                        r" +<p class=.p-faqItem__answerTextMain.>(.+?)(</p>)?$",
                        r"\1",
                        symbols(line),
                    )
                    + " |"
                )
            elif "p-faq__connectionText" in line:
                faq_text += "\n| R | "
            elif "p-faq__connectionLinkAnker" in line:
                faq_text += re.sub(
                    r" +<[^>]+><[^>]+>([^<]+)<[^>]+><[^>]+>", r"\1<br>", line
                )

    return faq_text


faq = "# PLAKORO FAQ\n\n## ワザカードについて about skill cards"
faq += process_faq(url_wazac)

faq += "\n\n## 基本ルールについて about basic rules"
faq += process_faq(url_basic)
faq += "\n"

# When importing to crowdin, that ! gives errors and splits the strings, better without it.
faq = re.sub("進化チャンス！", "進化チャンス", faq)

with open("extras/faq_jp.md", "w", encoding="utf-8") as f:
    f.write(re.sub(r"<br>\n", r" |\n", faq))
