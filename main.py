from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


KEYWORDS = ['дизайн', 'фото', 'web', 'python']
SEARCH_FULL_TEXT = False

URL = 'https://habr.com/ru/all/'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                  'AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/120.0.0.0 Safari/537.36'
}


def get_soup(session, url):
    response = session.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    return BeautifulSoup(response.text, 'html.parser')


def has_keywords(text):
    text = text.casefold()
    return any(word.casefold() in text for word in KEYWORDS)


def get_articles(soup):
    articles = soup.select('article.tm-articles-list__item')

    for article in articles:
        title_tag = article.select_one(
            'h2 a[href], a.tm-title__link, a.tm-article-snippet__title-link'
        )
        time_tag = article.find('time')

        if title_tag is None or time_tag is None:
            continue

        href = title_tag.get('href')
        if not href:
            continue

        date = time_tag.get('datetime') or time_tag.get_text(' ', strip=True)
        if 'T' in date:
            date = date.split('T')[0]

        yield {
            'date': date,
            'title': title_tag.get_text(' ', strip=True),
            'url': urljoin(URL, href),
            'preview': article.get_text(' ', strip=True),
        }


def get_full_text(session, url):
    soup = get_soup(session, url)
    body = (
        soup.select_one('#post-content-body')
        or soup.select_one('.tm-article-body')
        or soup.select_one('.article-formatted-body')
    )
    return body.get_text(' ', strip=True) if body else ''


def main():
    with requests.Session() as session:
        try:
            soup = get_soup(session, URL)
        except requests.RequestException as error:
            print(f'Не удалось загрузить страницу: {error}')
            return

        articles = list(get_articles(soup))
        if not articles:
            print('Статьи не найдены. Возможно, изменилась разметка сайта.')
            return

        for article in articles:
            found = has_keywords(article['preview'])

            if not found and SEARCH_FULL_TEXT:
                try:
                    found = has_keywords(get_full_text(session, article['url']))
                except requests.RequestException:
                    continue

            if found:
                print(f"{article['date']} – {article['title']} – {article['url']}")


if __name__ == '__main__':
    main()
