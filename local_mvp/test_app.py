import tempfile
import unittest
import time
from pathlib import Path
from fastapi.testclient import TestClient
import app


class LocalMVP(unittest.TestCase):
    def test_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            app.DB = Path(tmp) / "test.db"
            app.PROVIDER = "mock"
            with TestClient(app.app) as client:
                self.assertEqual(client.get("/").status_code, 200)
                data = {"title":"Library opening","provenance":"Own transcript",
                        "transcript":"The volunteers repaired the library. The opening welcomes new readers.",
                        "authorized":True}
                self.assertEqual(client.post("/v1/videos",json={**data,"authorized":False}).status_code,422)
                video = client.post("/v1/videos",json=data).json()["id"]
                self.assertEqual(client.post("/v1/videos",json=data).json()["id"],video)
                job = client.post(f"/v1/videos/{video}/analyses").json()
                self.assertEqual(client.post(f"/v1/videos/{video}/analyses").json()["id"],job["id"])
                def wait(j):
                    for _ in range(60):
                        row = next(x for x in client.get("/v1/jobs").json() if x["id"]==j)
                        if row["status"] in ("succeeded","failed"):
                            self.assertEqual(row["status"],"succeeded")
                            return row["result_id"]
                        time.sleep(.1)
                    self.fail("job timeout")
                analysis_id = wait(job["id"])
                detail = client.get(f"/v1/videos/{video}").json()
                self.assertIn(detail["analysis"]["result"]["evidence"][0]["quote"],data["transcript"])
                sim = client.post(f"/v1/analyses/{analysis_id}/simulations",json={"segments":["critical","story"]}).json()
                wait(sim["id"])
                result = client.get(f"/v1/videos/{video}").json()["simulation"]["result"]
                self.assertTrue(result["label"].startswith("Synthetic"))
                self.assertEqual(len(result["insights"]),2)
                self.assertEqual(client.post(f"/v1/analyses/{analysis_id}/simulations",json={"segments":["invalid"]}).status_code,422)


if __name__ == "__main__":
    unittest.main()
