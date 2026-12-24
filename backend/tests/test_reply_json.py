import unittest

from app.agent.actions import AgentReply
from app.services.errors import InvalidReply
from app.services.reply_json import MissingJson, extract_json


class ExtractJsonTest(unittest.TestCase):
    def test_braces_in_prose_before_the_block(self):
        text = 'I will use {name} and {}:\n```json\n{"message": "ok"}\n```'
        self.assertEqual(extract_json(text), {"message": "ok"})

    def test_block_wins_over_a_longer_example_in_prose(self):
        text = 'Not {"message": "a much longer example"} but\n```json\n{"message": "ok"}\n```'
        self.assertEqual(extract_json(text), {"message": "ok"})

    def test_broken_example_in_prose_before_the_block(self):
        self.assertEqual(extract_json('Like {"a": ...}:\n```json\n{"b": 1}\n```'), {"b": 1})

    def test_reply_without_a_code_block(self):
        self.assertEqual(extract_json('JSON\n{"message": "ok"}\nDone.'), {"message": "ok"})

    def test_code_block_inside_a_string(self):
        self.assertEqual(extract_json('```json\n{"content": "```json\\n{\\"x\\": 1}\\n```"}\n```')["content"][:7], "```json")

    def test_broken_json_does_not_return_a_nested_object(self):
        for text in ('```json\n{"message": "a", "x": {"y": 1}, oops}\n```', '{"message": "a", "x": {"y": 1}, oops}'):
            with self.assertRaisesRegex(ValueError, "syntax error"):
                extract_json(text)

    def test_refusal_has_no_json(self):
        for text in ("I cannot access files.", "I cannot open {path}."):
            with self.assertRaises(MissingJson):
                extract_json(text)


class InvalidReplyTest(unittest.TestCase):
    def test_refusal_is_reminded_of_the_format(self):
        self.assertIn("had no JSON", self._error_for("I cannot access files.").repair_prompt)

    def test_syntax_error_asks_for_a_fix(self):
        self.assertIn("syntax error", self._error_for('{"message": }').repair_prompt)

    def test_schema_error_names_the_field(self):
        self.assertIn("status", self._error_for('{"message": "a"}').repair_prompt)

    def _error_for(self, text: str) -> InvalidReply:
        with self.assertRaises(ValueError) as caught:
            AgentReply.model_validate(extract_json(text))
        return InvalidReply(caught.exception)
