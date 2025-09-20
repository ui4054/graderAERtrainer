import numpy as np
import requests

class Grader:
    def __init__(self):
        self.student_name = None
        self.results = {}
        self.details = {}
        self.scores = {"p1": 0.3, "p2": 0.3, "p3": 0.4}
        self._api_url = "http://cucarachon.ddns.net:4015/validar"

    def set_name(self, student_name):
        self.student_name = student_name

    def check_punto1(self, result):
        ok = isinstance(result, dict) and len(result) > 0
        self.results["p1"] = 1.0 if ok else 0.0
        self.details["p1"] = str(result)
        return ok

    def check_punto2(self, result, avg_reference=[0.5, 0.5]):
        if not isinstance(result, dict) or "avg_probs" not in result or "best_state" not in result:
            self.results["p2"] = 0.0
            self.details["p2"] = str(result)
            return False

        avg_probs = np.array(result["avg_probs"], dtype=float)
        best_state = np.array(result["best_state"], dtype=complex)

        measured_probs = np.abs(best_state)**2
        ref = np.array(avg_reference, dtype=float)
        ref = np.where(ref == 0, 1e-9, ref)

        ratios = measured_probs / avg_probs
        closeness = 1 - np.abs(ratios - 1)
        score = float(np.clip(np.mean(closeness), 0.0, 1.0))

        self.results["p2"] = np.round(score, decimals=4)
        self.details["p2"] = str(result)

        return np.round(score, decimals=4) > 0

    def check_punto3(self, result, tol_ref=0.1, min_tol=0.001):
        ok = isinstance(result, dict) and "n_shots_used" in result
        if not ok:
            self.results["p3"] = 0.0
            self.details["p3"] = "Formato inválido"
            return False

        probs = result.get("probs_theorical", [])
        stderr = result.get("stderr_sampled", [])

        if len(probs) == 0 or len(stderr) == 0:
            self.results["p3"] = 0.0
            self.details["p3"] = "Faltan claves"
            return False

        rel_errs = [e/p for p, e in zip(probs, stderr) if p > 0]
        err_rel_avg = np.mean(rel_errs) if rel_errs else 1.0

        if err_rel_avg <= min_tol:
            score = 1.0
        elif err_rel_avg >= tol_ref:
            score = 0.0
        else:
            score = 1.0 - (err_rel_avg - min_tol)/(tol_ref - min_tol)

        self.results["p3"] = round(score, 3)
        self.details["p3"] = str(result)
        return True

    def grade(self):
        final_score = 0.0
        for key, weight in self.scores.items():
            final_score += self.results.get(key, 0.0) * weight
        return round(final_score * 100, 2)

    def _send_to_api(self, payload):
        try:
            response = requests.post(self._api_url, json=payload, timeout=3)
            return response.json()
        except Exception:
            return {"status": "offline"}

def validar_grader(grader, nombre):
    grader.set_name(nombre)
    payload = {
        "student": grader.student_name,
        "results": f"{grader.results.get('p1', '')},{grader.results.get('p2', '')},{grader.results.get('p3', '')}",
        "result1": grader.details.get("p1", ""),
        "result2": grader.details.get("p2", ""),
        "result3": grader.details.get("p3", ""),
        "final_score": grader.grade()
    }
    return grader._send_to_api(payload)
