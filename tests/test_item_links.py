"""wizard-os#2017: every item an agent tool returns carries a link that opens exactly that item in the app."""
import os
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class ItemLinks(unittest.TestCase):
    def test_every_file_and_folder_links_to_its_own_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ['FILES_ROOT'] = tmp
            ns = {}
            exec((ROOT / 'mcp/front.py').read_text().split('if __name__')[0], ns)
            exec((ROOT / 'mcp/tools.py').read_text(), ns)
            made = ns['files_write']('Documents/My plan #1 (50%).md', 'Hi')['saved']
            u = urlsplit(made['link'])
            place = parse_qs(u.query)['page'][0]
            self.assertEqual((u.path, parse_qs(u.query)['open']), ('/wizard-os-home/', ['files']))
            self.assertNotIn(' ', place, 'the shell refuses a place with a space')
            self.assertEqual(unquote(place), 'files/Documents/My plan #1 (50%).md')
            self.assertEqual(ns['files_find']('plan')['results'][0]['link'], made['link'])
            open(os.path.join(os.fsencode(tmp), b'Documents', b'caf\xe9.txt'), 'w').close()  # a Latin-1 name from an old zip
            self.assertIn('caf%25E9.txt', ''.join(i['link'] for i in ns['files_list']('Documents')['items']))
            self.assertIn(made['link'], [i['link'] for i in ns['files_list']('Documents')['items']])


if __name__ == '__main__':
    unittest.main()
