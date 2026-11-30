# python-kind: test
"""Sensitive names by whole parts (F-7), with the cases of SEC-006."""

import unittest

from pythoncheck import sensitive

SENSITIVE = (
    "password", "PASSWORD", "Password", "passwd", "PASSWD", "secret",
    "SECRET", "token", "TOKEN", "key", "KEY", "credential", "CREDENTIAL",
    "credentials", "CREDENTIALS", "private", "PRIVATE",
    "api_key", "API_KEY", "apiKey_X_key", "db_password", "DB_PASSWORD",
    "SORT_KEY", "CACHE_KEY", "sort_key", "access_token", "auth_TOKEN_value",
    "_secret", "__secret__", "_KEY", "KEY_", "my__key", "private_key_pem",
    "token_count", "password_hash", "KEY_FILE_NAME", "SECRET_VALUE",
)
NOT_SENSITIVE = (
    "MONKEY", "monkey", "keyboard", "keys", "tokens", "passwords",
    "secrets", "secretary", "tokenizer", "turkey", "hockey", "donkey",
    "apikey", "apiKey", "ApiKey", "passwordless", "privately",
    "KEY_FILE", "key_file", "KEY_PATH", "SECRET_DIR", "TOKEN_SHA256",
    "PASSWORD_SHA512", "KEY_CHECKSUM", "TOKEN_DIGEST", "secret_file",
    "name", "value", "count", "", "_", "__", "FILE", "PATH", "DIGEST",
)


class TheParts(unittest.TestCase):
    def test_a_name_is_split_at_underscores_in_upper_case(self):
        self.assertEqual(sensitive.parts("_api_Key"), ["API", "KEY"])
        self.assertEqual(sensitive.parts("a__b"), ["A", "B"])
        self.assertEqual(sensitive.parts("__"), [])
        self.assertEqual(sensitive.parts(""), [])


class TheSensitiveNames(unittest.TestCase):
    def test_a_name_with_a_sensitive_part_is_sensitive(self):
        for name in SENSITIVE:
            with self.subTest(name=name):
                self.assertTrue(sensitive.is_sensitive(name))

    def test_a_name_without_one_is_not_sensitive(self):
        for name in NOT_SENSITIVE:
            with self.subTest(name=name):
                self.assertFalse(sensitive.is_sensitive(name))

    def test_a_last_part_that_is_a_path_or_a_digest_clears_the_name(self):
        for ending in ("FILE", "PATH", "DIR", "SHA256", "SHA512",
                       "CHECKSUM", "DIGEST"):
            with self.subTest(ending=ending):
                self.assertFalse(sensitive.is_sensitive(f"SECRET_{ending}"))
                self.assertFalse(
                    sensitive.is_sensitive(f"secret_{ending.lower()}")
                )

    def test_only_the_last_part_clears_the_name(self):
        self.assertTrue(sensitive.is_sensitive("KEY_FILE_NAME"))
        self.assertTrue(sensitive.is_sensitive("FILE_KEY"))


if __name__ == "__main__":
    unittest.main()
