from __future__ import annotations

import unittest

from scripts import activate_kq3_intentional_templates as templates


class IntentionalTemplateActivationTests(unittest.TestCase):
    def test_inserts_explicit_field(self):
        text='---\nstatus: "active"\n---\nBody\n'
        value=templates.insert_intentional_placeholder_field(text)
        self.assertIn("intentional_placeholders: true\n---",value)


if __name__=="__main__": unittest.main()
