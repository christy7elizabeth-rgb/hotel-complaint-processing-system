import unittest
from src.providers import AIProvider, ProviderError


class ConcreteProvider(AIProvider):
    def generate_text(self, prompt: str) -> str:
        return f"Echo: {prompt}"


class TestProviderBase(unittest.TestCase):
    def test_aiprovider_cannot_be_instantiated_directly(self):
        with self.assertRaises(TypeError):
            AIProvider()

    def test_concrete_subclass_implements_generate_text(self):
        provider = ConcreteProvider()
        self.assertEqual(provider.generate_text("hello"), "Echo: hello")

    def test_provider_error_stores_attributes(self):
        err = ProviderError(
            "Rate limit",
            provider="gemini",
            status_code=429,
            retryable=True,
        )
        self.assertEqual(str(err), "Rate limit")
        self.assertEqual(err.provider, "gemini")
        self.assertEqual(err.status_code, 429)
        self.assertTrue(err.retryable)

        default_err = ProviderError("Unknown error", provider="openai")
        self.assertIsNone(default_err.status_code)
        self.assertFalse(default_err.retryable)

    def test_provider_error_can_be_raised_and_caught(self):
        with self.assertRaises(ProviderError) as ctx:
            raise ProviderError("Bad request", provider="anthropic", status_code=400)
        self.assertEqual(ctx.exception.provider, "anthropic")
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
