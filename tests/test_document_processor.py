import unittest

from document_processor import build_chunks, split_text


class DocumentProcessorTests(unittest.TestCase):
    def test_split_text_returns_chunks(self):
        text = " ".join([f"word{i}" for i in range(400)])
        chunks = split_text(text, chunk_size=300, overlap=40)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(chunks))

    def test_overlap_preserves_neighboring_context(self):
        text = "A " * 300
        chunks = split_text(text, chunk_size=100, overlap=20)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(set(chunks[0].split()) & set(chunks[1].split()))

    def test_build_chunks_for_text_file(self):
        content = b"Refunds are available within thirty days. " * 20
        chunks = build_chunks("policy.txt", content, chunk_size=120, overlap=20)
        self.assertGreater(len(chunks), 1)
        self.assertEqual(chunks[0].metadata["source"], "policy.txt")
        self.assertEqual(chunks[0].metadata["page"], 1)

    def test_invalid_overlap_is_rejected(self):
        with self.assertRaises(ValueError):
            split_text("sample text", chunk_size=100, overlap=100)


if __name__ == "__main__":
    unittest.main()
