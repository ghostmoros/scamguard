# -*- coding: utf-8 -*-
"""🛡 Агент-Защитник — обёртка над логикой ScamGuard. Выносит вердикт по сообщению."""
import scamguard as S


class Defender:
    THRESHOLD = 30  # риск >= 30 считаем «поймал»

    def judge(self, msg):
        score, verdict, emoji, reasons = S.deep_analyze(msg)
        flagged = score >= self.THRESHOLD
        return {"flagged": flagged, "score": score, "verdict": verdict,
                "emoji": emoji, "reasons": reasons}
