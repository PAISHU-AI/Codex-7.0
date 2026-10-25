import unittest

from scripts import build_online_verification_priority_queue as subject


class OnlineVerificationPriorityQueueTests(unittest.TestCase):
    def test_domain_classes_are_explicit_and_fail_to_unclassified(self):
        self.assertEqual("government_or_intergovernmental", subject.domain_class("www.stats.gov.cn"))
        self.assertEqual("government_or_intergovernmental", subject.domain_class("example.gov.cn"))
        self.assertEqual("first_party_method_or_publisher", subject.domain_class("fortelabs.com"))
        self.assertEqual("secondary_media", subject.domain_class("www.sohu.com"))
        self.assertEqual("unclassified_lead", subject.domain_class("example.invalid"))

    def test_access_tier_is_a_separate_gate(self):
        classes = {"government_or_intergovernmental"}
        self.assertEqual("P1_official_authority", subject.priority(classes, "internal"))
        self.assertEqual("P5_separate_access_review", subject.priority(classes, "confidential"))


if __name__ == "__main__":
    unittest.main()
