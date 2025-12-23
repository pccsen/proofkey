import datetime as dt
from backend.models.access_request import AccessRequest, AccessStatus


class PolicyEngine:
    def evaluate(self, access_request: AccessRequest, pou_valid: bool) -> AccessStatus:
        if dt.datetime.utcnow() > access_request.expires_at:
            return AccessStatus.denied
        if pou_valid:
            return AccessStatus.allowed
        return AccessStatus.denied

