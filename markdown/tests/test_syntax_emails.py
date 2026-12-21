# python-kind: test
"""Tests of the finder of bare email addresses."""

import unittest

from markdowncheck.syntax import emails


class TheFinder(unittest.TestCase):
    def test_an_address_is_found_at_its_first_character(self):
        self.assertEqual(emails.find("Write to jon@example.com now"), [9])

    def test_two_addresses_are_found_in_order(self):
        self.assertEqual(emails.find("a@b.cc, d@e.ff"), [0, 8])

    def test_the_name_may_hold_dots_plus_signs_and_hyphens(self):
        for name in ("a.b", "a_b", "a+b", "a-b", "a1"):
            with self.subTest(name=name):
                self.assertEqual(emails.find(f"{name}@example.com"), [0])

    def test_a_name_starts_at_a_letter_or_digit(self):
        self.assertEqual(emails.find(".-a@example.com"), [2])

    def test_a_mention_has_no_name(self):
        self.assertEqual(emails.find("ask @jon about it"), [])
        self.assertEqual(emails.find("@@example.com"), [])
        self.assertEqual(emails.find(".@example.com"), [])

    def test_a_domain_needs_a_dot(self):
        self.assertEqual(emails.find("jon@localhost"), [])

    def test_the_last_label_is_two_or_more_letters(self):
        for domain in ("example.c", "example.c1", "example.123"):
            with self.subTest(domain=domain):
                self.assertEqual(emails.find(f"jon@{domain}"), [])

    def test_a_label_does_not_start_or_end_with_a_hyphen(self):
        for domain in ("-a.com", "a-.com", "a..com", ".com"):
            with self.subTest(domain=domain):
                self.assertEqual(emails.find(f"jon@{domain}"), [])



class TheFinderAtTheEdges(unittest.TestCase):
    def test_the_full_stop_of_a_sentence_is_not_the_domain(self):
        self.assertEqual(emails.find("Mail jon@example.com."), [5])

    def test_a_trailing_hyphen_is_not_the_domain(self):
        self.assertEqual(emails.find("jon@example.com-"), [0])

    def test_a_domain_of_many_labels_is_found(self):
        self.assertEqual(emails.find("jon@mail.example.co.uk"), [0])

    def test_letters_outside_ascii_are_not_in_a_name_or_domain(self):
        self.assertEqual(emails.find("jon@exämple.com"), [])
        self.assertEqual(emails.find("jön@example.com"), [2])

    def test_an_address_in_a_url_is_left_to_the_url_rule(self):
        self.assertEqual(emails.find("see https://u:pw@host.com/x"), [])
        self.assertEqual(emails.find("see https://x.com/a@b.com"), [])

    def test_an_address_after_a_url_is_found(self):
        self.assertEqual(emails.find("https://x.com a@b.cc"), [14])

    def test_an_escaped_at_sign_has_no_name(self):
        self.assertEqual(emails.find("jon\\@example.com"), [])

    def test_text_with_no_at_sign_has_none(self):
        self.assertEqual(emails.find("nothing here"), [])
