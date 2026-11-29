import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

import main


HTML = '''
<article class="tm-articles-list__item">
    <time datetime="2026-10-10T10:30:00.000Z">сегодня</time>
    <h2><a class="tm-title__link" href="/ru/articles/123456/">
        Как изучать Python
    </a></h2>
    <div class="article-formatted-body">Пример текста статьи</div>
</article>
<article class="tm-articles-list__item">
    <time datetime="2026-10-09T13:00:00.000Z">вчера</time>
    <h2><a class="tm-article-snippet__title-link" href="/ru/articles/654321/">
        Новости технологий
    </a></h2>
    <div>Статья о фотографии и дизайне</div>
</article>
'''


class ArticleTests(unittest.TestCase):
    def test_articles(self):
        soup = BeautifulSoup(HTML, 'html.parser')
        articles = list(main.get_articles(soup))
        self.assertEqual(len(articles), 2)
        self.assertEqual(articles[0]['date'], '2026-10-10')
        self.assertEqual(articles[0]['title'], 'Как изучать Python')
        self.assertEqual(
            articles[1]['url'], 'https://habr.com/ru/articles/654321/'
        )

    def test_keywords(self):
        self.assertTrue(main.has_keywords('Уроки PYTHON для начинающих'))
        self.assertTrue(main.has_keywords('Новое направление в web-разработке'))
        self.assertFalse(main.has_keywords('Статья о технологиях'))

    def test_full_text(self):
        html = '<div id="post-content-body">Урок по дизайну</div>'
        soup = BeautifulSoup(html, 'html.parser')
        with patch('main.get_soup', return_value=soup):
            self.assertEqual(main.get_full_text(None, 'https://habr.com'),
                             'Урок по дизайну')


if __name__ == '__main__':
    unittest.main()
