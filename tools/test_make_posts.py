import os
import struct
import tempfile
import unittest

from make_posts import PAGES, image_size, rewrite, slugify


class Rewrite(unittest.TestCase):
    def test_callout_keeps_lists_bold_and_line_breaks(self):
        out = rewrite('<aside>\n💡 **제목**\n\n- 하나\n- 둘\n\n</aside>\n', 'java')
        self.assertEqual(out, '<aside markdown="1">\n💡 **제목**\n\n- 하나\n- 둘\n</aside>\n')
        out = rewrite('<aside>\n💡 From: 메일\nReferer: 주소\n\n</aside>', 'java')
        self.assertIn('💡 From: 메일  \nReferer: 주소\n</aside>', out)

    def test_callout_inside_list_keeps_indent(self):
        out = rewrite('- 항목\n    \n    <aside>\n    💡 글\n    \n    </aside>\n', 'java')
        self.assertIn('    <aside markdown="1">\n    💡 글\n    </aside>', out)

    def test_code_examples_are_untouched(self):
        for code in ['```html\n<img src="images/a.png" />\n[a](b.md)\n```', '`[a](b.png)`', '  ```\n  <aside>\n  ```']:
            self.assertEqual(rewrite(code, 'frontend'), code)

    def test_images_and_links(self):
        self.assertEqual(rewrite('![Untitled](HTTP/Untitled%201.png)', 'backend'),
                         '![](/articles/assets/posts/backend/HTTP/Untitled%201.png){: loading="lazy"}')
        self.assertEqual(rewrite('[글](https://a.b/c) [위](#top)', 'backend'), '[글](https://a.b/c) [위](#top)')

    def test_link_to_another_post(self):
        PAGES['빈 글'] = '/articles/backend/x/'
        self.assertEqual(rewrite('[빈](%EB%B9%88%20%EA%B8%80%200123456789abcdef0123456789abcdef.md)', 'backend'), '[빈](/articles/backend/x/)')

    def test_image_size(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.png')
            with open(p, 'wb') as f:
                f.write(b'\x89PNG\r\n\x1a\n' + b'\0\0\0\rIHDR' + struct.pack('>II', 640, 480))
            self.assertEqual(image_size(p), (640, 480))
            with open(p, 'wb') as f:
                f.write(b'\xff\xd8\xff\xe0\0\4ab\xff\xc0\0\x11\x08' + struct.pack('>HH', 30, 50) + b'\0' * 9)
            self.assertEqual(image_size(p), (50, 30))
            self.assertIn('width="50" height="30"', rewrite('![](a.png)', 'x', d))
        self.assertIsNone(image_size('없는 파일'))

    def test_slug(self):
        self.assertEqual(slugify('Spring Bean과 Bean 컨테이너'), 'Spring-Bean과-Bean-컨테이너')


if __name__ == '__main__':
    unittest.main()
