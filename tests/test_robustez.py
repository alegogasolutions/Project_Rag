import unittest
from unittest.mock import patch
from pathlib import Path

from google.genai.errors import ClientError, ServerError
from streamlit.testing.v1 import AppTest

from src.generate import responder


class TestRobustezRAG(unittest.TestCase):

    def test_pregunta_vacia(self):
        """Rechaza preguntas vacías sin consultar Gemini."""

        with patch("src.generate.retrieve_documents") as mock_retrieve:
            result = responder("   ")

            self.assertIsNotNone(result["error"])
            self.assertIn("vacía", result["error"])
            self.assertEqual(
                result["metricas"]["fragmentos_recuperados"], 0
            )

            mock_retrieve.assert_not_called()

    def test_clave_api_ausente(self):
        """Controla la ausencia de la clave API."""

        with patch("src.gemini_auth.load_dotenv"):
            with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
                with patch("src.retrieve.collection") as collection:
                    collection.count.return_value = 10

                    result = responder("Donde se encuentra Donana?")

                    self.assertIsNotNone(result["error"])
                    self.assertIn("GEMINI_API_KEY", result["error"])
                    self.assertEqual(
                        result["metricas"]["fragmentos_recuperados"], 0
                    )

                    collection.query.assert_not_called()

    def test_error_429_embeddings(self):
        """Controla los errores de cuota durante los embeddings."""

        error = ClientError(
            429,
            {
                "error": {
                    "code": 429,
                    "message": "Quota exceeded",
                    "status": "RESOURCE_EXHAUSTED"
                }
            }
        )

        with patch("src.retrieve.collection") as collection:
            collection.count.return_value = 10

            with patch("src.embed.get_gemini_client") as mock_client:
                mock_client.return_value.models.embed_content.side_effect = error

                result = responder("Que animales habitan en Donana?")

                self.assertIsNotNone(result["error"])
                self.assertIn("cuota", result["error"].lower())
                self.assertEqual(
                    result["metricas"]["fragmentos_recuperados"], 0
                )

                collection.query.assert_not_called()

    def test_error_503_generacion(self):
        """Controla los fallos de generación y conserva las métricas."""

        error = ServerError(
            503,
            {
                "error": {
                    "code": 503,
                    "message": "Service unavailable",
                    "status": "UNAVAILABLE"
                }
            }
        )

        retrieval_result = {
            "documents": [
                ["En Donana habitan ciervos y gamos."]
            ],
            "metadatas": [
                [{"source": "documento_prueba.pdf", "page": 1}]
            ]
        }

        with patch(
            "src.generate.retrieve_documents",
            return_value=retrieval_result
        ):
            with patch("src.generate.get_gemini_client") as mock_client:
                mock_client.return_value.models.generate_content.side_effect = error

                result = responder("Que animales habitan en Donana?")

                self.assertIsNotNone(result["error"])
                self.assertIn("temporalmente", result["error"].lower())
                self.assertEqual(
                    result["metricas"]["fragmentos_recuperados"], 1
                )

    def test_streamlit_error_y_metricas(self):
        """Comprueba la visualización de errores y métricas."""

        with patch("src.gemini_auth.load_dotenv"):
            with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
                with patch("src.retrieve.collection") as collection:
                    collection.count.return_value = 10

                    with patch(
                        "src.index.get_collection_count",
                        return_value=10
                    ):
                        app = AppTest.from_file(
                            str(Path(__file__).resolve().parents[1] / "app.py"),
                            default_timeout=30
                        )

                        app.run()

                        self.assertFalse(app.exception)

                        app.chat_input[0].set_value(
                            "Donde se encuentra Donana?"
                        ).run()

                        self.assertFalse(app.exception)
                        self.assertGreater(len(app.error), 0)
                        self.assertIn(
                            "GEMINI_API_KEY",
                            app.error[0].value
                        )

                        self.assertGreater(len(app.table), 0)

                        table = app.table[0].value

                        metrics = dict(
                            zip(table["Métrica"], table["Valor"])
                        )

                        self.assertEqual(
                            metrics["Estado técnico"], "Error"
                        )

                        self.assertEqual(
                            metrics["Fragmentos recuperados"], "0"
                        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
